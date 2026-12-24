"""Task 2. Test feasibility separately from optimality. No student code leaves Bubblewrap."""

from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from collections import Counter

from src.experiments.debate24 import outputs
from src.experiments.research24 import ORDER, tags
from src.grading.refined import write
from src.models.joint_llm import PRIVATE, KINDS
from src.paths import RELEASE
from src.probes.behaviour25 import panel, fixtures
from src.probes.holdout25 import challenge
from src.probes.loop24 import test
from src.probes.synthetic_data_generator import LOGIC, ALGO
from src.probes.task1_recheck import grading_inputs
from src.quickcheck import require
from src.experiments.jury25 import CACHE


def classify(text, tokens):
    """Exhaust all feasible output words, not just the optimum."""
    a, b = text.split()
    possible = {a[:i] + b[:j] for i in range(1, len(a) + 1) for j in range(1, len(b) + 1)}
    if len(tokens) != 1 or tokens[0] not in possible:
        return "invalid"
    return "optimal" if tokens[0] == min(possible) else "nonminimal"


def inspect(job):
    key, kind, src = job
    base = [(x, y) for x, y, *_ in panel("name")]
    cases = base + challenge()
    first = test(src, "-O0", cases)
    report = dict(source=sha256(src.encode()).hexdigest(), kind=kind, stable=False)
    if first and first == test(src, "-O2", cases):
        groups = [classify(x, v) for (x, _), v in zip(cases, first, strict=True)]
        report.update(
            stable=True, initial=Counter(groups[: len(base)]), extra=Counter(groups[len(base) :])
        )
    return key, report


def valid(row):
    if not row or not row["stable"]:
        return False
    for group, expected in (("initial", 150), ("extra", 386)):
        freq = row[group]
        if (
            sum(freq.values()) != expected
            or set(freq) - {"optimal", "nonminimal"}
            or freq.get("nonminimal", 0) < 3
        ):
            return False
    return True


def run():
    require(not PRIVATE, "Public development only")
    old = outputs(ORDER)
    jobs = [
        (k, "public", s)
        for k, e, s in grading_inputs(RELEASE)
        if KINDS[e["exam_id"]] == "name" and tags(old[k]) == {LOGIC, ALGO}
    ]
    require(len(jobs) == 12, "Check public reference")
    jobs.extend((k, label, s) for k, _, kind, s, label in fixtures() if kind == "name")
    with ThreadPoolExecutor(5) as workers:
        records = dict(workers.map(inspect, jobs))
    controls = Counter((r["kind"], valid(r)) for r in records.values() if r["kind"] != "public")
    require(
        controls == {(k, k == "algorithm"): 3 for k in ("correct", "algorithm", "io", "edge")},
        "Failed controls",
    )
    write(CACHE / "prefix.json", records)
    print(controls, Counter(valid(r) for r in records.values() if r["kind"] == "public"))


if __name__ == "__main__":
    run()
