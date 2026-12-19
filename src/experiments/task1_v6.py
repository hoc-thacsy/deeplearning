"""Task 1 V6. Evaluate changes independently, then require GCC 11/15 agreement."""
from collections import Counter
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from src.experiments.task1_v5 import metrics
from src.grading.evidence import DIMS, features
from src.grading.refined import write
from src.models.joint_llm import KINDS
from src.paths import RELEASE, RUNS, SAMPLE
from src.probes.detail_probes import extra_cases, signature
from src.probes.probe_cpp import build, cases, sandbox
from src.probes.probe_task1_v4 import jobs as function_jobs
from src.probes.probe_task13 import jobs as retry_jobs
from src.quickcheck import read, require, validate
from src.submission_archive import digest

EXPERIMENTS = RUNS / "experiments"
GCC11 = EXPERIMENTS / "gcc11"
STABLE = EXPERIMENTS / "stability"
OUT = EXPERIMENTS / "task1_v6"
RULES = ("prompt", "commented_boundary", "p2_boundary", "peak_size", "repeat_timeout")


def tests_for(kind):
    return [*cases(kind), *extra_cases(kind)]


def boundary_credit(kind, checks):
    """Require every extreme case of both sizes to pass, not only an overall majority."""
    examples = tests_for(kind)
    if len(checks) != len(examples) or checks.count("ok") <= len(checks) / 2:
        return False
    seen = set()
    maximum = {"arm": 10**9, "name": 10, "uniq": 10000}[kind]
    for (stdin, _), result in zip(examples, checks):
        sizes = set(map(len, stdin.split())) if kind == "name" else {int(stdin.split()[0])}
        extreme = sizes & {1, maximum}
        if extreme and result != "ok":
            return False
        seen.update(extreme)
    return seen == {1, maximum}


def prompt_body(kind, out):
    """Accept a single input prompt followed by a complete, correctly cased answer."""
    match = re.fullmatch(r"((?:Input|Enter|Nhap) [^:\r\n\d]{1,60}:[ \t]*(?:\r?\n)?)(\S.*)",
                         out.rstrip(), re.S)
    if not match:
        return None
    prefix, answer = match.groups()
    if kind == "arm":
        valid = answer in {"True", "False"}
    elif kind == "name":
        valid = re.fullmatch("[a-z]{2,20}", answer)
    else:
        values = answer.split()
        valid = (len(values) >= 2 and values[0] == str(len(values) - 1)
                 and all(re.fullmatch(r"-?\d+", s) for s in values[1:]))
    return (prefix, " ".join(answer.split())) if valid else None


def confirm_prompt(source, kind):
    """Re-execute unmodified code and verify the same prefix on *every* case."""
    examples = tests_for(kind)
    prefixes = set()
    correct = 0
    with TemporaryDirectory(dir="/tmp") as temp:
        folder = Path(temp)
        if not build(folder, source)[0]:
            return False
        for stdin, target in examples:
            rc, out = sandbox(folder, ["./main"], stdin)
            parsed = prompt_body(kind, out) if rc == 0 else None
            if not parsed:
                return False
            prefix, body = parsed
            prefixes.add(prefix)
            correct += body == target
    return len(prefixes) == 1 and correct >= len(examples) * 0.4


def peak_size(raw, detail):
    tests = raw.get("tests", [])
    checks = [issue for issue, _ in detail.get("checks", [])]
    regular = list(cases("uniq"))
    peaks = [i for i, (stdin, _) in enumerate(regular) if stdin.startswith("10000\n")]
    return (len(peaks) >= 3 and len(tests) == len(regular) and len(checks) == len(tests_for("uniq"))
            and tests.count("ok") >= 0.8 * len(tests)
            and not set(checks) & {"timeout", "bounds", "crash", "overflow", "return"}
            and all(tests[i] == checks[i] == "ok" for i in peaks))


def suggest(r):
    """Output a rule only. No sample ID, grade reference or feedback is supplied."""
    x, v = r["x"], r["v5"]
    if x["multi"]:
        if x["blocked"] or not x["pass1"] or not x["compiled"]:
            require(sum(v) <= 1, "P1 gate")
            return None
        # Full-size and short P1 records must agree, including the nested data.
        if (not v[3] and x["data"] == x["small"] == [1, 1, 1]
                and r.get("p2") == ["ok"] * 5 and x["parts"].get("2") == "ok"
                and any(p not in x["missing"] for p in ("3", "4"))):
            return "p2_boundary"
        return None
    retry = r["retry"]
    checks = retry.get("results", [])
    if x["commented"] and retry.get("unwrapped") and v[2] and not v[3]:
        return "commented_boundary" if boundary_credit(x["kind"], checks) else None
    if not x["compiled"]:
        return None
    if (not v[1] and v[2] and x["counts"]["format"] and checks
            and checks.count("presentation") >= 0.4 * len(checks)
            and not set(checks) & {"crash", "timeout", "padding", "silent"}):
        return "prompt"
    if x["kind"] == "uniq" and not v[4] and peak_size(x["raw"], r["detail"]):
        return "peak_size"
    # An algorithm may merit partial logic credit despite missing every deadline.
    if (v[4] and len(x["raw"]["tests"]) >= 3 and set(x["raw"]["tests"]) == {"time"}
            and len(checks) >= 2 and set(checks) == {"timeout"}
            and sum(t == "timeout" for t, _ in r["detail"].get("checks", [])) >= 2):
        return "repeat_timeout"
    return None


