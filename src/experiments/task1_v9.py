"""Audit V8 on a new disjoint panel. Use previous scores only as aggregate context."""
from collections import Counter

from src.experiments.package_trials import publish
from src.experiments.task1_v6 import GCC11, STABLE, load_evidence, metrics
from src.experiments.task1_v8 import apply, consistent, supplement
from src.grading.refined import write
from src.models.joint_llm import PRIVATE
from src.paths import RELEASE, RESULTS_DIR, RUNS, SAMPLE
from src.probes.task1_v9 import OUT, key, jobs
from src.quickcheck import read, require, validate
from src.submission_archive import digest
from src.tasks.task1_v4 import qwk_upper_bound

TRIAL = RESULTS_DIR / "NOP_BAI/02_THU_NGHIEM"
V8 = TRIAL / "Task1_V8/predictions.json"
DEST = TRIAL / "Task1_V9"
V8_SHA = "c913034213ad7631e6e0a150a9a78b3ba7d0a302d141be5874a86a6af858376a"
FATAL = {"time", "crash", "silent"}


def multi(r, checks, validation):
    x, pts = r["x"], r["v5"]
    if (not x["compiled"] or x["blocked"] or not x["pass1"] or "2" in x["missing"]
            or x["data"] != [1, 1, 1] or x["small"] != x["data"]):
        return None
    # V8 gives performance and a single edge point to a complete P1/P2.
    # Check the singleton, mixed orders and both 20-record extremes independently.
    cap = 10 - sum(weight for part, weight in (("3", 2), ("4", 3)) if part in x["missing"])
    if (pts[3] == 1 and pts[2] <= 2 and sum(pts) < cap and r.get("p2") == checks == ["ok"] * 5
            and validation == ["ok"] * 3 and len(set(x["missing"]) & {"3", "4"}) < 2):
        return "p2_limits", {3: 2}
    # A reversed list preserves every record. Withhold credit for correct ordering.
    if (x["kind"] in {"battle", "list"} and not pts[4] and sum(pts) < cap
            and checks == ["reverse", "ok", "reverse", "reverse", "reverse"]
            and r.get("p2") == ["wrong", "ok", "wrong", "wrong", "wrong"]):
        return "p2_reversed", {4: 1}
    return None


def rule(r, runs, hold, new):
    x, pts = r["x"], r["v5"]
    if x["multi"]:
        return multi(r, new, hold)
    old = consistent(runs)
    if (not x["compiled"] or x["blank"] or x["hard"] or x["pow"] or x["kind"] not in ("name", "uniq")
            or len(old) != 24 or len(new) != 24 or "time" in old + new):
        return None
    regular = old[:12] + new[:16]
    boundary = old[12:] + new[16:]
    usual = regular.count("ok")
    edge = boundary.count("ok")
    complete = usual == 28 and hold == ["ok"] * 16
    # Keep the edge deduction when large sizes or negative values fail.
    if (complete and pts[2] in (2, 3) and pts[3] == 1 and pts[1] and x["f"] >= .60
            and not x["counts"]["time"] and edge >= 12 and new[16:].count("ok") >= 4):
        return "core_" + x["kind"], {2: pts[2] + 1}
    if (complete and x["kind"] == "uniq" and not pts[4] and x["f"] >= .8
            and not set(old + new) & FATAL and new[-2:] == ["ok", "ok"]
            and not x["counts"]["time"] and edge >= 16
            and not {t for t, _ in r["detail"]["checks"]} & {"timeout", "bounds", "overflow", "crash"}):
        return "peak_completed", {4: 1}
    if (complete and pts[3] == 1 and pts[2] == 4 and new[16:] == ["ok"] * 8
            and edge >= 19 and x["f"] >= .9 and not set(old + new) & FATAL):
        return "limits_verified", {3: 2}
    if x["kind"] == "name":
        if (pts[2] == 2 and x["f"] >= .6 and usual >= 21 and edge >= 18
                and set(regular + boundary) <= {"ok", "nonminimal"}):
            return "near_minimum", {2: 3}
        # Embedded NUL bytes make the raw login invalid, even when the letters match.
        if (pts[2] == 0 and pts[1] and new[:16].count("nul") >= 4 and new[16:].count("nul") >= 4
                and set(new) <= {"nul", "invalid"}):
            return "embedded_nul", {1: 0, 2: 2, 3: 1}
        if (pts[2] == 2 and x["f"] <= .25 and new == ["invalid"] * 24
                and regular.count("invalid") >= 27 and not x["counts"]["format"]):
            return "invalid_prefix", {2: 1}
    if x["kind"] == "uniq" and pts[2] == 2 and 0 < x["f"] <= .25 and usual == 0:
        if (regular == ["crash"] * 28 and boundary.count("crash") >= 12
                and sum(t == "bounds" for t, _ in r["detail"]["checks"]) >= 10):
            return "invalid_memory", {2: 1, 4: 0}
        if edge <= 4 and regular.count("wrong") >= 24:
            return "sparse_success", {2: 1}
    return None


