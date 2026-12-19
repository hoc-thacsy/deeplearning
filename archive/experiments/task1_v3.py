"""Compare measured growth with the regular-expression heuristic from Task 1 v2."""
from collections import Counter

from src.paths import RUNS
from src.grading.improve_task13 import grade, load_rows, DIMS
from archive.experiments.probe_task1_v3 import OUT, SIZES, jobs
from src.quickcheck import grading, read, require, validate
from src.grading.refined import PUBLIC, SAMPLE, write
from src.grading.task2_v7 import EXPERIMENTS, REPORTS, save_candidate


def efficiency(visits):
    # Doubling n costs about 4x for a quadratic scan and about 2x for a linear pass.
    if len(visits) != len(SIZES) or min(visits) <= 0:
        return None
    ratios = [b/a for a, b in zip(visits, visits[1:])]
    if min(ratios) >= 3.5:
        return 0
    if max(ratios) <= 2.5:
        return 1
    return None


def adjust(points, kind, probe):
    result = list(points)
    if kind != "uniq" or not points[0] or not points[2]:
        return result
    measure = efficiency(probe.get("visits", []))
    tests = probe.get("checks", [])
    n = probe.get("n", 0)
    if (measure is None or len(tests) != 2 or not n or any(len(t) != n for t in tests)
            or sum(a == b == "ok" for a, b in zip(*tests))*2 < n):
        return result
    result[DIMS.index("complexity")] = measure
    return result


def run(root):
    rows, names, retries = load_rows(root)
    data = read(root / "task1_grading.json")["samples"]
    require(len(rows) == len(data) and {r["sample_id"] for r in data} == rows.keys(), "Task 1 IDs")
    limits = {d["name"]: d["range"][1] for d in read(root / "label_space.json")["rubric"]["dimensions"]}
    probes = {}
    for k, _, _, key in jobs(root, rows):
        probe = read(OUT / (k+".json"))
        require(probe["key"] == key, "Stale probe " + k)
        probes[k] = probe
    output, base, changes, measured = [], {}, Counter(), Counter()
    for k, row in rows.items():
        x = row["x"]
        points = grade(row, retries.get(k, {}))[0]
        base[k] = dict(rubric=dict(zip(DIMS, points)), total_score=sum(points))
        probe = probes.get(k, {})
        if x["kind"] == "uniq" and k in probes:
            measured[str(efficiency(probe["visits"]))] += 1
        new = adjust(points, x["kind"], probe)
        require(not x["blocked"] or sum(new) <= 1, "P1 gate violated")
        if new != points:
            changes[f"{sum(points)} to {sum(new)}"] += 1
        output.append(dict(sample_id=k, output=dict(rubric=dict(zip(DIMS, new)), total_score=sum(new))))
    ids = set(rows)
    validate(output, ids, 1, limits, names)
    report = dict(n=len(output), checked=len(probes), measured=measured, changes=changes,
                  extra_executions=sum(len(t) for p in probes.values() for t in p["checks"]))
    if root == SAMPLE:
        gold = {r["sample_id"]:r["output"]["total_score"] for r in data}
        for name, pred in [("v2", base), ("v3", {r["sample_id"]:r["output"] for r in output})]:
            report[name] = grading(list(gold.values()), [pred[k]["total_score"] for k in gold])
    else:
        saved = validate(read(RUNS / "task13/task1/predictions.json"), ids, 1, limits, names)
        require(saved == base, "Task 1 V2 mismatch")
        report["sha256"] = save_candidate(EXPERIMENTS / "Task1_V3/predictions.json", output, ids, 1, limits, names)
    return report


if __name__ == "__main__":
    controls = read(OUT.parent / "controls.json")
    require(efficiency(controls["hash"]) == 1 and efficiency(controls["scan"]) == 0, "Control mismatch")
    report = dict(controls=controls, dev=run(SAMPLE), public=run(PUBLIC))
    write(REPORTS / "task1_v3.json", report)
    print(report)
