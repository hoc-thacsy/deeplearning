"""V12. Distinguish isolated prefix and output defects from incomplete algorithms."""
from collections import Counter

from src.experiments.package_trials import publish
from src.experiments.score_ceiling import ceiling
from src.experiments.task1_v6 import GCC11, load_evidence, metrics
from src.experiments.task1_v8 import apply
from src.experiments.task1_v9 import TRIAL
from src.grading.refined import write
from src.models.joint_llm import PRIVATE
from src.paths import RELEASE, SAMPLE, RUNS
from src.probes.task1_v12 import OUT, collect, jobs
from src.probes.task1_v12_validation import pattern, validate_cases
from src.quickcheck import read, require, validate
from src.submission_archive import digest

V11 = TRIAL / "Task1_V11/predictions.json"
V11_SHA = "75464324e1047542cbf60c9155099ef940004816725bf3825c1108e8582bedec"


def proposal(row, reason, validation):
    x, pts = row["x"], row["v5"]
    plain, optimized = validation
    if (x["multi"] or x["blocked"] or not x["compiled"] or pts[2] != 2
            or x["hard"] or x["pow"] or x["counts"]["time"] or x["counts"]["crash"]
            or plain != optimized or len(plain) != 40):
        return None
    if x["kind"] == "name" and pts[1]:
        if reason in ("tie", "after_cut"):
            error = "extended" if reason == "tie" else "filtered"
            if (set(plain) <= {"ok", error} and plain.count("ok") > len(plain)//2
                    and x["f"] > .5):
                return reason, {2: 3}
        if reason == "join_all" and x["f"] <= .25 and plain == ["concatenated"] * 40:
            return reason, {2: 1}
    if (x["kind"] == "uniq" and reason in ("no_first", "extra_last")
            and plain == [reason] * 40 and not pts[3]):
        return reason, {2: 3}
    return None


def run(root):
    public = root == RELEASE
    group = "public" if public else "sample"
    prev = OUT.parent / "task1_v11"
    path = V11 if public else prev / "sample.json"
    expected = V11_SHA if public else read(prev / "report.json")["sample"]["sha256"]
    require(digest(path) == expected, "V11 mismatch")
    samples = read(root / "task1_grading.json")["samples"]
    dims = read(root / "label_space.json")["rubric"]["dimensions"]
    limits = {d["name"]: d["range"][1] for d in dims}
    base = validate(read(path), {s["sample_id"] for s in samples}, 1, limits, {})
    first, second = [load_evidence(cache, root, samples, base) for cache in (GCC11, RUNS)]
    out, changes, stats, validation = base.copy(), {}, Counter(), {}
    for job in jobs(root):
        k, _, kind, _ = job
        stats["eligible"] += 1
        runs = collect(job)
        stats["same_complete"] += int(len(runs[0]) == 64 and runs[0] == runs[1])
        reason = pattern(kind, runs)
        if reason is None:
            continue
        stats["diagnosed"] += 1
        held = validate_cases(job)
        stats["validation_agree"] += int(held[0] == held[1])
        validation[k] = dict(reason=reason, counts=Counter(held[0]), agree=held[0] == held[1])
        change = proposal(first[k], reason, held)
        if change and change == proposal(second[k], reason, held):
            out[k] = apply(base[k], change)
            changes[k] = change[0]
    for k in out:
        if first[k]["x"]["multi"]:
            require(out[k] == base[k], "Multi-problem change")
        if any(data[k]["x"]["blocked"] for data in (first, second)):
            require(out[k] == base[k] and out[k]["total_score"] <= 1, "P1 regression")
    records = [dict(sample_id=k, output=v) for k, v in out.items()]
    require(validate(records, set(base), 1, limits, {}) == out, "Invalid V12")
    dest = OUT / ("predictions.json" if public else "sample.json")
    require(not dest.exists() or read(dest) == records, "Different V12 file")
    write(dest, records, prediction=True)
    write(OUT / (group + "_details.json"), dict(changed=changes, validation=validation))
    report = dict(n=len(base), changed=len(changes), stats=stats, by_rule=Counter(changes.values()),
                  delta=Counter(out[k]["total_score"] - base[k]["total_score"] for k in changes),
                  sha256=digest(dest), baseline_sha256=digest(path))
    if public:
        scores = [[v[k]["total_score"] for k in base] for v in (base, out)]
        report.update(public_score=None, reference_qwk=.9146, reference_mae=.8567,
                      conditional_upper=ceiling(*scores, .9146, .8567))
    else:
        report.update(v11=metrics(samples, base), v12=metrics(samples, out))
    return report


def main():
    require(not PRIVATE, "Public only")
    report = dict(sample=run(SAMPLE), public=run(RELEASE))
    write(OUT / "report.json", report)
    print(report)
    publish(TRIAL / "Task1_V12", {"predictions.json": (OUT / "predictions.json").read_bytes()})


if __name__ == "__main__":
    main()
