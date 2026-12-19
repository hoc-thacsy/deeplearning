"""Task 1 trial. Credit observed partial work with a bounded change and preserved P1."""

from collections import Counter
from src.experiments.package_trials import publish
from src.experiments.round17_judge import score
from src.experiments.score_ceiling import ceiling, target_margin
from src.experiments.task1_v6 import GCC11, load_evidence, metrics
from src.experiments.task1_v8 import apply
from src.experiments.task1_v9 import TRIAL
from src.experiments.task1_v12 import V11_SHA
from src.experiments.task1_v13 import variance_bound
from src.grading.refined import write
from src.models.joint_llm import PRIVATE
from src.paths import RUNS, SAMPLE, RELEASE
from src.probes import round17 as single, round17_multi as multi, round17_p3 as p3
from src.quickcheck import read, require, validate
from src.submission_archive import digest

OUT = RUNS / "experiments/task1_v14"
SHA13 = "3b94b6bb82d72c3c9cf4da0c1da29783bada49df1ce454a24eada459d0383bc6"


def partial(row, obs, votes):
    x, pts = row["x"], row["v5"]
    if x["multi"] or x["blocked"] or not x["compiled"] or x["hard"] or x["pow"] or x["counts"]["time"]:
        return None
    a, b = votes
    all_cases = Counter(sum(obs.values(), []))
    if all_cases["silent"] or all_cases["timeout"]:
        return None
    if x["kind"] == "name":
        if x["counts"]["crash"] or all_cases["crash"]:
            return None
        if pts[2] == 2 and pts[1] and x["f"] >= 0.45 and min(a[1], b[1]) >= 2:
            if (
                all_cases["ok"] >= 64
                and set(all_cases) <= {"ok", "valid", "endpoints"}
                and sum(v == ["ok"] * 16 for v in obs.values()) >= 4
            ):
                return "prefix_groups", {2: 3}
        if pts[2] == 0 and all_cases["no_last"] >= 48 and set(all_cases) <= {"no_last", "initial"}:
            # The expected first part alone is insufficient to make a valid login.
            return "initial_only", {2: 1}
        if pts[2] == 0 and min(a[1], b[1]) >= 2 and all_cases["ok"] > 0 and all_cases["layout"] > 0:
            return "partial_layout", {2: 1}
    elif x["kind"] == "uniq":
        regular = Counter(sum([obs[t] for t in ("distinct", "scattered", "runs", "mixed")], []))
        large = Counter(sum([obs[t] for t in ("many", "max_repeat", "max_distinct")], []))
        bugs = {bug for bug, _ in row["detail"].get("checks", [])}
        if pts[2] == 0 and min(a[1], b[1]) >= 1 and regular["compact"] >= 16 and not all_cases["crash"]:
            return "compact_distinct", {2: 1}
        if (
            pts[2] == 2
            and regular["extra_tail"] == 64
            and min(a[1], b[1]) >= 3
            and not pts[1]
            and not pts[3]
            and all_cases["extra_tail"] >= 96
        ):
            return "array_extra_tail", {2: 3}
        if (
            pts[2] == 3
            and pts[3] == 1
            and regular["ok"] == 64
            and all_cases["ok"] >= 104
            and x["f"] >= 0.85
            and min(a[1], b[1]) >= 3
        ):
            # Partial grade for correct general logic. Keep deductions for array bounds.
            return "array_core", {2: 4}
        if (
            not pts[4]
            and pts[2] == 4
            and a[3] == b[3] == 1
            and regular["ok"] == 64
            and x["f"] >= 0.9
            and large["ok"] >= 4
            and set(large) <= {"ok", "count_match"}
            and not (x["counts"]["crash"] or all_cases["crash"] or bugs - {"ok", "different_values"})
        ):
            return "performance_separate", {4: 1}
    return None


def multipart(row, runs, more):
    x, pts = row["x"], row["v5"]
    a, b = runs
    if not x["compiled"] or not x["multi"] or x["blocked"] or not x["pass1"] or a != b or not a["p1"]:
        return None
    if not pts[4] and sum(pts) < 10 - sum(w for j, w in (("2", 4), ("3", 2), ("4", 3)) if j in x["missing"]):
        # P2 must actually preserve all records, though ordering may be wrong.
        if (
            x["kind"] == "battle"
            and Counter(a.get("p2", [])) == {"reversed": 10, "ok": 2}
            and row.get("p2") == ["wrong", "ok", "wrong", "wrong", "wrong"]
        ):
            return "p2_preserved", {4: 1}
        if more and a["p3"] == [True] * 6 and "3" not in x["missing"]:
            return "p3_confirmed", {4: 1}
    return None


