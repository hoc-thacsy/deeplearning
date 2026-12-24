"""Check a specific prefix comparison against an exhaustive oracle and long inputs."""

from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import re

from src.experiments.review24 import exhaustive
from src.experiments.task2_v17 import masked
from src.grading.refined import write
from src.models.joint_llm import PRIVATE
from src.paths import RUNS
from src.probes.loop24 import test
from src.probes.order24 import challenge
from src.probes.paired24 import jobs, oracle
from src.probes.strategy24 import OUT as STRATEGY
from src.quickcheck import read, require

OUT = RUNS / "experiments/research24/ties.json"


def tie_prediction(a, b):
    end = next((i for i in range(1, len(a)) if a[i] > b[0]), len(a))
    return a[:end] + b[0]


def panel():
    rows = list(exhaustive())
    seen = {x for x, _ in rows}
    for a, b in challenge("name"):
        raw = f"{a} {b}\n"
        if raw not in seen:
            seen.add(raw)
            rows.append((raw, oracle("name", (a, b))))
    return rows


def check(job):
    k, kind, src, _, _, split = job
    rows = panel()
    gold = [y for _, y in rows]
    alt = [[tie_prediction(*x.split())] for x, _ in rows]
    discrepant = [i for i in range(len(gold)) if alt[i] != gold[i]]
    require(
        all(a[1:].find(b[0]) >= 0 for i in discrepant for a, b in [rows[i][0].split()]), "Non-tie case"
    )
    report = dict(
        source=sha256(src.encode()).hexdigest(),
        split=split,
        n=len(rows),
        wrong=len(discrepant),
        wrong_short=sum(i < 468 for i in discrepant),
    )
    report["verified"] = all(test(src, flag, rows) == alt for flag in ("-O0", "-O2"))
    report["edits"] = 0
    if report["verified"]:
        for op in re.finditer(r"\]\s*(>|<=)\s*\w+\s*\[\s*0\s*\]", masked(src)):
            replacement = {">": ">=", "<=": "<"}[op[1]]
            edited = src[: op.start(1)] + replacement + src[op.end(1) :]
            if all(test(edited, flag, rows, True) == gold for flag in ("-O0", "-O2")):
                report["edits"] += 1
    return k, report


def run():
    require(not PRIVATE, "Development only")
    previous = read(STRATEGY / "traces.json")
    pool = []
    for job in jobs():
        key, kind, src, _, label, split = job
        if kind != "name":
            continue
        if split == "control":
            if label == "algorithm" and key.endswith("_0"):
                pool.append(job)
            continue
        trace = previous.get(key, {})
        r = trace.get("result") or {}
        if trace.get("stable") and all(
            t.get("n") and t["hits"].get("take_equal") == t["n"] for t in (r, r.get("extra") or {})
        ):
            require(trace["source"] == sha256(src.encode()).hexdigest(), "Changed program")
            pool.append(job)
    with ThreadPoolExecutor(5) as workers:
        rows = dict(workers.map(check, pool))
    require(
        sum(r["split"] == "control" and r["verified"] for r in rows.values()) == 3, "Lost tie controls"
    )
    write(OUT, rows)
    print("Checked", len(rows), "including controls")


if __name__ == "__main__":
    run()
