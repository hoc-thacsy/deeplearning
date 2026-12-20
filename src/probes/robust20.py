"""Stress tests for the three single-program exercises. Run inside Bubblewrap only."""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from src.experiments.task1_v6 import GCC11
from src.grading.refined import write
from src.models.joint_llm import PRIVATE, KINDS
from src.paths import RELEASE, RUNS, SAMPLE
from src.probes.probe_cpp import sandbox
from src.probes.round17 import encode
from src.probes.task1_v15 import classify
from src.quickcheck import read, require

OUT = RUNS / "experiments/round20"
SEEDS = (201201, 201203)
REPEAT = (271211, 281223)
MODES = ("-O0", "-O2")


def panel(kind, seed):
    rng = Random(seed)
    first = seed in (SEEDS[0], REPEAT[0])
    if kind == "arm":
        # Include long positives with internal zeros, near misses and single digits.
        for n in (
            [2, 4, 6, 8, 8208, 92727, 548834, 24678050, 88593477, 146511208, 534494836]
            if first
            else [1, 3, 5, 7, 9, 407, 93084, 1741725, 4210818, 472335975, 912985153]
        ):
            yield "positive", n
        for n in (
            [8199, 24678051, 88593476, 999999990, 10**9]
            if first
            else [1741724, 146511207, 912985154, 999999999, 10**9 - 10]
        ):
            yield "boundary", n
        for _ in range(6):
            yield "ordinary", rng.randrange(101, 10**9)
    elif kind == "name":
        for head in ("a", "z") if first else ("q", "b"):
            for pivot in ("a", "z", "m") if first else ("b", "y", "n"):
                after = "".join(rng.choices("abz", k=9))
                yield "one", (head, pivot)
                yield "equal", (head + pivot + "a" * 8, pivot + after)
                yield "late", (head + "a" * 7 + pivot + "z", pivot)
                yield "long", (head + after, pivot + after[::-1])
                yield "internal", (head + "zaaa", pivot + after)
    elif kind == "uniq":
        a, b, c, d = rng.sample(range(20, 90), 4)
        lim = 10**9 if first else 10**9 - 1
        for values in (
            [a, b, c, a, b, c, d],
            [b, a, c, d, b, b, c, a],
            [a, b, a, b, a, b],
            [d, d, c, b, b, a, d],
            [b, c, a, d],
        ):
            yield "ordinary", values
        for values in (
            [a],
            [-lim],
            [0, 0, 0],
            [a] * 16,
            [a, b],
            [a, a],
            [0, a, 0, b],
            [-a, b, -a, b],
            [-lim, lim, -lim, 0],
        ):
            yield "boundary", values
        for length in (101, 1001, 10000):
            yield "large", [a, b, c, d] * (length // 4) + [a] * (length % 4)
        yield "large", [a] * 9999 + [d]
        yield "large", rng.sample(range(-20000, 20001), 10000)
    else:
        raise ValueError(kind)


def arm_goal(n):
    digits = str(n)
    return str(sum(int(x) ** len(digits) for x in digits) == n)


def measure(kind, source, opt, seeds=SEEDS):
    with TemporaryDirectory(dir="/tmp") as tmp:
        folder = Path(tmp)
        (folder / "main.cpp").write_text(source, encoding="utf8")
        rc, _ = sandbox(
            folder, ["g++", "-std=c++11", opt, "-w", "-fmax-errors=2", "main.cpp", "-o", "main"], compile=True
        )
        require(rc == 0, "Cannot build previously compiled code")
        tests = []
        for seed in seeds:
            outcomes = {}
            for group, item in panel(kind, seed):
                inp = str(item) + "\n" if kind == "arm" else encode(kind, item)
                rc, text = sandbox(folder, ["./main"], inp)
                if rc in (-9, -24, 124, 137, 152):
                    return []
                if rc:
                    state = "crash"
                elif kind == "arm":
                    state = "ok" if text.strip() == arm_goal(item) else "wrong"
                else:
                    state = classify(kind, item, text)
                outcomes.setdefault(group, []).append(state)
            tests.append(outcomes)
        return tests


def jobs(root):
    for item in read(root / "task1_grading.json")["samples"]:
        k, inp = item["sample_id"], item["input"]
        kind = KINDS[inp["exam_id"]]
        if kind not in ("uniq", "name", "arm"):
            continue
        probes = [read(cc / "rl/tests" / (k + ".json")) for cc in (GCC11, RUNS)]
        if not all(p["compile"] and p["kind"] == kind and "time" not in p["tests"] for p in probes):
            continue
        source = (root / inp["code_file"]).read_text(encoding="utf-8-sig")
        key = sha256(repr(("r20.1", kind, source, MODES, SEEDS)).encode()).hexdigest()
        yield k, key, kind, source


def collect(job, repeat=False):
    _, key, kind, source = job
    seeds = REPEAT if repeat else SEEDS
    if repeat:
        key = sha256((key + repr(seeds)).encode()).hexdigest()
    path = OUT / ("repeat" if repeat else "checks") / (key + ".json")
    if not path.exists():
        write(path, dict(key=key, kind=kind, results=[measure(kind, source, opt, seeds) for opt in MODES]))
    rec = read(path)
    require(rec["key"] == key and rec["kind"] == kind, "Mismatched challenge")
    a, b = rec["results"]
    if a != b or len(a) != len(seeds):
        return []
    for seed, run in zip(seeds, a, strict=True):
        require(
            {g: len(v) for g, v in run.items()} == Counter(g for g, _ in panel(kind, seed)), "Truncated probe"
        )
    return a


if __name__ == "__main__":
    require(not PRIVATE, "Public data only")
    with ThreadPoolExecutor(5) as pool:
        for root in (SAMPLE, RELEASE):
            unique = {j[1]: j for j in jobs(root)}
            print(len(unique), Counter(map(bool, pool.map(collect, unique.values()))), flush=True)
