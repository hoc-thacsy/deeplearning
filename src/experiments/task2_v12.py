"""Two isolated Task 2 precision trials. Default: check files offline, never submit."""

import argparse
from collections import Counter
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory

from src.experiments import task2_v11 as baseline
from src.grading.refined import write
from src.grading.task2_v2 import compare
from src.models.joint_llm import KINDS, PRIVATE
from src.paths import RELEASE, RESULTS_DIR, RUNS, SAMPLE
from src.probes import task2_v12 as probes
from src.probes.detail_probes import signature
from src.probes.synthetic_data_generator import ARRAY, LOGIC, LOOP, NAMES
from src.quickcheck import read, require, validate
from src.submission_archive import digest
from src.verify_submissions import BASE_1105, files_1105

OUT = probes.OUT
REPORT = OUT / "report.json"
TRIALS = RESULTS_DIR / "NOP_BAI/02_THU_NGHIEM"
BASE = files_1105()[1]
BASE_SHA = BASE_1105[1][-1]
RULES = {"terminator": ("V12", ARRAY), "loop": ("V13", LOOP), "masked": ("diagnostic", LOGIC)}
RELEASES = {v: idx for v, idx in RULES.values() if v != "diagnostic"}
ROUNDING = Fraction(1, 20000)
SCORE = Fraction(BASE_1105[1][1])
RUNNER_UP = Fraction("0.3630")


def loss_bound(p, m=1):
    """Maximum Macro-F1 loss from adding m guesses to one of ten labels.

    For T actual positives, worst loss at fixed T is at most
    2*min(T,p)*m/((p+T)*(p+T+m)*10). Maximum over T occurs at T=p.
    """
    require(p > 0 and m > 0 and len(NAMES) == 10, "Unsupported counts")
    return Fraction(m, 10 * (2 * p + m))


def base_rows():
    require(digest(BASE) == BASE_SHA, "Wrong scored V11")
    rows = read(BASE)
    ids = {row["sample_id"] for row in rows}
    require(len(ids) == 328, "V11 ID count")
    return validate(rows, ids, 2, {}, NAMES)


def audit(before, records, version):
    label = NAMES[RELEASES[version] - 1]
    after = validate(records, set(before), 2, {}, NAMES)
    changed = [k for k in before if before[k] != after[k]]
    require(len(changed) == 1, "Expected one affected row")
    k = changed[0]
    a, b = [set(rows[k]["taxonomy_error"]) for rows in (before, after)]
    require(b - a == {label} and a < b, "Only the proposed addition is allowed")
    counts = Counter(name for row in before.values() for name in row["taxonomy_error"])
    require(sum(counts.values()) == 370, "Unexpected baseline label count")
    penalty = loss_bound(counts[label])
    floor = SCORE - ROUNDING - penalty
    require(floor > RUNNER_UP + ROUNDING, "Insufficient margin under the stated assumptions")
    return dict(
        label=label,
        before=counts[label],
        after=counts[label] + 1,
        changed_rows=1,
        loss_bound_exact=str(penalty),
        floor_exact=str(floor),
        public_score=None,
    )


def sources(root, split, before):
    if split == "synthetic":
        rows = baseline.generated(root)
        folder = root / "v5/synthetic"
        for item in read(folder / "dataset.json")["rows"]:
            key = item["id"]
            rows[key].update(
                src=(folder / "programs" / (key + ".cpp")).read_text(encoding="utf8"),
                probe=item["evidence"]["probe"],
            )
        return rows
    folder = SAMPLE if split == "sample" else RELEASE
    rows = (
        baseline.real(root, folder)
        if split == "sample"
        else {k: dict(v11={NAMES.index(name) + 1 for name in r["taxonomy_error"]}) for k, r in before.items()}
    )
    require(read(folder / "label_space.json")["taxonomy_error"] == NAMES, "Wrong taxonomy")
    for item in read(folder / "task2_error_taxonomy.json")["samples"]:
        k, inp = item["sample_id"], item["input"]
        src = (folder / inp["code_file"]).read_text(encoding="utf-8-sig")
        probe = read(root / "rl/tests" / (k + ".json"))
        detail = read(root / "refined/probes" / (k + ".json"))
        require(
            KINDS[inp["exam_id"]] == probe["kind"] and detail["key"] == signature(src, probe["kind"]),
            "Stale evidence",
        )
        require("src" not in rows[k], "Duplicate sample")
        rows[k].update(src=src, probe=probe)
    return rows


def proposals(rows):
    changes = {}
    for k, r in rows.items():
        for v, _ in RULES.values():
            r[v] = r["v11"]
        for rule, i in probes.eligible(r["src"], r["probe"], r["v11"]):
            version, expected = RULES[rule]
            require(i == expected and i not in r["v11"], "Invalid proposal")
            result = probes.collect((r["probe"]["kind"], r["src"], rule))
            if result in ("negative", "unstable"):
                continue
            require(result in ({"short", "end", "start"} if rule == "loop" else {rule}), "Bad probe result")
            r[version] = r["v11"] | {i}
            changes[version, k] = result
    return changes