def compare(rows, old):
    before, after = [[d[k]["total_score"] for k in old] for d in (old, rows)]
    bound = variance_bound(before, after, 0.9146, 0.8567, 0.92855)
    delta = Counter(y - x for x, y in zip(before, after) if y != x)
    margin = target_margin(before, after, 0.91465, 0.85675, 0.9284, 0.156)
    return dict(
        changed=sum(delta.values()),
        delta=delta,
        **bound,
        certificate=dict(threshold=0.9284, penalty=0.156, margin=str(margin), value=float(margin)),
        combined_upper=min(
            ceiling(before, after, 0.9146, 0.8567), bound["upper"], 0.9284 if margin < 0 else 1.0
        ),
    )


def run(root):
    public = root == RELEASE
    part = "public" if public else "sample"
    samples = read(root / "task1_grading.json")["samples"]
    keys = {r["sample_id"] for r in samples}
    limits = {d["name"]: d["range"][1] for d in read(root / "label_space.json")["rubric"]["dimensions"]}

    def version(v, sha):
        prev = OUT.parent / f"task1_v{v}"
        path = prev / ("predictions.json" if public else "sample.json")
        require(digest(path) == read(prev / "report.json")[part]["sha256"], "Wrong previous predictions")
        if public:
            require(digest(path) == sha, "Wrong public SHA")
        return validate(read(path), keys, 1, limits, {})

    old = version(11, V11_SHA)
    base = version(13, SHA13)
    rows = [load_evidence(cc, root, samples, base) for cc in (GCC11, RUNS)]
    votes = score(root)
    output = base.copy()
    stats, edits = Counter(), {}
    for job in single.jobs(root):
        k, _, kind, _ = job
        runs = single.collect(job)
        stats["single"] += 1
        if not single.complete(kind, runs):
            continue
        stats["complete"] += 1
        if k not in votes or base[k] != old[k]:
            continue
        left, right = [partial(side[k], runs[0], votes[k]) for side in rows]
        if left and left == right:
            output[k] = apply(base[k], left)
            edits[k] = left[0]
    for job in multi.jobs(root):
        k = job[0]
        runs = multi.collect(job)
        more = p3.confirm(job)
        stats["multi"] += 1
        stats["verified_p1"] += int(runs[0] == runs[1] and bool(runs[0]["p1"]))
        stats["verified_p3"] += int(more)
        if base[k] != old[k]:
            continue
        left, right = [multipart(side[k], runs, more) for side in rows]
        if left and left == right:
            output[k] = apply(base[k], left)
            edits[k] = left[0]
    for k in output:
        if any(r[k]["x"]["blocked"] for r in rows):
            require(output[k] == old[k] and output[k]["total_score"] <= 1, "P1 regression")
        require(abs(output[k]["total_score"] - old[k]["total_score"]) <= 1, "Stacked changes")
    records = [dict(sample_id=k, output=v) for k, v in output.items()]
    require(validate(records, keys, 1, limits, {}) == output, "Invalid trial")
    dest = OUT / ("predictions.json" if public else "sample.json")
    require(not dest.exists() or read(dest) == records, "Trial output changed")
    write(dest, records, prediction=True)
    write(OUT / (part + "_changes.json"), edits)
    report = dict(n=len(output), from_v13=Counter(edits.values()), stats=stats, sha256=digest(dest))
    if public:
        groups = {}
        for k, row in rows[0].items():
            x = row["x"]
            group = "uncompiled" if not x["compiled"] else "blocked" if x["blocked"] else x["kind"]
            rub = old[k]["rubric"]
            counts = groups.setdefault(group, Counter())
            counts["n"] += 1
            counts["zero_complexity"] += int(rub["complexity"] == 0)
            counts["below_full_edge"] += int(rub["edge_case"] < 2)
        report.update(
            v11_by_gcc11_status=groups,
            public_score=None,
            v14=compare(output, old),
            reference_qwk=0.9146,
            reference_mae=0.8567,
        )
    else:
        report.update(v11=metrics(samples, old), v14=metrics(samples, output))
        subset = [s for s in samples if s["sample_id"] in votes]
        study = {"n": len(subset), "v11": metrics(subset, old)}
        for j, tag in enumerate(("source", "with_tests", "blended")):
            variant = {}
            for k, (a, b) in votes.items():
                before = rows[0][k]["v5"]
                # Naive alternatives are for evaluation only. Hold compilation and code quality fixed.
                vals = (
                    (a if j == 0 else b)
                    if j < 2
                    else [round((2 * p + u + v) / 4) for p, u, v in zip(before[1:5], a, b)]
                )
                variant[k] = apply(base[k], (tag, dict(enumerate(vals, 1))))
            study[tag] = metrics(subset, variant)
        report["model_ablation"] = study
    return report


def main():
    require(not PRIVATE, "Public inputs only")
    report = dict(sample=run(SAMPLE), public=run(RELEASE))
    write(OUT / "report.json", report)
    print(report)
    publish(TRIAL / "Task1_V14", {"predictions.json": (OUT / "predictions.json").read_bytes()})


if __name__ == "__main__":
    main()
