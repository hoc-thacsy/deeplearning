"""Task 1 V15 trial. Cross-check component errors with paired independent C++ panels."""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import re

from src.experiments.audit_v11_policy import exercise, verdict
from src.experiments.package_trials import publish
from src.experiments.round17_judge import score
from src.experiments.task1_v6 import GCC11, load_evidence, metrics
from src.experiments.task1_v8 import apply as update
from src.experiments.task1_v12 import V11, V11_SHA
from src.experiments.task1_v15_bounds import FILE, LIMITS, verify
from src.grading.refined import write
from src.models.joint_llm import PRIVATE, clean, csv_for
from src.paths import RUNS, SAMPLE, RELEASE
from src.probes import round17, task1_v15 as probes
from src.probes.task1_v15 import OUT
from src.quickcheck import require, read, validate
from src.submission_archive import digest


def proposal(row, previous, panel, votes):
    x, t = row["x"], row["v5"]
    if (
        not panel
        or not votes
        or x["multi"]
        or x["blocked"]
        or not x["compiled"]
        or x["hard"]
        or x["pow"]
        or x["counts"]["time"]
        or not round17.complete(x["kind"], previous)
    ):
        return None
    a, b = votes
    p = Counter(sum(previous[0].values(), []))
    m = Counter(sum(panel.values(), []))
    code = clean(row["source"])
    logic = min(a[1], b[1])

    def all_match(label, *groups):
        return all(panel.get(g) and set(panel[g]) == {label} for g in groups)

    if x["kind"] == "name":
        if x["counts"]["crash"] or p["crash"] or m["crash"]:
            return None
        if t[2] == 2 and t[1] and p["ok"] >= 64 and m["ok"] >= 48 and x["f"] >= 0.45 and logic >= 2:
            return "prefix_core", {2: 3}
        if t[2] == 2 and m["prefix"] == 64 and p["valid"] == 96 and x["f"] <= 0.25:
            return "nonminimal", {2: 1}
        if t[2] == 2 and not t[1] and m["nul"] >= 48 and p["layout"] >= 64:
            return "nul_output", {2: 3}
        if t[2] == 0 and t[1]:
            if m["left"] >= 24 and p["no_last"] >= 48:
                return "first_prefix", {2: 1}
            if logic >= 2 and m["nul"] >= 8 and p["ok"] > 0 and p["layout"] > 0:
                return "partial_layout", {2: 1}
            if m["wrong"] == 64 and p["wrong"] == 96 and re.search(r'cout\s*<<\s*"[^"]+[:?] *"', code):
                return "extra_prompt", {1: 0}
        # Missing the initial still incurs the I/O and logic deductions.
        if (
            t[2] == 2
            and not t[3]
            and min(a[2], b[2]) >= 1
            and all_match("ok", "same")
            and m["right"] >= 40
            and p["no_first"] >= 64
        ):
            return "equal_initials", {3: 1}
    if x["kind"] == "uniq":
        if t[2] == 2 and m["extra"] >= 56 and p["extra_tail"] >= 96 and logic >= 3:
            return "extra_element", {2: 3}
        if t[2] == 2 and m["drop_first"] >= 56 and p["drop_first"] >= 96 and logic >= 3:
            return "first_missing", {2: 3}
        # Separate feasible execution at the maximum size from incorrect output values.
        if (
            not t[4]
            and min(a[3], b[3]) == 1
            and logic >= 2
            and not (m["crash"] or p["crash"] or x["counts"]["crash"])
            and all(
                set(panel[g]) <= {"ok", "order", "wrong"} for g in ("max_unique", "max_repeat", "max_equal")
            )
            and (
                m["ok"] >= 68
                and p["ok"] >= 88
                or set(m) <= {"ok", "order"}
                and set(p) <= {"permutation", "ok"}
            )
        ):
            return "large_arrays", {4: 1}
        if t[2] == 2 and not t[3] and x["f"] < 0.10 and m["wrong"] >= 72 and p["wrong"] >= 100:
            return "rare_match", {2: 1}
        if not t[1] and not t[3] and all_match("missing_count", "equal", "one") and logic >= 1:
            return "singleton_values", {3: 1}
        if not t[2] and all_match("prompt", "distinct", "max_unique") and p["decorated"] >= 16:
            return "distinct_input", {2: 1}
        if t[1] and not t[2]:
            if m["wrong"] == 78 and p["wrong"] == 108 and not re.search(r"\b(?:cin|scanf|getline)\b", code):
                return "no_input", {1: 0}
            if p["compact"] >= 16 and all_match("compact", "distinct", "max_unique") and m["wrong"] >= 56:
                return "no_separator", {1: 0}
    return None


