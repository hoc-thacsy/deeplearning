"""Offline ablations against V15. Public metrics are used only after grading."""
from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction as F
import json
from math import ceil

from src.experiments.round20 import FILES
from src.experiments.score_ceiling import ceiling
from src.experiments.task1_v15_bounds import LIMITS, check_margin
from src.experiments.task1_v5 import metrics
from src.experiments.task1_v6 import GCC11
from src.grading.refined import write
from src.paths import RELEASE, RESULTS_DIR, SAMPLE, RUNS
from src.probes import robust20
from src.quickcheck import load, read, require, validate
from src.submission_archive import digest
from src.verify_submissions import current_files, CURRENT

OUT = RUNS / "experiments/task1_after_v16"
TRIAL = RESULTS_DIR / "NOP_BAI/02_THU_NGHIEM/Task1_V17/predictions.json"
TRIAL_SHA = "1d55f91b1ee1d734a87185e71c9080d5345a7cca2d7b267be1a76056c2f79858"
VARIANTS = {
    "timeout": {"timeout"},
    "edge": {"edge"},
    "capacity": {"capacity"},
    "return": {"return", "tree_return", "mixed"},
    "conservative": {"timeout", "edge"},
    "stress": {"timeout", "edge", "return", "tree_return", "mixed"},
    "v17": {"timeout", "edge", "return", "tree_return"},
}


def bound(before, after):
    """Necessary drop in sum of squared errors for a display of 0.9287.

    q*E = 2*sum((p-mean(p))*y). Bound the residual term by the L1 error.
    The change in E depends only on the reference mean, also bounded by MAE.
    """
    n, absolute = len(before), 273
    require(n == len(after) == 328 and round(absolute/n, 4) == .8323, "Unexpected public sample")
    q, target = F("0.91805"), F("0.92865")
    m = F(sum(before), n)
    spread = sum((p-m)**2 for p in before)
    lower = (2*spread - 2*max(m, 10-m)*absolute)/q
    means = (m-F(absolute, n), m+F(absolute, n))
    delta = max(sum((z-p)*(z+p-2*y) for z, p in zip(after, before)) for y in means)
    need = (target-q)*lower - (1-target)*delta
    return dict(min_sse_drop=ceil(need), sse_drop_if_edits_exact=sum((z-p)**2 for z,p in zip(after, before)),
                ceiling=ceiling(before, after, .9180, .8323))


def certificate(before, after):
    """Exact lower bound for the frozen transition histogram and V15 aggregates."""
    require(len(before) == len(after) == 328, "Incomplete Task 1")
    margin = check_margin([before, after], [(F("0.9180"), F("0.8323"))], -1, F("0.89280"),
                          [(97260, 0, 29718)])
    require(margin < 0, "Lower bound is unproven for these predictions")
    return dict(lower_exclusive="0.89280", margin=str(margin))


def public_diagnosis(before, after):
    """Bound aggregate loss from the two displayed QWKs, without estimating individual labels."""
    require(len(before) == len(after) == 328, "Wrong snapshot length")
    n = len(before)
    m = F(sum(before), n)
    means = (m-F(273, n), m+F(273, n))
    q0, q1 = F("0.9180"), F("0.9123")
    eps = F(1, 20000)
    spread = sum((p-m)**2 for p in before)
    low = (2*spread-2*max(m, 10-m)*273)/(q0+eps)
    # y^2 <= 10y and |mean(y) - mean(p)| <= MAE.
    high = sum(p*p for p in before) + max((10-2*m)*n*u for u in means)
    delta = [sum((z-p)*(z+p-2*u) for p,z in zip(before, after)) for u in means]
    length = sum((z-p)**2 for p,z in zip(before, after))
    require(length == 112 and low + min(delta) > 0, "Unexpected V17 edits")
    # SSE(after)-SSE(before) = (q0-q1)E0 + (1-q1)(E1-E0).
    lower = (q0-q1-2*eps)*low + (1-q1-eps)*min(delta)
    upper = (q0-q1+2*eps)*high + (1-q1+eps)*max(delta)
    # Integer grades imply the loss has the same parity as the squared edits.
    losses = [i for i in range(ceil(lower), int(upper)+1) if (i-length) % 2 == 0]
    require(losses and max(delta) < length, "Invalid aggregate bounds")
    # For a common fraction a of the edits, (QWK(a)-q0)*E(a) = B*a-q0*length*a^2.
    # This continuous sensitivity check is not an admissible fractional submission.
    slope = length-min(losses)+(1-q0-eps)*(max(delta)-length)
    denom = low + min(delta)-length
    require(slope > 0 and denom > 0, "Bad interpolation bounds")
    gain = slope**2 / (4*(q0-eps)*length*denom)
    return dict(sse_increase=[min(losses), max(losses)], squared_edits=length,
                common_fraction_gain_upper=float(gain))


