"""Probe P1 interfaces in bwrap. Alternative calls are diagnostic only."""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from functools import partial
import re

from src.probes.task1_recheck import driver, exercise, jobs
from src.probes.task1_v10 import prefix
from src.quickcheck import require

TYPES = {"tree": r"(?:std::)?vector\s*<\s*General\s*>", "battle": r"Battle\s*\*", "list": r"General\s*\*"}
IGNORED = re.compile(r"""//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'""", re.S)


def nearby(name):
    # One omitted character or two adjacent letters interchanged.
    expected = "prob1"
    return any(name == expected[:i] + expected[i + 1 :] for i in range(len(expected))) or any(
        name == expected[:i] + expected[i : i + 2][::-1] + expected[i + 2 :] for i in range(len(expected) - 1)
    )


def mismatch(kind, source):
    """Prefer abstention for ambiguous definitions, overloads or preprocessor aliases."""
    code = IGNORED.sub(" ", source)
    if re.search(r"#\s*define\s+prob1\b", code):
        return
    args = r"\s*(?:std::)?string\s+\w+\s*"
    if kind != "tree":
        args += r",\s*int\s*&\s*\w+\s*"
    matches = re.findall(r"\b" + TYPES[kind] + r"\s*(\w+)\s*\(" + args + r"\)\s*([;{])", code)
    if matches == [("prob1", ";")] and len(re.findall(r"\bprob1\b", code)) == 1:
        return "declaration", None
    if re.search(r"\bprob1\b", code):
        return
    if len(matches) == 1 and matches[0][1] == "{" and nearby(matches[0][0]):
        return "spelling", matches[0][0]
    if (
        kind == "battle"
        and not matches
        and re.search(
            r"\bvoid\s+readFile\s*\(\s*(?:std::)?string\s+\w+\s*,\s*LinkedList\s*&\s*\w+\s*\)\s*\{", code
        )
    ):
        return "linked_list", None


def caller(kind, source, narrow, *, name):
    start = prefix(source)
    code = driver(kind, source, narrow)
    require(code.startswith(start) and re.fullmatch(r"[A-Za-z_]\w*", name), "Unsafe reader call")
    body = code[len(start) :]
    require(body.count("=prob1(") == 1, "Unexpected examiner harness")
    return start + body.replace("=prob1(", "=" + name + "(")


def check(job):
    key, kind, source, _, _, _ = job
    reason = mismatch(kind, source)
    _, record = exercise(job)
    if any(record["runs"].values()):
        return key, record
    if reason:
        issue, name = reason
        if name:
            _, alt = exercise(job, make_driver=partial(caller, name=name))
            if not all(alt["runs"].values()):
                return key, record
            record["counterfactual"] = dict(Counter(x[1] for v in alt["runs"].values() for x in v.values()))
        record["issue"] = issue
    return key, record


def collect():
    work = list(jobs())
    controls = []
    for key, kind, src, path, group, p2 in work:
        if group == "control":
            controls.append(("typo_" + key, kind, re.sub(r"\bprob1\b", "porb1", src), path, "mutant", p2))
    with ThreadPoolExecutor(max_workers=4) as pool:
        data = dict(pool.map(check, work + controls))
    require(len(data) == len(work) + len(controls) and controls, "Missing control or duplicate key")
    for key, *_ in controls:
        orig = data[key.removeprefix("typo_")]
        states = Counter(x[1] for v in orig["runs"].values() for x in v.values())
        require(
            states and data[key].get("issue") == "spelling" and data[key]["counterfactual"] == states,
            "Failed P1 control",
        )
    return data
