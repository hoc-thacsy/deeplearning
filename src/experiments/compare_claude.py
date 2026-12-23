"""Offline comparison of six local Claude proposals with the verified public baselines."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse
from tempfile import TemporaryDirectory

from src.paths import PROJECT_ROOT, RUNS, RELEASE, SAMPLE
from src.quickcheck import read, require, grading, validate
from src.submission_archive import digest
from src.verify_submissions import current_files, CURRENT
from src.probes.synthetic_data_generator import NAMES
from src.experiments.task1_v6 import GCC11
from src.models.joint_llm import PRIVATE, KINDS
from src.grading.refined import write

OUT = RUNS / "experiments/compare_claude"
CLAUDE = PROJECT_ROOT / "claude/NOP_BAI"
HASHES = (("d218160db781", "ed97f0f16ff7"), ("007563f0e5ed", "60ddc56ae498"),
          ("63a23792b461", "6c5df1a73988"))
LIMITS = {k:v for k,v in zip(("compilable","io_format","logic","edge_case","complexity","code_quality"),
                             (1,1,4,2,1,1))}


def inputs(task):
    ids = {r["sample_id"] for r in read(RELEASE / "task1_grading.json")["samples"]}
    require(len(ids) == 328, "Not the public split")
    paths = [current_files()[task-1], *(CLAUDE / f"Task{task}_luot{n}/predictions.json" for n in (1,2))]
    tables = []
    for path, expected in zip(paths, (CURRENT[task-1][-1], *HASHES[task-1]), strict=True):
        require(digest(path).startswith(expected), f"Unexpected version {path}")
        tables.append(validate(read(path), ids, task, LIMITS, NAMES))
    return tables


def probe(k, root=RUNS):
    return read(root / "rl/tests" / (k+".json"))


def large_arrays(job):
    from src.probes.paired_boundary import compile_mode, encode, sandbox
    key, kind, source = job
    require(kind == 'uniq', "Only for distinct-value extraction")
    result = []
    with TemporaryDirectory(dir="/tmp") as tmp:
        folder = Path(tmp)
        (folder/"main.cpp").write_text(source, encoding="utf8")
        for mode in ("-O0", "-O2"):
            compile_mode(folder, mode)
            for values in (list(range(-5000,5000)), list(range(5000,-5000,-1)), [0]*10000):
                rc, raw = sandbox(folder, ["./main"], encode(kind, values))
                target = list(dict.fromkeys(values))
                result.append(rc == 0 and raw.split() == [str(len(target)), *map(str, target)])
    return key, result


def collect():
    from src.probes import paired_boundary as pb, task1_recheck as p1
    # All programs for Tasks 1 and 2 are chosen solely by the scoring and taxonomy files.
    a, b, _ = inputs(1)
    t2, _, c2 = inputs(2)
    runs = [j for j in p1.jobs() if j[0] in a and a[j[0]] != b[j[0]]]
    jobs = {k:(k, KINDS[exam["exam_id"]], source)
            for k, exam, source in p1.grading_inputs(RELEASE) if exam["exam_type"] == "single_problem"}
    single = {k for k in jobs if t2[k] != c2[k]}
    with ThreadPoolExecutor(max_workers=4) as pool:
        gates = dict(pool.map(p1.exercise, runs))
        write(OUT / "gates.json", gates)
        print("P1", len(gates), flush=True)
        checks = dict(pool.map(pb.measure, [jobs[k] for k in sorted(single)]))
        write(OUT / "checks2.json", checks)
        big = [jobs[k] for k in sorted(single) if jobs[k][1] == "uniq" and verified(k, checks[k])]
        write(OUT / "large2.json", dict(pool.map(large_arrays, big)))
        print("Task 2", len(checks), flush=True)
        t3, _, c3 = inputs(3)
        other = {k for k in jobs if t3[k] != c3[k]} - single
        more = dict(pool.map(pb.measure, [jobs[k] for k in sorted(other)]))
        write(OUT / "checks3.json", more)
        extra = [jobs[k] for k in sorted(other) if jobs[k][1] == "uniq" and c3[k]["taxonomy_error"]]
        write(OUT / "large3.json", dict(pool.map(large_arrays, extra)))
        print("Extra for Task 3", len(more), flush=True)


def passed(tests):
    return bool(tests) and set(tests) == {"ok"}


def stable(panel):
    return set(panel["runs"]) == {"-O0", "-O2"} and all(
        groups and all(passed(g) for g in groups.values()) for groups in panel["runs"].values())


def verified(k, panel):
    for root in (GCC11, RUNS):
        if not passed(probe(k, root).get("tests")):
            return False
        details = read(root / "refined/probes" / (k+".json"))
        if not passed([item[0] for item in details["checks"]]):
            return False
    return stable(panel)


def changes(left, right):
    require(left.keys() == right.keys(), "ID mismatch")
    keys = [k for k in left if left[k] != right[k]]
    def count(a, b):
        return Counter(tag for k in keys for tag in a[k].get("taxonomy_error", [])
                       if tag not in b[k].get("taxonomy_error", []))
    return dict(rows=len(keys), removed=count(left, right), added=count(right, left),
                texts=sum(left[k].get("feedback") != right[k].get("feedback") for k in keys))


def sample_comparison(claude):
    from src.experiments import task2_v12 as v
    scores = claude.by_id(RUNS / "experiments/task1_v15/sample.json")
    refs = {r["sample_id"]: r["output"]["total_score"]
            for r in read(SAMPLE / "task1_grading.json")["samples"]}
    out = {"grading":[], "taxonomy":{}}
    require(scores.keys() == refs.keys() and len(refs) == 32, "Unexpected sample")
    for points in (None, claude.FIVE, claude.SEVEN):
        after = scores.copy()
        if points:
            for k, x, src in claude.rows(SAMPLE, 1):
                after[k], _ = claude.task1(x["exam_type"] == "multi_problem", src, probe(k), scores[k], points)
        out["grading"].append(dict(**grading(list(refs.values()), [after[k]["total_score"] for k in refs]),
                                   changed=changes(scores, after)["rows"]))
    for root, label in ((GCC11, "gcc11"), (RUNS, "gcc15")):
        rows = v.sources(root, "sample", v.base_rows())
        v.proposals(rows)
        for k, x, _ in claude.rows(SAMPLE, 2):
            tags = [NAMES[i-1] for i in sorted(rows[k]["V13"])]
            for version in ("C1", "C2"):
                new, _ = claude.task2(x["exam_type"] == "multi_problem", probe(k, root),
                                       scores[k], tags, version == "C2")
                rows[k][version] = {NAMES.index(t)+1 for t in new}
        out["taxonomy"][label] = {}
        for version in ("V13", "C1", "C2"):
            result = v.compare(rows, NAMES, version)
            out["taxonomy"][label][version] = dict(macro=result["macro"], micro=result["micro"],
                changed=sum(r["V13"] != r[version] for r in rows.values()))
    return out


def stats(checks, keys):
    return dict(cases=len(keys), gcc11=sum(passed(probe(k, GCC11)["tests"]) for k in keys),
                gcc15=sum(passed(probe(k)["tests"]) for k in keys),
                boundary=sum(stable(checks[k]) for k in keys),
                all_checks=sum(verified(k, checks[k]) for k in keys))


def per_example_f1(a, b):
    a, b = set(a), set(b)
    return 2*len(a & b)/(len(a)+len(b)) if a or b else 1.0


def sample_feedback(c):
    # V18b changed only Level 2 text from V16a. This measures tags only.
    scores = c.by_id(RUNS/"experiments/task1_v15/sample.json")
    base = c.by_id(RUNS/"experiments/task3_v16a/sample.json")
    variants = {"base":base, "C1":base.copy(), "C2":base.copy()}
    for k, x, source in c.rows(SAMPLE, 3):
        for version in ("C1","C2"):
            variants[version][k] = c.task3(x["target_feedback_level"], x["exam_type"] == "multi_problem",
                                            KINDS[x["exam_id"]] == "uniq", source, scores[k],
                                            probe(k), base[k], version == "C2")[0]
    ref = {r["sample_id"]:r["output"]["taxonomy_error"]
           for r in read(SAMPLE/"task2_error_taxonomy.json")["samples"]}
    require(ref.keys() == base.keys() and len(ref) == 32, "Bad sample IDs")
    return {name:dict(changed=changes(base, table)["rows"],
                      f1=round(sum(per_example_f1(ref[k], table[k]["taxonomy_error"])
                                   for k in ref)/len(ref), 5)) for name,table in variants.items()}


def large_ok(results):
    return len(results) == 6 and all(r is True for r in results)


def allow_filter(score, tags, proposal, panel, clean, large):
    # Only reconsider a lone algorithm label on an otherwise perfect single problem.
    return (score["total_score"] == 10 and tags == [NAMES[7]] and proposal == []
            and clean and panel["kind"] == "uniq" and large_ok(large))


def level_one_hint(panel, tags):
    # Give credit only for observed success. Never use the requested level as evidence of correctness.
    runs = panel["runs"]
    if set(runs) != {"-O0", "-O2"} or not tags:
        return
    mode_results = [Counter(value for group in groups.values() for value in group) for groups in runs.values()]
    if any(not c["ok"] or c["ok"] == sum(c.values()) or c["timeout"] for c in mode_results):
        return
    if any(c["runtime"] for c in mode_results):
        if all(c["runtime"] for c in mode_results):
            return "Em đã có kết quả đúng ở một số ca. Chương trình có luôn chạy đến cuối với các bộ dữ liệu khác nhau không?"
        return
    if panel["kind"] == "arm":
        return "Em đã nhận diện đúng một số trường hợp. Kết quả có luôn khớp với định nghĩa số Armstrong không?"
    if panel["kind"] == "name":
        return "Em đã ghép đúng một số tên. Kết quả có luôn nhỏ nhất theo thứ tự từ điển không?"
    if panel["kind"] == "uniq":
        return "Em đã xử lý đúng một số dãy. Số lượng và thứ tự xuất hiện đầu tiên có luôn khớp với yêu cầu không?"


def confirmed_score(task, path):
    from src.replay_hybrid import SCORED
    score, sha = SCORED[task]
    return float(score) if digest(path) == sha else None


def save(task, before, after):
    rows = [dict(sample_id=k, output=v) for k, v in after.items()]
    validate(rows, set(before), task, LIMITS, NAMES)
    path = OUT / f"Task{task}_hybrid" / "predictions.json"
    if not path.exists():
        write(path, rows, prediction=True)
    require(read(path) == rows, "Existing hybrid differs, keep it separately")
    return dict(**changes(before, after), sha256=digest(path), public_score=confirmed_score(task, path))


def compare():
    from src.experiments.task3_v18 import inputs as feedback_inputs
    from src.grading.feedback_audit import audit
    from src.grading.guided_feedback import leakage
    from claude import build as c

    a, b, d = inputs(1)
    report = {"sample":sample_comparison(c)}
    gates = read(OUT/"gates.json")
    matches = {k: any(item[1] == "ok" for mode in r["runs"].values() for item in mode.values())
               for k,r in gates.items()}
    require(len(gates) == 15 and all(len(r["runs"]) == 2 and all(r["runs"].values())
                                    for r in gates.values()), "Incomplete P1 checks")
    report["task1"] = dict(C1=changes(a,b), C2=changes(a,d), any_full_match=sum(matches.values()),
                           blocked=sum(r["group"] == "public_blocked" for r in gates.values()),
                           any_runtime=sum(any(item[1] == "runtime" for mode in r["runs"].values()
                                              for item in mode.values()) for r in gates.values()))
    t2, f, g = inputs(2)
    for task in (1, 2):
        for k, x, src in c.rows(RELEASE, task):
            multi = x["exam_type"] == "multi_problem"
            for alt, points, second in ((b if task == 1 else f, c.FIVE, False),
                                        (d if task == 1 else g, c.SEVEN, True)):
                if task == 1:
                    expect = c.task1(multi, src, probe(k), a[k], points)[0]
                else:
                    tags = c.task2(multi, probe(k), a[k], t2[k]["taxonomy_error"], second)[0]
                    expect = dict(taxonomy_error=tags)
                require(expect == alt[k], "Claude rule drift")
    checks = read(OUT/"checks2.json")
    large = read(OUT/"large2.json")
    require(checks.keys() == {k for k in t2 if t2[k] != f[k]}, "Incomplete Task 2 comparison")
    hybrid = t2.copy()
    for k, panel in checks.items():
        if allow_filter(a[k], t2[k]["taxonomy_error"], f[k]["taxonomy_error"], panel,
                        verified(k, panel), large.get(k, [])):
            hybrid[k] = f[k]
    report["task2"] = dict(C1=changes(t2,f), C2=changes(t2,g), tests=stats(checks, checks),
                           large_pass=sum(map(large_ok, large.values())), hybrid=save(2,t2,hybrid))

    report["sample"]["feedback_tags"] = sample_feedback(c)
    t3, h, j = inputs(3)
    checks.update(read(OUT/"checks3.json"))
    _, levels, _ = feedback_inputs(RELEASE)
    stress = large | read(OUT/"large3.json")
    extra = {k:stress[k] for k in t3 if j[k] != t3[k] and levels[k] > 1}
    result = report["task3"] = dict(C1=changes(t3,h), C2=changes(t3,j),
                                    large_pass=sum(map(large_ok, extra.values())))
    for k, x, src in c.rows(RELEASE, 3):
        for variant, second in ((h, False), (j, True)):
            expected = c.task3(x["target_feedback_level"], x["exam_type"] == "multi_problem",
                               KINDS[x["exam_id"]] == "uniq", src, a[k], probe(k), t3[k], second)[0]
            require(expected == variant[k], "Claude feedback drift")
    hybrid = t3.copy()
    for label, trial in (("C1",h),("C2",j)):
        keys = [k for k in t3 if t3[k] != trial[k] and levels[k] == 1]
        result[label]["level1"] = stats(checks, keys)
        if label == "C1":
            for k in keys:
                text = level_one_hint(checks[k], t3[k]["taxonomy_error"])
                if text:
                    hybrid[k] = dict(t3[k], feedback=text)
    for candidate in (t3, h, j, hybrid):
        for k, row in candidate.items():
            tags = [NAMES.index(s)+1 for s in row["taxonomy_error"]]
            text = row["feedback"]
            require(not audit(text, levels[k], tags) and not leakage(text, levels[k]), "Level audit failed")
    result["hybrid"] = save(3, t3, hybrid)
    write(OUT/"report.json", report)
    print(report)


if __name__ == "__main__":
    require(not PRIVATE, "Public experiments only")
    parser = argparse.ArgumentParser()
    parser.add_argument("--reuse-checks", action="store_true")
    if not parser.parse_args().reuse_checks:
        collect()
    compare()