def check_trial(path=TRIAL):
    original = current_files()[0]
    require(digest(original) == CURRENT[0][-1] and digest(path) == TRIAL_SHA, "Wrong V15 or V17")
    ids = {r["sample_id"] for r in read(original)}
    if (RELEASE / "task1_grading.json").is_file():
        public = read(RELEASE / "task1_grading.json")["samples"]
        require(len(public) == 328 and ids == {r["sample_id"] for r in public}, "Wrong public IDs")
    base, trial = [validate(read(p), ids, 1, LIMITS, {}) for p in (original, path)]
    require(sum(base[k] != trial[k] for k in ids) == 8, "Unexpected edits")
    scores = [[row[k]["total_score"] for k in sorted(ids)] for row in (base, trial)]
    return bound(*scores) | certificate(*scores) | public_diagnosis(*scores)


def states(item, names):
    return [x for mode in item["runs"].values() for name in names for x in mode[name]]


def timeout_rule(old, current, repeat):
    # A correct answer in *any* build vetoes the edit. A repeat timeout on
    # new data is required, even if the original tests never terminated.
    return (all(len(t) >= 2 and set(t) <= {"time", "crash"} for t in old)
            and bool(current) and set(current) <= {"timeout", "crash", "wrong"}
            and all(obs.get("timeout", 0) >= 2 and not obs.get("ok")
                    for obs in (repeat["plain"], repeat["ubsan"])))


def single_rule(k, item, repeat, robust, base):
    if item["kind"] == "uniq":
        if len(robust) != 2:
            return None
        peak = states(item, ["peak"])
        if (base["rubric"]["complexity"] and peak == ["crash"]*10
                and all(run["large"].count("crash") >= 4 for run in robust)):
            return "capacity", dict(complexity=0)
        if (base["total_score"] == 10 and all(run["ordinary"] == ["ok"]*5 for run in robust)
                and all(set(run["boundary"]) & {"missing_count", "wrong"} for run in robust)
                and all(set(run["edge"] + run["peak"]) & {"missing_count", "wrong"}
                        for run in item["runs"].values())):
            return "edge", dict(edge_case=1)
        return None
    if not repeat:
        return None
    old = [read(cc / "rl/tests" / (k+".json"))["tests"] for cc in (GCC11, RUNS)]
    current = states(item, ["example", "ordinary", "edge"])
    if timeout_rule(old, current, repeat):
        return "timeout", dict(logic=0, edge_case=0, complexity=0)
    # Sensitivity analysis only. UB may produce correct output on teacher's GCC.
    if (item["kind"] == "arm" and set(old[1]) <= {"crash", "time"}
            and repeat["ubsan"].get("return", 0) >= 2 and not repeat["plain"].get("ok")):
        for cc in (GCC11, RUNS):
            checks = read(cc / "refined/probes" / (k+".json"))["checks"]
            if sum(c == "return" for c, _ in checks) < 2:
                return None
        reason = "return" if set(current) <= {"timeout", "crash"} else "mixed"
        return reason, dict(io_format=0, logic=0, edge_case=0)
    return None