def evaluate(rows, reference):
    scores = {"v11": compare(rows, NAMES, "v11")}
    require(scores["v11"] == reference, "Could not reproduce V11")
    checks = {}
    for v, i in RULES.values():
        scores[v] = compare(rows, NAMES, v)
        changed = [row for row in rows.values() if row[v] != row["v11"]]
        correct = sum(i in row["gold"] for row in changed)
        checks[v] = dict(
            added=len(changed),
            correct_additions=correct,
            seeds=sorted({r["seed"] for r in changed if "seed" in r}),
        )
        if v not in RELEASES:
            continue
        require(
            correct == len(changed)
            and all(scores[v][metric] >= scores["v11"][metric] for metric in ("macro", "micro")),
            "Regression on labeled data",
        )
    return dict(n=len(rows), checks=checks, scores=scores)


def sensitivity(rows):
    results = {}
    for seed in sorted({r["seed"] for r in rows.values()}):
        group = {k: r for k, r in rows.items() if r["seed"] != seed}
        initial = compare(group, NAMES, "v11")
        results[seed] = {}
        for v in RELEASES:
            after = compare(group, NAMES, v)
            delta = {m: round(after[m] - initial[m], 5) for m in ("macro", "micro")}
            require(min(delta.values()) >= 0, "Regression when omitting one seed")
            results[seed][v] = delta
    return results


def build():
    from src.experiments.package_trials import publish

    require(not PRIVATE, "Public only")
    before = base_rows()
    reference = read(baseline.OUT / "report.json")
    with TemporaryDirectory(dir="/tmp") as tmp:
        status, compiler = probes.sandbox(Path(tmp), ["g++", "-dumpfullversion"], compile=True)
    require(not status and compiler.strip().startswith("15."), "Use GCC 15 for new probes")
    report = dict(baseline=BASE_SHA, compiler=compiler.strip(), controls=probes.controls(), trials={})
    agreed = None
    for tag, root in (("gcc11_cache", RUNS / "experiments/gcc11"), ("gcc15_cache", RUNS)):
        branch = report[tag] = {}
        for split in ("sample", "synthetic"):
            rows = sources(root, split, before)
            proposals(rows)
            branch[split] = evaluate(rows, reference[tag][split]["scores"]["v11"])
            if split == "synthetic":
                branch["leave_one_seed_out"] = sensitivity(rows)
                for version in RELEASES:
                    scores = branch[split]["scores"]
                    require(scores[version]["macro"] > scores["v11"]["macro"], "No synthetic gain")
            print(
                tag,
                split,
                [(v, s["macro"], s["micro"]) for v, s in branch[split]["scores"].items()],
                flush=True,
            )
        public = sources(root, "public", before)
        changes = proposals(public)
        require(agreed is None or changes == agreed, "Public proposals differ between caches")
        agreed = changes
    for version in RELEASES:
        records = []
        for k, old in before.items():
            tags = public[k][version]
            output = (
                old if tags == public[k]["v11"] else dict(taxonomy_error=[NAMES[i - 1] for i in sorted(tags)])
            )
            records.append(dict(sample_id=k, output=output))
        summary = audit(before, records, version)
        (key,) = [k for v, k in agreed if v == version]
        row = public[key]
        summary["tests"] = probes.confirmation(row["probe"]["kind"], row["src"], agreed[version, key])
        path = OUT / version / "predictions.json"
        write(path, records, prediction=True)
        summary["sha256"] = digest(path)
        report["trials"][version] = summary
    for version in RELEASES:
        publish(
            TRIALS / ("Task2_" + version),
            {"predictions.json": (OUT / version / "predictions.json").read_bytes()},
        )
    write(REPORT, report)


def check():
    report = read(REPORT)
    before = base_rows()
    require(report["baseline"] == BASE_SHA and all(report["controls"].values()), "Wrong experiment")
    backup = RESULTS_DIR / "NOP_BAI/01_TOT_NHAT/Task2_V11_0.3665/predictions.json"
    require(digest(backup) == BASE_SHA, "Missing rollback")
    print("V11", BASE_SHA[:12], backup)
    for v in RELEASES:
        path = TRIALS / ("Task2_" + v) / "predictions.json"
        saved = report["trials"][v]
        require(digest(path) == saved["sha256"] and path.stat().st_size < 200_000_000, "Trial changed")
        summary = audit(before, read(path), v)
        require(all(saved[k] == x for k, x in summary.items()), "Mismatch in risk report")
        print(v, saved["sha256"][:12], path, "conditional floor", float(Fraction(summary["floor_exact"])))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--build", action="store_true", help="Rebuild from course files and cached evidence on Linux"
    )
    if parser.parse_args().build:
        build()
    check()
