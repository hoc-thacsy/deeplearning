"""Use independent inputs and GCC's undefined-behavior checks on suspect programs."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from src.paths import RUNS
from src.probes.detail_probes import build_checked, symptom
from src.probes.probe_cpp import build, sandbox
from src.probes.task1_limits import arm_goal, jobs
from src.quickcheck import read, require


def exercise(job):
    key, kind, source, group, _ = job
    inputs = ("jaya vi", "q q", "bam ar", "mira ro", "xzaou zz", "abz a") if kind == "name" else (
        "2", "11", "371", "407", "9474", "9476", "93084", "999999999"
    )
    result = dict(group=group)
    with TemporaryDirectory(dir="/tmp") as tmp:
        folder = Path(tmp)
        for mode in ("plain", "ubsan"):
            ok = build_checked(folder, source) if mode == "ubsan" else build(folder, source)[0]
            require(ok, "Repeat compile failed")
            out = result[mode] = Counter()
            for case in inputs:
                rc, raw = sandbox(folder, ["./main"], case + "\n")
                if rc:
                    out[symptom(rc, raw, len(source.splitlines()))[0] or "crash"] += 1
                else:
                    if kind == "name":
                        a, b = case.split()
                        goal = min(a[:i]+b[:j] for i in range(1, len(a)+1) for j in range(1, len(b)+1))
                    else:
                        goal = arm_goal(int(case))
                    out["ok" if raw.strip() == goal else "wrong"] += 1
    return key, result


if __name__ == "__main__":
    limits = read(RUNS / "task1_limits.json")
    work = []
    for job in jobs():
        key, kind, _, group, slow = job
        if kind in ("arm", "name"):
            runs = limits[key]["runs"]
            if group == "control" or slow or all(
                state in ("timeout", "crash") for run in runs.values() for panel in run.values() for state in panel
            ):
                work.append(job)
    with ThreadPoolExecutor(max_workers=4) as pool:
        result = dict(pool.map(exercise, work))
    print(json.dumps(result, sort_keys=True))