def tree_rule(k, item, gate, base):
    if not gate["group"].endswith("_pass") or base["total_score"] < 5:
        return None
    if not all(len(run) == 6 and not any(run.values()) for run in item["runs"].values()):
        return None
    for cc in (GCC11, RUNS):
        issues = read(cc / "refined/probes" / (k+".json"))["issues"]
        if issues.get("2", [None])[0] != "return":
            return None
    # Remove P2's four points, using the same total-to-rubric allocation as evidence.score.
    from src.grading.evidence import DIMS, multi_rubric
    return "tree_return", dict(zip(DIMS, multi_rubric(base["total_score"]-4), strict=True))


def proposals(root, base, probes):
    gate, limits, repeat, trees = probes
    robust = {}
    for job in robust20.jobs(root):
        k, cache, kind, _ = job
        if kind == "uniq":
            require((robust20.OUT / "checks" / (cache+".json")).is_file(), "Missing archived panel")
            robust[k] = robust20.collect(job)
    proposals = {}
    for k, old in base.items():
        rule = None
        if k in limits:
            rule = single_rule(k, limits[k], repeat.get(k), robust.get(k, []), old)
        elif k in trees:
            rule = tree_rule(k, trees[k], gate[k], old)
        if rule:
            name, patch = rule
            rubric = old["rubric"] | patch
            if rubric != old["rubric"]:
                proposals[k] = name, dict(rubric=rubric, total_score=sum(rubric.values()))
    return proposals


def confirm_zero(data, changes):
    """Post-selection diagnostic. Never changes scores."""
    counts = []
    require(sum(r["group"] == "control" for r in data.values()) == 3, "Missing zero controls")
    for k, item in data.items():
        runs = item["runs"]
        require(set(runs) == {"-O0", "-O2"} and all(len(x) == 5 for x in runs.values()), "Short zero panel")
        if item["group"] == "control":
            require(all(all(a == b == "ok" for a,b in x) for x in runs.values()), "Zero control failed")
        if k in changes and changes[k][0] == "edge":
            counts.append(sum(a == c == "ok" and b == d == "wrong"
                              for (a,b), (c,d) in zip(runs["-O0"], runs["-O2"], strict=True)))
    require(len(counts) == sum(rule == "edge" for rule, _ in changes.values()), "Missing zero evidence")
    return sorted(counts)


def audit(probes):
    gate, limits, repeat, trees = probes
    counts = Counter()
    for k, item in gate.items():
        runs = [x for r in item["runs"].values() for x in r.values()]
        group = item["group"]
        if group == "control":
            # listB intentionally populates years and eras only.
            expected = "dates" if k == "listB" else "ok"
            require(runs and all(x == [True, expected] for x in runs), "Failed CSV control")
        counts[group] += 1
        counts[group+"_calls"] += len(runs)
        counts[group+"_no_driver"] += not runs
        counts[group+"_names_all"] += bool(runs) and all(x[0] for x in runs)
        counts[group+"_full_any"] += any(x[1] == "ok" for x in runs)
        counts[group+"_full_all"] += bool(runs) and all(x[1] == "ok" for x in runs)
        counts[group+"_p2"] += item["p2"]
    require((counts["public_blocked"], counts["public_pass"], counts["control"]) == (40, 21, 6),
            "Incomplete P1 data")
    for item in limits.values():
        names = ["example", "ordinary", "edge"] + (["peak"] if item["kind"] == "uniq" else [])
        obs = states(item, names)
        require(len(obs) == (34 if "peak" in names else 24), "Incomplete panel")
        if item["group"] == "control":
            require(set(obs) == {"ok"}, "Single control failed")
        counts["single_"+item["group"]] += 1
        counts["single_calls_"+item["group"]] += len(obs)
    require(counts["single_control"] == 9 and counts["single_public"] == 186, "Incomplete singles")
    require(len(repeat) >= 6 and sum(r["group"] == "control" for r in repeat.values()) == 6,
            "Repeat controls missing")
    for item in repeat.values():
        if item["group"] == "control":
            require(all(set(item[g]) == {"ok"} for g in ("plain", "ubsan")), "Repeat control failed")
    require(set(trees) == {k for k, item in gate.items() if item["kind"] == "tree" and
                           item["group"] in ("public_pass", "control")}, "Missing tree probes")
    for item in trees.values():
        complete = all(len(run) == 6 and all(run.values()) for run in item["runs"].values())
        if item["group"] == "control":
            require(complete, "Tree control failed")
        else:
            counts["tree_complete"] += complete
            counts["tree_runnable"] += all(bool(run) for run in item["runs"].values())
            for case in next(iter(item["runs"].values())):
                counts["tree_"+case] += all(run.get(case, False) for run in item["runs"].values())
    return counts


