"""Task 1. Supplement V12 with paired I/O controls and a variance bound on QWK."""

from collections import Counter
from math import sqrt
from statistics import mean

from src.experiments.package_trials import publish
from src.experiments.score_ceiling import ceiling
from src.experiments.task1_v6 import GCC11, load_evidence, metrics
from src.experiments.task1_v8 import apply
from src.experiments.task1_v9 import TRIAL
from src.experiments.task1_v12 import V11_SHA
from src.grading.refined import write
from src.models.joint_llm import PRIVATE
from src.paths import RELEASE, RUNS, SAMPLE
from src.probes.round16_pairs import diagnostics
from src.quickcheck import read, require, validate
from src.submission_archive import digest

OUT = RUNS / "experiments/task1_v13"
SHA12 = "ac8c0c4f5dfe463f91ec779f60b6b65cb47b9558c3822c750aa811558eb8058c"


def variance_bound(before, after, qwk, mae, target, maximum=10):
    """Aggregate-only bound, no labels inferred. See docs/THU_NGHIEM_16.md."""
    require(
        len(before) == len(after) > 0
        and 0.00005 < qwk
        and qwk + 0.00005 <= target <= 1
        and 0 <= mae <= maximum,
        "Invalid metrics",
    )
    require(all(0 <= v <= maximum for row in (before, after) for v in row), "Bad range")
    lo, hi = qwk - 0.00005, min(1, qwk + 0.00005)
    center = mean(before)
    s = sum((x - center) ** 2 for x in before)
    # qE = 2 cov_sum, Var_sum(y) <= E-S. Solve q^2 E^2 <= 4S(E-S).
    min_e = 2 * s / (1 + sqrt(1 - lo * lo))
    means = (max(0, center - mae - 0.00005), min(maximum, center + mae + 0.00005))
    delta = [sum((z - m) ** 2 - (x - m) ** 2 for x, z in zip(before, after)) for m in means]
    best = sum(max((x - y) ** 2 - (z - y) ** 2 for y in (0, maximum)) for x, z in zip(before, after))
    # For q' >= t, the reduction D must be >= (t-q)*E - (1-t)*delta.
    need = (target - hi) * min_e - (1 - target) * max(delta)
    denom = min_e + min(delta)
    gain = (best + (1 - lo) * max(0, max(delta))) / denom if denom > 0 else 1
    return dict(
        min_denominator=min_e,
        target=target,
        required_sse_reduction=need,
        max_sse_reduction=best,
        upper=min(1.0, hi + gain),
    )


def proposal(row, panel, pairs):
    x, pts = row["x"], row["v5"]
    paired = sum(pairs.values(), [])
    if (
        x["multi"]
        or x["blocked"]
        or not x["compiled"]
        or x["hard"]
        or x["pow"]
        or x["counts"]["time"]
        or x["counts"]["crash"]
        or len(panel) != 40
        or len(paired) != 48
        or set(panel + paired) & {"timeout", "crash", "silent"}
    ):
        return None
    if x["kind"] == "name" and pts[2] == 2:
        # Deduct I/O once, not again for every matching login followed by a NUL.
        if (
            not pts[1]
            and panel.count("nul") >= 24
            and paired.count("nul") >= 36
            and set(panel + paired) <= {"ok", "nul", "invalid"}
        ):
            return "nul_payload", {2: 3}
    if x["kind"] == "uniq" and pts[2] == 4 and not pts[4] and pts[3] == 1:
        faults = {v for v, _ in row["detail"].get("checks", [])}
        # Performance credit independent of a value-specific or length-specific error.
        if (
            x["f"] >= 0.70
            and panel.count("ok") >= 30
            and paired.count("ok") >= 42
            and all(panel[j] == "ok" for j in [18, 19, 38, 39])
            and faults
            and not faults - {"ok", "wrong_count", "missing_count", "different_values"}
        ):
            return "finished_large_arrays", {4: 1}
    return None


def run(root):
    public = root == RELEASE
    part = "public" if public else "sample"
    samples = read(root / "task1_grading.json")["samples"]
    keys = {r["sample_id"] for r in samples}
    limits = {d["name"]: d["range"][1] for d in read(root / "label_space.json")["rubric"]["dimensions"]}

    def version(v, sha):
        prev = OUT.parent / f"task1_v{v}"
        path = prev / ("predictions.json" if public else "sample.json")
        require(digest(path) == read(prev / "report.json")[part]["sha256"], "Version mismatch")
        if public:
            require(digest(path) == sha, "Changed public predictions")
        return validate(read(path), keys, 1, limits, {})

    old = version(11, V11_SHA)
    base = version(12, SHA12)
    rows = [load_evidence(cache, root, samples, base) for cache in (GCC11, RUNS)]
    out, changes = base.copy(), {}
    for k, a, p in diagnostics(root):
        if old[k] != base[k]:
            continue
        left, right = [proposal(side[k], a, p) for side in rows]
        if left and left == right:
            out[k] = apply(base[k], left)
            changes[k] = left[0]
    for k in keys:
        if any(side[k]["x"]["multi"] for side in rows):
            require(out[k] == old[k], "Changed prerequisite or multi-problem output")
    records = [dict(sample_id=k, output=v) for k, v in out.items()]
    require(validate(records, keys, 1, limits, {}) == out, "Validation failed")
    dest = OUT / ("predictions.json" if public else "sample.json")
    write(dest, records, prediction=True)
    write(OUT / (part + "_changes.json"), changes)
    report = dict(
        n=len(keys),
        changed_from_v11=sum(old[k] != out[k] for k in keys),
        from_v12=Counter(changes.values()),
        sha256=digest(dest),
    )
    if public:
        report.update(public_score=None, reference_qwk=0.9146, reference_mae=0.8567)
        scores = [old[k]["total_score"] for k in old]
        for tag, candidate in [("v12", base), ("v13", out)]:
            new = [candidate[k]["total_score"] for k in old]
            bound = variance_bound(scores, new, 0.9146, 0.8567, 0.92855)
            report[tag] = dict(
                **bound,
                combined_upper=min(ceiling(scores, new, 0.9146, 0.8567), bound["upper"]),
                deltas=Counter(b - a for a, b in zip(scores, new) if a != b),
            )
    else:
        report.update(v11=metrics(samples, old), v13=metrics(samples, out))
    return report


def main():
    require(not PRIVATE, "Public only")
    report = dict(sample=run(SAMPLE), public=run(RELEASE))
    write(OUT / "report.json", report)
    print(report["public"])
    publish(TRIAL / "Task1_V13", {"predictions.json": (OUT / "predictions.json").read_bytes()})


if __name__ == "__main__":
    main()
