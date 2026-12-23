"""Isolate invalid output from valid but non-minimal names. Linux/Bubblewrap only."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from random import Random

from src.paths import RUNS, RELEASE
from src.models.joint_llm import KINDS, PRIVATE
from src.grading.refined import write
from src.probes.task1_recheck import grading_inputs
from src.probes.paired_boundary import compile_mode, sandbox, classify
from src.quickcheck import read, require
from src.replay_hybrid import scored_file, SCORED
from src.submission_archive import digest
from src.probes.synthetic_data_generator import NAMES, LOGIC, ALGO

OUT = RUNS/"experiments/hybrid23plus/prefix.json"


def cases():
    rng = Random(42)
    for initial in "bdmx":
        for first in ("b","aaaaa","xyzzzzzz","z"):
            for delta in (-1,0,1):
                name = first + chr(ord(initial)+delta) + rng.choice("abz")
                yield name, initial
                yield name, initial + "zaaabbbzz"
    for a,b in (("a","z"),("z","a"),("a","a"),("z","z")):
        yield a,b


def run_one(job):
    k, src = job
    data = {}
    with TemporaryDirectory(dir="/tmp") as folder:
        root = Path(folder)
        (root/"main.cpp").write_text(src,encoding="utf8")
        for flag in ("-O0","-O2"):
            compile_mode(root, flag)
            counts = Counter()
            for pair in cases():
                rc,out = sandbox(root, ["./main"], " ".join(pair)+"\n")
                counts[classify("name", pair, out) if not rc else "failed"] += 1
                if counts["failed"] > 1:
                    break
            data[flag] = counts
    return k, data


def run():
    require(not PRIVATE and digest(scored_file(2))==SCORED[2][1], "Public Task 2 only")
    def eligible(tags):
        return set(tags)=={LOGIC,ALGO}
    ids = {r["sample_id"] for r in read(scored_file(2))
           if eligible([NAMES.index(s)+1 for s in r["output"]["taxonomy_error"]])}
    jobs = [(k,src) for k,exam,src in grading_inputs(RELEASE) if k in ids and KINDS[exam["exam_id"]]=="name"]
    for r in read(OUT.parent/"gcc11.json"):
        if r["split"]=="synthetic" and r["kind"]=="name" and eligible(r["rule"]):
            k=r["key"]
            jobs.append((k,(RUNS/"v5/synthetic/programs"/(k+".cpp")).read_text(encoding="utf8")))
    with ThreadPoolExecutor(4) as pool:
        stats=dict(pool.map(run_one,jobs))
    require(len(stats)==len(jobs), "Duplicate IDs")
    write(OUT,stats)
    print(len(stats), "programs")


if __name__ == "__main__":
    run()