def run(root, planned):
    public = root == RELEASE
    srcdir = OUT.parent / "task1_v8"
    baseline = V8 if public else srcdir / "sample.json"
    expected = V8_SHA if public else read(srcdir / "report.json")["sample"]["sha256"]
    require(digest(baseline) == expected, "Wrong V8")
    samples = read(root / "task1_grading.json")["samples"]
    limits = {d["name"]: d["range"][1] for d in read(root / "label_space.json")["rubric"]["dimensions"]}
    old = validate(read(baseline), {s["sample_id"] for s in samples}, 1, limits, {})
    a, b = [load_evidence(cache, root, samples, old) for cache in (GCC11, RUNS)]
    unstable = {k for v in ("gcc11", "gcc15")
                for k, flags in read(STABLE / (v + "_checks.json")).items() if not all(flags)}
    out, edits, stats = {}, {}, Counter()
    for k, before in old.items():
        x, y = a[k]["x"], b[k]["x"]
        name = key(x["kind"], a[k]["source"])
        proposed = None
        if k in unstable:
            stats["unstable"] += 1
        if x["blocked"] or y["blocked"]:
            stats["p1_blocked"] += 1
            require(before["total_score"] <= 1, "P1 gate violated by baseline")
        elif k not in unstable and name in planned:
            evidence = read(OUT / "probes" / (name + ".json"))
            require(evidence["key"] == name and evidence["kind"] == x["kind"], "Wrong V9 data")
            both = evidence["modes"]
            stats["probed"] += 1
            if both["-O0"] and both["-O0"] == both["-O2"]:
                stats["reproducible"] += 1
                args = (*supplement(x["kind"], a[k]["source"]), both["-O0"])
                first = rule(a[k], *args)
                if first == rule(b[k], *args):
                    proposed = first
        out[k] = apply(before, proposed)
        if before != out[k]:
            edits[k] = proposed[0]
    rows = [dict(sample_id=k, output=v) for k, v in out.items()]
    require(validate(rows, set(old), 1, limits, {}) == out, "Invalid output")
    path = OUT / ("predictions.json" if public else "sample.json")
    write(path, rows, prediction=True)
    require(validate(read(path), set(old), 1, limits, {}) == out, "Serialization mismatch")
    write(OUT / ("changes.json" if public else "sample_changes.json"), edits)
    report = dict(n=len(out), changed=len(edits), by_rule=Counter(edits.values()), stats=stats,
                  baseline_sha256=expected, sha256=digest(path),
                  delta=Counter(out[k]["total_score"] - old[k]["total_score"] for k in edits),
                  rubric_changes=Counter(d for k in edits for d in limits
                                         if out[k]["rubric"][d] != old[k]["rubric"][d]))
    if public:
        previous, after = [[r["total_score"] for r in data.values()] for data in (old, out)]
        report.update(conditional_upper=qwk_upper_bound(previous, after, displayed=.9090),
                      public_score=None, baseline_qwk=.9090, baseline_mae=.9055,
                      conditional_mae_lower=max(0, .9055 - .00005
                                                - sum(abs(v-u) for u,v in zip(previous,after))/len(old)))
    else:
        report.update(v8=metrics(samples, old), v9=metrics(samples, out),
                      individual={rule_name: metrics(samples, {k: out[k] if edits.get(k) == rule_name
                                                               else old[k] for k in old})
                                  for rule_name in sorted(set(edits.values()))})
    return report


def main():
    require(not PRIVATE, "Public only")
    planned = {key(kind, src) for kind, src in jobs()}
    report = {split: run(root, planned) for root, split in ((SAMPLE, "sample"), (RELEASE, "public"))}
    write(OUT / "report.json", report)
    print(report)
    publish(DEST, {"predictions.json": (OUT / "predictions.json").read_bytes()})


if __name__ == "__main__":
    main()
