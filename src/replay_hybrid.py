"""Rebuild and check the two scored hybrids independently of the Claude working directory."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json

from src.paths import RESULTS_DIR, RUNS, RELEASE
from src.quickcheck import read, require, validate
from src.submission_archive import digest
from src.verify_submissions import BEST, CURRENT, current_files

SCORED = {
    2: ("0.3727", "569788b682c063311f9f4179658932f6f3486872194546fff061802d31155d5c"),
    3: ("0.5297", "f2a14cd2fd4f931a0f888a4fd3b0f3b0a7af13c48a53a9c9e964ac8ebef25ca9"),
}
MANIFEST = RESULTS_DIR/"NOP_BAI/03_DA_NOP/2026-12-23_Hybrid/manifest.json"


def scored_file(task):
    return RESULTS_DIR/BEST/f"Task{task}_Hybrid_{SCORED[task][0]}"/"predictions.json"


LATEST = RESULTS_DIR/BEST/"Task3_Hybrid2_0.5305"/"predictions.json"
LATEST_SHA = "9cdec3f67e79374388c9cecb4a8b490eca10510a88eb1c91644c09af97d3375f"
LATEST_SCORE = 0.5305


def check(archive=False):
    from src.probes.synthetic_data_generator import NAMES
    ids = {r["sample_id"] for r in read(current_files()[0])}
    require(len(ids) == 328 and digest(current_files()[0]) == CURRENT[0][-1], "Unexpected V15")
    report = {}
    for task, (score, sha) in SCORED.items():
        target = scored_file(task)
        source = RUNS/f"experiments/compare_claude/Task{task}_hybrid/predictions.json" if archive else target
        base = current_files()[task-1]
        require(digest(source) == sha and digest(base) == CURRENT[task-1][-1], "Checksum mismatch")
        old, new = [validate(read(p), ids, task, {}, NAMES) for p in (base, source)]
        changed = [k for k in ids if old[k] != new[k]]
        if task == 2:
            require(len(changed) == 2 and all(old[k]["taxonomy_error"] == [NAMES[7]]
                                               and not new[k]["taxonomy_error"] for k in changed), "Label drift")
        else:
            require(len(changed) == 19 and all(old[k]["taxonomy_error"] == new[k]["taxonomy_error"]
                                               for k in ids), "Feedback drift")
        report[f"Task{task}_Hybrid"] = dict(file=target.relative_to(RESULTS_DIR).as_posix(),
            public_score=float(score), source="user_report", rank=None, sha256=sha,
            baseline=CURRENT[task-1][0], base_sha256=digest(base), changed=len(changed))
        if archive and not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as out:
                out.write(source.read_bytes())
        require(digest(target) == sha, "Wrong archived file")
        print("Verified", task, score, sha[:12], target)
    if archive and not MANIFEST.exists():
        MANIFEST.parent.mkdir(parents=True, exist_ok=True)
        with MANIFEST.open("x", encoding="utf8") as out:
            json.dump(report, out, indent=2)
            out.write("\n")
    require(read(MANIFEST) == report, "Hybrid manifest mismatch")


    meta = read(MANIFEST.parent.parent/"2026-12-23_Hybrid2/manifest.json")["Task3_Hybrid2"]
    require(meta["file"] == LATEST.relative_to(RESULTS_DIR).as_posix()
            and meta["public_score"] == LATEST_SCORE and meta["base_sha256"] == SCORED[3][1]
            and meta["sha256"] == digest(LATEST) == LATEST_SHA, "Bad Hybrid 2 archive")
    last = validate(read(LATEST),ids,3,{},NAMES)
    prior = validate(read(scored_file(3)),ids,3,{},NAMES)
    t2 = validate(read(scored_file(2)),ids,2,{},NAMES)
    changed = [k for k in ids if last[k]!=prior[k]]
    require(len(changed)==meta["changed"]==12 and all(
        last[k]["feedback"] == prior[k]["feedback"] and last[k]["taxonomy_error"] == t2[k]["taxonomy_error"]
        and last[k]["taxonomy_error"] == [t for t in prior[k]["taxonomy_error"] if t!=NAMES[2]]
        for k in changed), "Hybrid 2 label drift")
    print("Verified",3,LATEST_SCORE,LATEST_SHA[:12],LATEST)


def replay_last(t2,t3,levels,dest):
    from src.experiments.task3_hybrid2 import choose, ids, write, NAMES
    path = dest/"Task3_Hybrid2/predictions.json"
    rows = [dict(sample_id=k, output=choose(row,levels[k],ids(t2[k]),"logic")) for k,row in t3.items()]
    validate(rows,set(levels),3,{},NAMES)
    require(rows==read(LATEST) and digest(LATEST)==LATEST_SHA,"Hybrid 2 replay mismatch")
    if not path.exists():
        write(path,rows,prediction=True)
    require(digest(path)==LATEST_SHA,"Hybrid 2 checksum mismatch")
    print("Rebuilt Task3_Hybrid2",LATEST_SHA)


def rebuild():
    from src import replay_best
    from src.portable_results import check_or_restore
    from src.experiments import compare_claude as rules
    from src.grading.refined import write
    from src.probes import paired_boundary as pb, task1_recheck as p1
    from src.probes.synthetic_data_generator import NAMES
    require(not rules.PRIVATE, "Public only")
    check_or_restore(RESULTS_DIR, True)
    replay_best.main()
    dest = RUNS/"best_public"

    def baseline(i):
        rows = read(dest/CURRENT[i-1][0]/"predictions.json")
        return {r["sample_id"]:r["output"] for r in rows}

    def save(i, table):
        name = f"Task{i}_Hybrid"
        path = dest/name/"predictions.json"
        rows = [dict(sample_id=k, output=v) for k,v in table.items()]
        validate(rows, set(grades), i, {}, NAMES)
        require(not path.exists() or digest(path) == SCORED[i][1], "Local output differs")
        if not path.exists():
            write(path, rows, prediction=True)
        require(rows == read(path) and digest(path) == SCORED[i][1], "Hybrid drift")
        print("Rebuilt", name, digest(path))

    grades, t2 = baseline(1), baseline(2)
    jobs = {k:(k, rules.KINDS[exam["exam_id"]], src)
            for k, exam, src in p1.grading_inputs(RELEASE) if exam["exam_type"] == "single_problem"}
    for k, (_, kind, _) in jobs.items():
        tags = t2[k]["taxonomy_error"]
        if kind != "uniq" or tags != [NAMES[7]] or grades[k]["total_score"] != 10:
            continue
        panel = pb.measure(jobs[k])[1]
        if rules.allow_filter(grades[k], tags, [], panel, rules.verified(k, panel), rules.large_arrays(jobs[k])[1]):
            t2[k] = {"taxonomy_error":[]}
    save(2, t2)

    from src.experiments.task3_v18 import inputs
    _, levels, _ = inputs(RELEASE)
    t3 = baseline(3)
    selected = []
    for k in jobs:
        tests = rules.probe(k).get("tests") or []
        if levels[k] == 1 and t3[k]["taxonomy_error"] and (
                grades[k]["total_score"] >= 8 or tests and tests.count("ok") >= .6*len(tests)):
            selected.append(jobs[k])
    require(len(selected) == 28, "Unexpected Level 1 selection")
    with ThreadPoolExecutor(4) as pool:
        for k, panel in pool.map(pb.measure, selected):
            hint = rules.level_one_hint(panel, t3[k]["taxonomy_error"])
            if hint:
                t3[k] = dict(t3[k], feedback=hint)
    save(3, t3)
    replay_last(t2,t3,levels,dest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--archive", action="store_true")
    args = parser.parse_args()
    if not args.check and not args.archive:
        rebuild()
    check(args.archive)