def main():
    from src.experiments.course_audit import evidence_stamp

    datasets = [load(root) for root in (SAMPLE, RELEASE)]
    stamp = evidence_stamp(*datasets)
    for cc in (GCC11, RUNS):
        require(stamp == (cc / "evidence_inputs.sha256").read_text().strip(), "Wrong inputs")
    probes = [read(RUNS / f"task1_{name}.json") for name in ("recheck", "limits", "repeat", "tree")]
    report = dict(inputs=stamp, checks=audit(probes))
    for root, data in zip((SAMPLE, RELEASE), datasets, strict=True):
        _, limits, _, tables, sources = data
        public = root == RELEASE
        path = current_files()[0] if public else RUNS / "experiments/task1_v15/sample.json"
        if public:
            require(digest(path) == CURRENT[0][-1], "Changed V15")
        base = validate(read(path), set(sources), 1, limits, {})
        changes = proposals(root, base, probes)
        stats = report["public" if public else "sample"] = {}
        if public:
            report["paired_zero_failures"] = confirm_zero(read(RUNS / "task1_zero.json"), changes)
            trial = validate(read(FILES[0]), set(sources), 1, limits, {})
            report["v16"] = Counter(d for k, o in base.items() for d in limits
                                    if o["rubric"][d] != trial[k]["rubric"][d])
        else:
            labels = list(tables[0].values())
            stats["v15"] = metrics(labels, base)
            errors = {k: base[k]["total_score"]-item["output"]["total_score"] for k,item in tables[0].items()}
            report["sample_sse"] = sum(d*d for d in errors.values())
            report["blocked_sse"] = sum(d*d for k,d in errors.items()
                                        if probes[0].get(k, {}).get("group") == "sample_blocked")
        for version, enabled in VARIANTS.items():
            out = base | {k: new for k, (rule, new) in changes.items() if rule in enabled}
            records = [dict(sample_id=k, output=row) for k,row in out.items()]
            require(validate(records, set(base), 1, limits, {}) == out, "Invalid trial")
            require(all(out[k] == base[k] for k, r in probes[0].items()
                        if k in base and r["group"].endswith("_blocked")), "P1 violated")
            diff = Counter(f'{old["total_score"]}->{out[k]["total_score"]}'
                           for k, old in base.items() if old != out[k])
            stats[version] = dict(changes=diff)
            if public:
                scores = [[r[k]["total_score"] for k in base] for r in (base, out)]
                stats[version].update(bound(*scores))
                if version == "v17":
                    stats[version].update(certificate(*scores))
                write(OUT / version / "predictions.json", records)
            else:
                stats[version].update(metrics(labels, out))
    report["v17_observed"] = check_trial(OUT / "v17/predictions.json")
    write(OUT / "report.json", report)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check the packaged trial without probe caches")
    if parser.parse_args().check:
        print(check_trial())
        print(TRIAL, TRIAL_SHA)
    else:
        main()
