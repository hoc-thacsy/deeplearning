"""Paired small arrays: a fresh zero versus a fresh nonzero value."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from src.probes.probe_cpp import sandbox
from src.probes.task1_limits import MODES, classify, encode, jobs
from src.quickcheck import require


def pairs():
    for lead in ([-8, -2], [-5, -5], [7, 7], [8, 7, 8, 7], [-9, -9, -9, -1]):
        yield lead + [1], lead + [0]


def exercise(job):
    key, _, source, group, _ = job
    record = dict(group=group, runs={})
    with TemporaryDirectory(dir="/tmp") as tmp:
        folder = Path(tmp)
        (folder / "main.cpp").write_text(source, encoding="utf8")
        for mode in MODES:
            rc, _ = sandbox(folder, ["g++", "-std=c++11", mode, "-w", "-fmax-errors=2",
                                     "main.cpp", "-o", "main"], compile=True)
            require(rc == 0, "Compilation failed")
            run = record["runs"][mode] = []
            for pair in pairs():
                results = []
                for arr in pair:
                    rc, text = sandbox(folder, ["./main"], encode("uniq", arr))
                    results.append("runtime" if rc else classify("uniq", arr, text))
                run.append(results)
    return key, record


if __name__ == "__main__":
    work = [job for job in jobs() if job[1] == "uniq"]
    with ThreadPoolExecutor(max_workers=4) as pool:
        result = dict(pool.map(exercise, work))
    print(json.dumps(result, sort_keys=True))