def strict_ablation(root, samples, base, rows):
    """Experimental alternative only. Do not mix a failed P1 with dependent credit."""
    exams = {r["exam_id"]: r for r in read(root / "exams.json")["exams"]}
    jobs = []
    for s in samples:
        k = s["sample_id"]
        r = rows[k]
        if r["x"]["multi"] and base[k]["total_score"] > 1:
            jobs.append((k, r["x"]["kind"], r["source"], csv_for(exams[s["input"]["exam_id"]])))
    path = OUT / "sample_p1.json" if root == SAMPLE else OUT.parent / "audit_v11_policy/diagnostics.json"
    if not path.exists():
        with ThreadPoolExecutor(4) as pool:
            write(path, dict(pool.map(exercise, jobs)))
    data = read(path)
    require(set(data) == {j[0] for j in jobs}, "Missing P1 evidence")
    gates = {k: verdict(v) for k, v in data.items()}
    variant = base.copy()
    for k, state in gates.items():
        if state not in ("full_match", "depends_on_input"):
            variant[k] = update(base[k], ("cap", {i: 0 for i in range(1, 6)}))
            require(variant[k]["total_score"] == 1, "Unexpected P1 cap")
    report = dict(
        tested=len(jobs), by_gate=Counter(gates.values()), changed=sum(variant[k] != base[k] for k in base)
    )
    if root == SAMPLE:
        report.update(metrics(samples, variant))
    return report


def run(root):
    public = root == RELEASE
    name = "public" if public else "sample"
    samples = read(root / "task1_grading.json")["samples"]
    ids = {s["sample_id"] for s in samples}
    require(len(ids) == len(samples) == (328 if public else 32), "Unexpected release")
    limits = {d["name"]: d["range"][1] for d in read(root / "label_space.json")["rubric"]["dimensions"]}
    require(limits == LIMITS, "Unexpected scale")
    baseline = V11 if public else OUT.parent / "task1_v11/sample.json"
    expected = V11_SHA if public else read(OUT.parent / "task1_v11/report.json")["sample"]["sha256"]
    require(digest(baseline) == expected, "Changed V11")
    base = validate(read(baseline), ids, 1, limits, {})
    evidence = [load_evidence(cc, root, samples, base) for cc in (GCC11, RUNS)]
    strict = strict_ablation(root, samples, base, evidence[0])
    votes = score(root)
    prior = {j[0]: round17.collect(j) for j in round17.jobs(root)}
    cases = list(probes.jobs(root))
    unique = {j[1]: j for j in cases}
    with ThreadPoolExecutor(5) as pool:
        checked = dict(zip(unique, pool.map(probes.collect, unique.values()), strict=True))
    output = base.copy()
    edits = {}
    count = Counter()
    for k, key, kind, _ in cases:
        panel = checked[key]
        if not panel or k not in prior or k not in votes:
            continue
        left, right = [proposal(cc[k], prior[k], panel, votes[k]) for cc in evidence]
        if left and left == right:
            output[k] = update(base[k], left)
            edits[k] = left[0]
            count[kind] += 1
    for k, old in base.items():
        if evidence[0][k]["x"]["multi"]:
            require(old == output[k], "Unexpected multi-problem edit")
            if any(not cc[k]["x"]["pass1"] for cc in evidence):
                require(output[k]["total_score"] <= 1, "P1 regression")
        d = abs(output[k]["total_score"] - old["total_score"])
        require(d == int(k in edits), "Expected a single point change")
    records = [dict(sample_id=k, output=row) for k, row in output.items()]
    require(validate(records, ids, 1, limits, {}) == output, "Invalid V15")
    path = OUT / ("predictions.json" if public else "sample.json")
    require(not path.exists() or read(path) == records, "Candidate changed")
    write(path, records, prediction=True)
    report = dict(
        n=len(output),
        baseline_sha256=digest(baseline),
        sha256=digest(path),
        strict_p1=strict,
        checked_rows=len(cases),
        unique_programs=len(unique),
        complete_unique=sum(map(bool, checked.values())),
        changed=len(edits),
        by_kind=count,
        by_rule=Counter(edits.values()),
    )
    if public:
        before, after = [[v[k]["total_score"] for k in base] for v in (base, output)]
        # A second pair of seeds tests rule stability. It cannot change the candidate.
        held = [j for j in cases if j[0] in edits]
        misses = []
        with ThreadPoolExecutor(5) as pool:
            for job, panel in zip(held, pool.map(lambda j: probes.collect(j, True), held), strict=True):
                k = job[0]
                a, b = [proposal(cc[k], prior[k], panel, votes[k]) for cc in evidence]
                if not a or a != b or a[0] != edits[k] or update(base[k], a) != output[k]:
                    misses.append(dict(rule=edits[k], observed=Counter(sum(panel.values(), []))))
        report["replication"] = dict(n=len(held), confirmed=len(held) - len(misses), misses=misses)
        report["rubric_changes"] = {
            d: sum(base[k]["rubric"][d] != output[k]["rubric"][d] for k in base) for d in limits
        }
        report.update(
            public_score=None,
            delta=Counter(y - x for x, y in zip(before, after) if x != y),
            certificates=verify(path),
        )
    else:
        report.update(v11=metrics(samples, base), v15=metrics(samples, output))
    write(OUT / (name + "_changes.json"), edits)
    return report


def main():
    require(not PRIVATE, "Public trial only")
    report = dict(sample=run(SAMPLE), public=run(RELEASE))
    write(OUT / "report.json", report)
    publish(FILE.parent, {FILE.name: (OUT / "predictions.json").read_bytes()})
    print(report)


if __name__ == "__main__":
    main()
