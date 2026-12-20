"""Reproducible Task 2 loop trial. Default mode checks the saved artifact offline."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

from src.experiments.task2_v12 import NAMES, LOOP, loss_bound
from src.models.joint_llm import KINDS, PRIVATE
from src.paths import RELEASE, RESULTS_DIR, RUNS, SAMPLE
from src.probes import task2_v15 as probes
from src.probes.detail_probes import signature
from src.quickcheck import read, require, validate
from src.submission_archive import digest
from src.verify_submissions import CURRENT, current_files

BASE = current_files()[1]
DEST = RESULTS_DIR / "NOP_BAI/02_THU_NGHIEM/Task2_V15"
FILE = DEST / "predictions.json"
MANIFEST = DEST / "manifest.json"
ROOTS = (RUNS / "experiments/gcc11", RUNS)
LABEL = NAMES[LOOP - 1]


def baseline():
    require(digest(BASE) == CURRENT[1][-1], "Wrong Task 2 V13 file")
    rows = read(BASE)
    ids = {row["sample_id"] for row in rows}
    require(len(ids) == 328, "Expected 328 public samples")
    return validate(rows, ids, 2, {}, NAMES)


def audit(base, rows):
    after = validate(rows, set(base), 2, {}, NAMES)
    require(list(after) == list(base), "Unexpected row order")
    changed = {k for k in base if after[k] != base[k]}
    require(len(changed) == 2, "Expected exactly two changes")
    for k in changed:
        old = set(base[k]["taxonomy_error"])
        require(LABEL not in old and set(after[k]["taxonomy_error"]) == old | {LABEL},
                "Only add a missing loop label")
    return changed


def proposals(kind, src, evidence):
    if kind not in {"name", "uniq"} or len(evidence) != 2 or not all(x["compile"] for x, _ in evidence):
        return False
    if kind == "name":
        return (len(list(probes.edits(kind, src))) == 1 and
                all("wrong" in x["tests"] and not set(x["tests"]) & {"time", "crash", "silent"}
                    for x, _ in evidence))
    change = probes.shift_edit(src)
    return bool(change and all(sum(bug == "bounds" and line == change[0]
                                   for bug, line in d.get("checks", [])) >= 2 for _, d in evidence))


def candidates(root, base=None):
    require(read(root / "label_space.json")["taxonomy_error"] == NAMES, "Wrong taxonomy")
    seen, jobs = set(), {}
    for row in read(root / "task2_error_taxonomy.json")["samples"]:
        k, inp = row["sample_id"], row["input"]
        require(k not in seen, "Duplicate sample")
        seen.add(k)
        kind = KINDS[inp["exam_id"]]
        if kind not in {"name", "uniq"} or (base and LABEL in base[k]["taxonomy_error"]):
            continue
        src = (root / inp["code_file"]).read_text(encoding="utf-8-sig")
        evidence = []
        for cache in ROOTS:
            x = read(cache / "rl/tests" / (k + ".json"))
            d = read(cache / "refined/probes" / (k + ".json"))
            require(x["kind"] == kind and d["key"] == signature(src, kind), "Stale probes")
            evidence.append((x, d))
        if proposals(kind, src, evidence):
            jobs[k] = (kind, src)
    require(seen == set(base) if base else len(seen) == 32, "Wrong Task 2 split")
    return jobs


def observe(job):
    kind, src = job
    runs = probes.measure(kind, src)
    ok = probes.supported(kind, runs)
    summary = {name: {flag: dict(Counter(rows)) for flag, rows in result.items()}
               for name, result in (runs or {}).items()}
    return ok, summary


def score(per_label):
    tp = [s["tp"] for s in per_label.values()]
    den = [2*s["tp"] + s["fp"] + s["fn"] for s in per_label.values()]
    return dict(macro=round(sum(2*t/d if d else 0 for t, d in zip(tp, den))/10, 5),
                micro=round(2*sum(tp)/sum(den), 5))


def synthetic(pool):
    # V9–V13 never change the loop label for name programs. Check the
    # incremental counts against the archived V13 totals of both compilers.
    from src.grading.task2_v7 import variants
    from src.grading.refined import refine
    from src.grading.task2_v2 import classify
    from src.grading.evidence import features

    jobs, gold, seeds = {}, {}, {}
    records = [read(root / "v5/synthetic/dataset.json") for root in ROOTS]
    require(all(len(r["rows"]) == 439 and r["labels"] == NAMES for r in records), "Synthetic data")
    for a, b in zip(*(r["rows"] for r in records), strict=True):
        require(all(a[key] == b[key] for key in ("id", "sha256", "kind", "labels", "seed")), "Unpaired data")
        k, kind = a["id"], a["kind"]
        if kind not in {"name", "uniq"}:
            continue
        raw = (RUNS / "v5/synthetic/programs" / (k + ".cpp")).read_bytes()
        require(sha256(raw).hexdigest() == a["sha256"], "Synthetic source changed")
        src = raw.decode()
        ev = [r["evidence"] for r in (a, b)]
        if not proposals(kind, src, [(e["probe"], e["detail"]) for e in ev]):
            continue
        require(kind == "name", "Re-evaluate V13 baseline for new shift candidates")
        for e in ev:
            x = features(src, e["probe"], [0]*7)
            d, w = e["detail"], e["warnings"]
            v3 = refine(src, x, w, d, classify(src, x, w))
            require(LOOP not in variants(x, d, v3)["v7"], "Existing loop label")
        jobs[k], gold[k], seeds[k] = (kind, src), LOOP in a["labels"], a["seed"]
    passed = [k for k, (ok, _) in zip(jobs, pool.map(observe, jobs.values()), strict=True) if ok]
    require(passed and all(gold[k] for k in passed), "False or missing synthetic additions")
    report = dict(n=439, hits=len(passed), candidates=len(jobs), families=sorted({seeds[k] for k in passed}))
    history = read(RUNS / "experiments/task2_v12/report.json")
    for cache in ("gcc11_cache", "gcc15_cache"):
        prior = history[cache]["synthetic"]["scores"]["V13"]
        counts = prior["per_label"]
        before = score(counts)
        require(all(v == prior[k] for k,v in before.items()), "Invalid baseline counts")
        counts[LABEL]["tp"] += len(passed)
        counts[LABEL]["fn"] -= len(passed)
        report[cache] = {"V13": before, "V15": score(counts)}
    return report


def build():
    require(not PRIVATE, "Public trial only")
    base = baseline()
    require(not candidates(SAMPLE), "Review sample changes")
    jobs = candidates(RELEASE, base)
    require(Counter(k for k, _ in jobs.values()) == {"name": 1, "uniq": 1}, "Reassess trial scope")
    with ThreadPoolExecutor(3) as pool:
        controls = list(probes.controls())
        checks = pool.map(observe, [(kind, src) for kind, _, src, _ in controls])
        for (_, name, _, expected), (observed, _) in zip(controls, checks, strict=True):
            require(observed == expected, "Control failure: " + name)
        stats = synthetic(pool)
        evidence = {}
        for (kind, _), (ok, summary) in zip(jobs.values(), pool.map(observe, jobs.values()), strict=True):
            require(ok, "Failed functional check: " + kind)
            evidence[kind] = summary
    rows = []
    for k, old in base.items():
        output = old
        if k in jobs:
            labels = sorted([*old["taxonomy_error"], LABEL], key=NAMES.index)
            output = dict(taxonomy_error=labels)
        rows.append(dict(sample_id=k, output=output))
    require(audit(base, rows) == jobs.keys(), "Wrong changes")
    count = sum(LABEL in r["taxonomy_error"] for r in base.values())
    payload = (json.dumps(rows, indent=2, ensure_ascii=False) + "\n").replace("\n", "\r\n").encode()
    info = dict(task=2, version="V15", public_score=None, compiler="GCC 14.2.0",
                sha256=sha256(payload).hexdigest(), baseline_sha256=digest(BASE), n=len(rows),
                loop_before=count, loop_added=len(jobs), conditional_max_loss=str(loss_bound(count,len(jobs))),
                sample=dict(n=32, changed=0), controls=len(controls), synthetic=stats, public_tests=evidence)
    DEST.mkdir(exist_ok=True)
    for path, data in ((FILE, payload), (MANIFEST, (json.dumps(info, indent=2) + "\n").encode())):
        if not path.exists():
            with path.open("xb") as f:
                f.write(data)
        require(path.read_bytes() == data, "Existing release differs: " + str(path))


def check(path=FILE):
    base, info = baseline(), read(MANIFEST)
    require(info["task"] == 2 and info["version"] == "V15" and
            info["baseline_sha256"] == digest(BASE) and info["sha256"] == digest(path), "Wrong file")
    changed = audit(base, read(path))
    n = sum(LABEL in r["taxonomy_error"] for r in base.values())
    bound = loss_bound(n, len(changed))
    require(n == info["loop_before"] and str(bound) == info["conditional_max_loss"], "Bound mismatch")
    return Fraction(CURRENT[1][1]) - Fraction(1, 20000) - bound


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--build", action="store_true")
    options.add_argument("--file", type=Path, default=FILE)
    args = parser.parse_args()
    if args.build:
        build()
    floor = check(args.file)
    print("OK | Task 2 V15 | 328 | +2 loop | SHA-256", digest(args.file)[:12])
    print("Conditional Macro-F1 floor:", float(floor))
    print(args.file.resolve())
