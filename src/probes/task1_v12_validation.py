"""Validation cases with different distributions from the paired diagnostic inputs."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from random import Random
from string import ascii_lowercase
from tempfile import TemporaryDirectory

from src.grading.refined import write
from src.models.joint_llm import PRIVATE
from src.paths import SAMPLE, RELEASE
from src.probes.probe_cpp import sandbox
from src.probes.task1_v12 import OUT, SEEDS, cases, classify, collect, jobs
from src.quickcheck import read, require


def pattern(kind, runs):
    a, b = runs
    if len(a) != 64 or a != b or a[:32] != a[32:]:
        return None
    groups = a[:32:8]
    if any(a[j] != groups[j//8] for j in range(32)):
        return None
    if kind == "name":
        if groups == ["ok", "ok", "extended", "ok"]:
            return "tie"
        if groups == ["ok", "ok", "ok", "filtered"]:
            return "after_cut"
        if groups == ["concatenated"] * 4:
            return "join_all"
    if kind == "uniq" and groups in (["extra_last"]*4, ["no_first"]*4):
        return groups[0]
    return None


def holdout(kind):
    rng = Random(92463)
    prior = {s for seed in SEEDS for s, _ in cases(kind, seed)}
    for i in range(40):
        if kind == "name":
            a = "".join(rng.choices(ascii_lowercase, k=i % 10 + 1))
            b = "".join(rng.choices(ascii_lowercase, k=rng.randint(1, 10)))
            stdin = a + " " + b + "\n"
            expected = min(a[:j]+b[:k] for j in range(1,len(a)+1) for k in range(1,len(b)+1))
        elif kind == "uniq":
            n = [1, 2, 10, 23, 97, 128, 155, 256, 500, 999][i % 10]
            vals = rng.sample(range(-10**9,10**9+1),rng.randint(1,n))
            nums = vals + rng.choices(vals, k=n-len(vals))
            rng.shuffle(nums)
            stdin = str(n)+"\n"+" ".join(map(str, nums))+"\n"
            expected = list(dict.fromkeys(nums))
        else:
            raise ValueError(kind)
        require(stdin not in prior, "Repeated case")
        prior.add(stdin)
        yield stdin, expected


def examine(kind, src, mode):
    with TemporaryDirectory(dir="/tmp") as temp:
        folder = Path(temp)
        (folder / "main.cpp").write_text(src, encoding="utf-8")
        rc, _ = sandbox(folder, ["g++", "-std=c++11", mode, "-w", "-fmax-errors=3",
                                 "main.cpp", "-o", "main"], compile=True)
        require(rc == 0, "Compilation failure on previously tested program")
        results = []
        for inp, target in holdout(kind):
            rc, raw = sandbox(folder, ["./main"], inp)
            results.append("failed" if rc else classify(kind, inp, target, raw))
        return results


def validate_cases(job):
    _, key, kind, src = job
    path = OUT / "validation" / (key + ".json")
    if not path.exists():
        values = [examine(kind, src, mode) for mode in ("-O0", "-O2")]
        write(path, dict(key=key, kind=kind, results=values))
    rec = read(path)
    require(rec["key"] == key and rec["kind"] == kind, "Wrong validation")
    return rec["results"]


if __name__ == "__main__":
    require(not PRIVATE, "Public only")
    with ThreadPoolExecutor(max_workers=3) as pool:
        for root in (SAMPLE, RELEASE):
            candidates = [job for job in jobs(root) if pattern(job[2], collect(job))]
            results = list(pool.map(validate_cases, candidates))
            print(root.name, len(candidates), sum(a == b for a, b in results))