def choose(first, second, stable):
    if not stable or first["v5"] != second["v5"]:
        return None
    a, b = suggest(first), suggest(second)
    if a != b:
        return None
    if a == "prompt" and not confirm_prompt(first["source"], first["x"]["kind"]):
        return None
    return a


def apply_rule(points, rule):
    result = points.copy()
    if rule == "prompt":
        result[1] = 1
    elif rule in {"p2_boundary", "commented_boundary"}:
        result[3] = 1
    elif rule in {"peak_size", "repeat_timeout"}:
        result[4] = int(rule == "peak_size")
    else:
        require(rule is None, "Unknown rule")
    require(rule is None or abs(sum(points) - sum(result)) == 1, "Expected exactly one point")
    return dict(rubric=dict(zip(DIMS, result)), total_score=sum(result))


def load_evidence(cache, root, samples, baseline):
    rows = {}
    for sample in samples:
        k, inp = sample["sample_id"], sample["input"]
        src = (root / inp["code_file"]).read_text(encoding="utf-8-sig")
        probe = read(cache / "rl/tests" / (k + ".json"))
        detail = read(cache / "refined/probes" / (k + ".json"))
        kind = KINDS[inp["exam_id"]]
        require(probe["kind"] == kind and probe["revision"] == 4
                and detail["key"] == signature(src, kind), "Stale probe")
        rows[k] = dict(x=features(src, probe, None), source=src, detail=detail, retry={},
                       v5=[baseline[k]["rubric"][d] for d in DIMS])
    for k, _, _, _, key in retry_jobs(root, rows):
        r = read(cache / "task13/probes" / (k + ".json"))
        require(r["key"] == key, "Stale retry")
        rows[k]["retry"] = r
    for k, part, _, _, key in function_jobs(root, rows):
        if part == "2":
            r = read(cache / "v10/functions" / (key + ".json"))
            require(r["key"] == key and r["part"] == part, "Stale P2")
            rows[k]["p2"] = r["checks"]
    return rows


def run(root, group, unstable):
    samples = read(root / "task1_grading.json")["samples"]
    limits = {x["name"]: x["range"][1] for x in read(root / "label_space.json")["rubric"]["dimensions"]}
    ids = {s["sample_id"] for s in samples}
    require(len(ids) == len(samples), "Non-unique input IDs")
    paths = [cache / "experiments/task1_v5" / group / "predictions.json" for cache in (GCC11, RUNS)]
    if group == "public":
        paths[0] = STABLE / "task1/predictions.json"
        require(digest(paths[0]) == read(STABLE / "report.json")["task1"]["sha256"], "Stale stable file")
    first, second = [validate(read(path), ids, 1, limits, {}) for path in paths]
    a = load_evidence(GCC11, root, samples, first)
    b = load_evidence(RUNS, root, samples, second)
    rules = {k: choose(a[k], b[k], k not in unstable) for k in first}
    outputs = {k: apply_rule(a[k]["v5"], rule) for k, rule in rules.items()}
    for k, r in a.items():
        if r["x"]["blocked"]:
            require(outputs[k] == first[k] and outputs[k]["total_score"] <= 1, "P1 bypass")
        if rules[k]:
            require(k not in unstable and first[k] == second[k], "Changed an unstable result")
    rows = [dict(sample_id=k, output=out) for k, out in outputs.items()]
    validate(rows, ids, 1, limits, {})
    dest = OUT / ("predictions.json" if root == RELEASE else "sample.json")
    write(dest, rows, prediction=True)
    require(validate(read(dest), ids, 1, limits, {}) == outputs, "Serialization mismatch")
    changed = {k: rule for k, rule in rules.items() if rule}
    info = dict(n=len(rows), v5_sha256=digest(paths[0]), v6_sha256=digest(dest),
                skipped_unstable=len(unstable & ids), changed=len(changed),
                changes=dict(Counter(changed.values())),
                delta=dict(Counter(outputs[k]["total_score"] - first[k]["total_score"] for k in changed)),
                blocked=sum(r["x"]["blocked"] for r in a.values()))
    if root == SAMPLE:
        secondary = {k: apply_rule(b[k]["v5"], rules[k]) for k in second}
        info["gcc15_sensitivity"] = dict(v5=metrics(samples, second), v6=metrics(samples, secondary))
        for version, result in (("v5", first), ("v6", outputs)):
            info[version] = {"all": metrics(samples, result)}
            for kind in ("single_problem", "multi_problem"):
                subset = [s for s in samples if s["input"]["exam_type"] == kind]
                info[version][kind] = metrics(subset, result)
        info["ablation"] = {rule: metrics(samples, {
            k: outputs[k] if rules[k] == rule else first[k] for k in first}) for rule in RULES}
        info["leave_one_out_min_qwk_delta"] = round(min(
            metrics(samples[:i] + samples[i+1:], outputs)["qwk"]
            - metrics(samples[:i] + samples[i+1:], first)["qwk"] for i in range(len(samples))), 4)
    else:
        info["official_score"] = None
    write(OUT / (group + "_changes.json"), changed)
    return info


def main():
    require((RUNS / "evidence_inputs.sha256").read_bytes() == (GCC11 / "evidence_inputs.sha256").read_bytes(),
            "Input mismatches across compilers")
    checks = [read(STABLE / f"gcc{n}_checks.json") for n in [11, 15]]
    require(checks[0].keys() == checks[1].keys(), "Unmatched stability audit")
    unstable = {k for check in checks for k, tests in check.items() if tests != [True, True]}
    report = dict(sample=run(SAMPLE, "sample", set()), public=run(RELEASE, "public", unstable))
    write(OUT / "report.json", report)
    print(report)


if __name__ == "__main__":
    main()
