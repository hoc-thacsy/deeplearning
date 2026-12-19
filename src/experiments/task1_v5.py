"""Independent Task 1 ablations using only code, exam metadata and sandbox observations."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from src.grading.evidence import DIMS, features
from src.grading.improve_task13 import grade
from src.grading.refined import write
from src.models.joint_llm import KINDS, clean
from src.paths import RELEASE, RUNS, SAMPLE
from src.probes import detail_probes, probe_task13, probe_task1_v4
from src.probes.probe_cpp import build, sandbox
from src.quickcheck import grading, read, require, validate
from src.submission_archive import V4_SHA, digest
from src.tasks.task1_v4 import CASES, DEST as SCORED_V4, qwk_upper_bound, recover

OUT = RUNS / "experiments/task1_v5"
# Each ordinary array has repeated, non-sorted values and at least 3 distinct keys.
ARRAYS = (
    (7, 4, 7, 9, 2, 4), (9, 9, 5, 1, 5, 9), (8, 3, 8, 7, 3),
    (6, 2, 2, 5, 6, 6, 8), (3, 1, 3, 8, 7, 1, 4), (5, 8, 3, 8, 5),
    (-7, 0, 4, -7, 0), (0, -1, 4, 7, -1), (8, -5, 1, -5, 8),
    (10**9, -10**9, 1, 2, 1), (0,), (6,) * 12,
)


def array_result(values, stdout):
    """Require all tokens. Never award partial credit for a count or substring alone."""
    ref = list(map(str, dict.fromkeys(values)))
    count = str(len(ref))
    tokens = stdout.split()
    if not tokens or not all(re.fullmatch(r"-?\d+", s) for s in tokens):
        return "invalid"
    if tokens == [count, *ref]:
        return "exact"
    if len(ref) < 3:
        return "invalid"
    if tokens == ref:
        return "no_count"
    if len(tokens) == len(ref) and set(tokens) == set(ref):
        return "unordered"
    if len(tokens) == len(ref) and tokens[0] == count and tokens[1:] in (ref[1:], ref[:-1]):
        return "off_by_one"
    if len(tokens) == len(ref) + 2 and tokens[:-1] == [count, *ref]:
        return "off_by_one"
    if len(tokens) == len(ref) + 1:
        if tokens[1:] == ref:
            return "wrong_count"
        tokens = tokens[1:]
    if len(tokens) == len(ref) and set(tokens) == set(ref):
        return "unordered"
    return "invalid"


def extra_evidence(row):
    x = row["x"]
    src = row["source"]
    if x["kind"] == "uniq" and x["compiled"] and not row["v4"][2]:
        with TemporaryDirectory(dir="/tmp") as temp:
            folder = Path(temp)
            require(build(folder, src)[0], "Unstable compile result")
            checks = []
            for values in ARRAYS:
                stdin = str(len(values)) + "\n" + " ".join(map(str, values)) + "\n"
                rc, out = sandbox(folder, ["./main"], stdin)
                checks.append("failed" if rc else array_result(values, out))
            return {"array": checks}
    if x["multi"] or x["compiled"]:
        return {}
    # Diagnostic copy only, never mark the original as compilable.
    reason = x["raw"]["err"]
    if reason == "'::main' must return 'int'":
        src = re.sub(r"\bvoid\s+main\s*\(", "int main(", src, count=1)
    elif reason.startswith("'pow' was not declared"):
        src = "#include <cmath>\n" + src
    elif reason.startswith("'strlen' was not declared"):
        src = "#include <cstring>\n" + src
    else:
        return {}
    with TemporaryDirectory(dir="/tmp") as temp:
        return {"compat": probe_task13.single_retry(Path(temp), x["kind"], src)}


def independent_v4(row, retry):
    # score(arm=1) eagerly constructs an array of all arms, including one using
    # model[2]. Check model independence at both endpoints without any LLM cache.
    x = row["x"]
    require(not (x["compiled"] and x["multi"] and not x["pass1"]
                 and not x["blocked"] and "1" not in x["missing"]), "P1 needs an LLM decision")

    def endpoint(values):
        return grade(dict(row, x=dict(x, model=values)), retry)[0]

    low = endpoint((0,) * 6)
    require(low == endpoint((1, 1, 4, 2, 1, 1)), "LLM-dependent grade")
    if x["model"] is not None:
        require(grade(row, retry)[0] == low, "Qwen cross-check failed")
    return low


def evidence(root, samples):
    rows = {}
    for sample in samples:
        k, inp = sample["sample_id"], sample["input"]
        src = (root / inp["code_file"]).read_text(encoding="utf-8-sig")
        probe = read(RUNS / "rl/tests" / (k + ".json"))
        kind = KINDS[inp["exam_id"]]
        detail = read(detail_probes.OUT / "probes" / (k + ".json"))
        require(probe["kind"] == kind and probe["revision"] == 4
                and detail["key"] == detail_probes.signature(src, kind), "Stale observations")
        llm = RUNS / "rl/llm" / (k + ".json")
        model = read(llm)["values"] if llm.exists() else None
        rows[k] = dict(x=features(src, probe, model), source=src, detail=detail, retry={}, checks={})
    require(len(rows) == len(samples), "Duplicate sample")
    for k, _, _, _, key in probe_task13.jobs(root, rows):
        data = read(probe_task13.OUT / "probes" / (k + ".json"))
        require(data["key"] == key, "Stale retries")
        rows[k]["retry"] = data
    for k, part, _, expected, key in probe_task1_v4.jobs(root, rows):
        rec = read(probe_task1_v4.OUT / (key + ".json"))
        checks = rec["checks"]
        require(rec["key"] == key and rec["part"] == part and len(expected) == CASES[part]
                and (checks == ["unsupported"] or (len(checks) == len(expected)
                     and set(checks) <= {"ok", "wrong", "crash", "timeout"})), "Invalid V4 checks")
        rows[k]["checks"][part] = checks
    for k, row in rows.items():
        row = rows[k] = recover(row, row["checks"])
        row["v4"] = independent_v4(row, row["retry"])
    with ThreadPoolExecutor(max_workers=3) as pool:
        for row, extra in zip(rows.values(), pool.map(extra_evidence, rows.values())):
            row.update(extra)
    return rows


def proposal(row):
    x = row["x"]
    points = row["v4"].copy()
    if x["multi"]:
        if not x["compiled"] or not x["pass1"] or x["blocked"]:
            require(sum(points) <= 1, "P1 gate")
            return points, None
        # P4 failed the original head-deletion scenario. Only count if the
        # no-op control AND actual middle/tail deletions passed in isolation.
        checks = row["checks"].get("4", [])
        if (x["parts"].get("4") in ("crash", "time") and len(checks) == CASES["4"]
                and checks[5] == "ok" and checks[7:].count("ok") >= 2 and sum(points) < 9
                and points[2] < 4):
            points[2] += 1
            return points, "p4_partial"
    elif "array" in row:
        # At least four corroborating duplicate-rich cases, excluding singletons.
        counts = Counter(row["array"][:-2])
        if sum(counts[s] for s in ("exact", "no_count", "off_by_one", "wrong_count", "unordered")) >= 4:
            points[2] = 2
            return points, "array_partial"
    elif "compat" in row:
        checks = row["compat"].get("results", [])
        if len(checks) >= 20 and set(checks) <= {"ok", "padding", "presentation"}:
            points[2] = 2
            return points, "compiler_compat"
    elif x["compiled"] and x["pow"]:
        code = clean(row["source"])
        if (re.search(r"\bint\s+pow\s*\(\s*int\s+\w+\s*,\s*int\s+\w+\s*\)\s*\{", code)
                and not re.search(r"\b(?:cmath|math\.h)\b|::\s*pow\b|#\s*define\s+pow\b", code)):
            adjusted = independent_v4(dict(row, x=dict(x, pow=False)), row["retry"])
            if adjusted != points:
                return adjusted, "local_pow"
    return points, None


def metrics(samples, rows):
    ids = [s["sample_id"] for s in samples]
    gold = [s["output"] for s in samples]
    return dict(grading([g["total_score"] for g in gold], [rows[k]["total_score"] for k in ids]),
                exact={d: sum(g["rubric"][d] == rows[k]["rubric"][d]
                              for k, g in zip(ids, gold)) for d in DIMS})


def reference_patch(scored, base, after):
    """Only transfer a change if the historical and rerun rubrics agree on that row."""
    out = []
    for row in scored:
        k = row["sample_id"]
        rubric = row["output"]["rubric"]
        if base[k] == after[k] or [rubric[d] for d in DIMS] != base[k]:
            out.append(row)
        else:
            out.append(dict(sample_id=k, output=dict(rubric=dict(zip(DIMS, after[k])),
                                                     total_score=sum(after[k]))))
    return out


def run(root, name):
    samples = read(root / "task1_grading.json")["samples"]
    limits = {d["name"]: d["range"][1] for d in read(root / "label_space.json")["rubric"]["dimensions"]}
    rows = evidence(root, samples)
    dest = OUT / name
    changed, audit = {}, {}
    base, after = {}, {}
    paired = Counter()
    for k, row in rows.items():
        x = row["x"]
        base[k] = row["v4"]
        after[k], rule = proposal(row)
        if rule:
            changed[k] = rule
        if x["blocked"]:
            attempts = row["retry"].get("attempts", {})
            paired["blocked"] += 1
            paired["tested"] += bool(attempts)
            paired["names_only_pass"] += any(v["passed"] for v in attempts.values())
            require(after[k] == base[k] and sum(after[k]) <= 1, "Bypassed P1")
        if "array" in row or "compat" in row or rule:
            audit[k] = dict(rule=rule, before=sum(base[k]), after=sum(after[k]),
                            **{f: row[f] for f in ("array", "compat", "checks") if row.get(f)})
    write(dest / "audit.json", audit)
    report = dict(n=len(rows), p1=dict(paired), changes=dict(Counter(changed.values())),
                  qwen_cross_checked=sum(r["x"]["model"] is not None for r in rows.values()))
    for version, pts in (("v4", base), ("v5", after)):
        result = [dict(sample_id=k, output=dict(rubric=dict(zip(DIMS, v)), total_score=sum(v)))
                  for k, v in pts.items()]
        path = dest / ("predictions.json" if version == "v5" else "baseline.json")
        by_id = validate(result, set(rows), 1, limits, {})
        write(path, result, prediction=True)
        require(read(path) == result, "Serialization mismatch")
        report[version] = {"sha256": digest(path)}
        if root == SAMPLE:
            report[version]["all"] = metrics(samples, by_id)
            for kind in ("single_problem", "multi_problem"):
                group = [s for s in samples if s["input"]["exam_type"] == kind]
                report[version][kind] = metrics(group, by_id)
            report[version]["large_blocked"] = sum(
                rows[s["sample_id"]]["x"]["blocked"] and
                abs(s["output"]["total_score"] - sum(pts[s["sample_id"]])) >= 3 for s in samples)
    if root == RELEASE:
        report["matches_archived_v4"] = report["v4"]["sha256"] == V4_SHA
        if SCORED_V4.is_file():
            require(digest(SCORED_V4) == V4_SHA, "Unknown reference V4")
            scored = read(SCORED_V4)
            validate(scored, set(rows), 1, limits, {})
            patched = reference_patch(scored, base, after)
            validate(patched, set(rows), 1, limits, {})
            write(dest / "from_scored_v4.json", patched, prediction=True)
            report["transferred"] = sum(a != b for a, b in zip(scored, patched))
            report["conditional_qwk_upper"] = qwk_upper_bound(
                [r["output"]["total_score"] for r in scored],
                [r["output"]["total_score"] for r in patched], 0.8991)
        else:
            key = "conditional_qwk_upper" if report["matches_archived_v4"] else "if_rerun_scored_0.8991_upper"
            report[key] = qwk_upper_bound([sum(v) for v in base.values()],
                                          [sum(v) for v in after.values()], 0.8991)
    return report


def main():
    require(read(probe_task1_v4.OUT.parent / "controls.json") ==
            {kind + p: n for kind in ("list", "tree", "battle") for p, n in CASES.items()},
            "Missing V4 controls")
    report = dict(sample=run(SAMPLE, "sample"), public=run(RELEASE, "public"))
    write(OUT / "report.json", report)
    print(report)


if __name__ == "__main__":
    main()
