"""V10: bounded recognition of independently tested P1 and P3. Preserve V9."""
from collections import Counter

from src.experiments.package_trials import publish
from src.experiments.task1_v6 import GCC11, load_evidence, metrics
from src.experiments.task1_v8 import apply
from src.experiments.task1_v9 import TRIAL, V8, V8_SHA
from src.grading.refined import write
from src.models.joint_llm import PRIVATE
from src.paths import RELEASE, RUNS, SAMPLE
from src.probes.task1_v10 import OUT, fingerprints
from src.quickcheck import read, require, validate
from src.submission_archive import digest
from src.tasks.task1_v4 import qwk_upper_bound

V9 = TRIAL / "Task1_V9/predictions.json"
DEST = TRIAL / "Task1_V10"


def proposal(r, plain, optimized):
    x, pts = r["x"], r["v5"]
    if (not x["multi"] or not x["compiled"] or x["blocked"] or not x["pass1"]
            or x["missing"] or plain != optimized or not plain["p1"]
            or plain["p3"] != [True] * 6 or pts[2] > 2 or sum(pts) >= 9):
        return None
    # Never stack two bonuses. Prefer the missing edge credit over another logic point.
    if pts[3] == 0:
        return "p3_limits", {3: 1}
    return "p3_logic", {2: pts[2] + 1}


def run(root):
    public = root == RELEASE
    group = "public" if public else "sample"
    path = V9 if public else OUT.parent / "task1_v9/sample.json"
    require(digest(path) == read(OUT.parent / "task1_v9/report.json")[group]["sha256"], "Wrong V9")
    samples = read(root / "task1_grading.json")["samples"]
    limits = {d["name"]: d["range"][1] for d in read(root / "label_space.json")["rubric"]["dimensions"]}
    base = validate(read(path), {s["sample_id"] for s in samples}, 1, limits, {})
    first, second = [load_evidence(cache, root, samples, base) for cache in (GCC11, RUNS)]
    new, changes, stats = base.copy(), {}, Counter()
    for k, key, *_ in fingerprints(root):
        rec = read(OUT / "probes" / (key + ".json"))
        require(rec["key"] == key and len(rec["results"]) == 2, "Bad P1/P3 evidence")
        a, b = rec["results"]
        stats["tested"] += 1
        stats["agreement"] += a == b
        stats["all_p1_fields"] += bool(a == b and a["p1"])
        stats["all_p3_queries"] += a == b and a["p3"] == [True] * 6
        change = proposal(first[k], a, b)
        if change and change == proposal(second[k], a, b):
            new[k] = apply(base[k], change)
            changes[k] = change[0]
    for k in base:
        if first[k]["x"]["blocked"] or second[k]["x"]["blocked"]:
            require(new[k] == base[k] and new[k]["total_score"] <= 1, "P1 regression")
    rows = [dict(sample_id=k, output=v) for k, v in new.items()]
    require(validate(rows, set(base), 1, limits, {}) == new, "Invalid V10")
    dest = OUT / ("predictions.json" if public else "sample.json")
    write(dest, rows, prediction=True)
    write(OUT / (group + "_changes.json"), changes)
    result = dict(n=len(rows), changed=len(changes), by_rule=Counter(changes.values()),
                  stats=stats, baseline_sha256=digest(path), sha256=digest(dest))
    if public:
        require(digest(V8) == V8_SHA, "Wrong scored file")
        scored = validate(read(V8), set(base), 1, limits, {})
        result.update(public_score=None, changes_from_v8=sum(scored[k] != new[k] for k in new),
                      conditional_upper=qwk_upper_bound(
                          [scored[k]["total_score"] for k in new], [v["total_score"] for v in new.values()],
                          displayed=.9090))
    else:
        result.update(v9=metrics(samples, base), v10=metrics(samples, new))
    return result


def main():
    require(not PRIVATE, "Public trial only")
    report = dict(sample=run(SAMPLE), public=run(RELEASE))
    write(OUT / "report.json", report)
    print(report)
    publish(DEST, {"predictions.json": (OUT / "predictions.json").read_bytes()})


if __name__ == "__main__":
    main()
