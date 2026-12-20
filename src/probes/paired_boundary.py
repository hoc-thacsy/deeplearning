"""Independent boundary checks on high-scoring single-problem programs (C++11, bwrap)."""

from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from itertools import combinations_with_replacement
from pathlib import Path
from tempfile import TemporaryDirectory
from random import Random

from src.models.joint_llm import KINDS
from src.paths import SAMPLE, RELEASE, RUNS
from src.probes.probe_cpp import sandbox
from src.probes.round17 import encode
from src.probes.task1_v15 import classify
from src.probes.task1_recheck import grading_inputs
from src.quickcheck import read, require
from src.submission_archive import digest
from src.verify_submissions import CURRENT, current_files


def armstrong():
    # A sum of powers is invariant to permutation. Above nine digits the
    # domain contains only 10**9, whose power sum is one.
    for n in range(1, 10):
        for digits in combinations_with_replacement(range(10), n):
            x = sum(d**n for d in digits)
            if x > 0 and sorted(map(int, str(x))) == list(digits):
                yield x


@lru_cache(maxsize=1)
def all_positive():
    return frozenset(armstrong())


def panel(kind):
    if kind == "arm":
        positives = all_positive()
        neighbors = {x + delta for x in positives for delta in (1, -1) if x + delta > 0}
        for x in sorted(positives | neighbors | {10**9, 999999999, 999999998}):
            yield ("positive" if x in positives else "negative"), x
    elif kind == "name":
        # Changing the last name after its initial cannot change the optimum.
        for first in (
            "a",
            "z",
            "az",
            "azaaaaaaaz",
            "zazaaaaaaa",
            "babaz",
            "zaaaaaaaaa",
            "zzzzzzzzzz",
            "baabbbbbbb",
            "aaazzzzaaa",
        ):
            for initial in "abz":
                yield "short", (first, initial)
                yield "long", (first, initial + "a" * 9)
    elif kind == "uniq":
        rng = Random(20122026)
        for n in (1, 2, 50, 51, 100, 101, 1000, 1001, 9999, 10000):
            m = min(n, 37)
            keys = list(range(m))
            rng.shuffle(keys)
            a = keys + rng.choices(keys, k=n - m)
            # A bijection of values must preserve first-occurrence positions.
            yield "small", a
            yield "signed", [(10**9 - x // 2) * (-1 if x % 2 else 1) for x in a]
    else:
        raise ValueError(kind)


def compile_mode(folder, mode):
    rc, _ = sandbox(folder, ["g++", "-std=c++11", mode, "-w", "main.cpp", "-o", "main"], compile=True)
    require(rc == 0, "Unexpected compile failure")


def measure(job):
    key, kind, src = job
    results = {}
    with TemporaryDirectory(dir="/tmp") as temp:
        folder = Path(temp)
        (folder / "main.cpp").write_text(src, encoding="utf8")
        for mode in ("-O0", "-O2"):
            compile_mode(folder, mode)
            run = results[mode] = {}
            for label, item in panel(kind):
                data = str(item) + "\n" if kind == "arm" else encode(kind, item)
                rc, out = sandbox(folder, ["./main"], data)
                if rc:
                    value = "timeout" if rc in (-9, -24, 124, 137, 152) else "runtime"
                elif kind == "arm":
                    value = "ok" if out.strip() == str(label == "positive") else "wrong"
                else:
                    value = classify(kind, item, out)
                run.setdefault(label, []).append(value)
                if value == "timeout":
                    break
    return key, dict(kind=kind, runs=results)


def jobs():
    file = current_files()[0]
    require(digest(file) == CURRENT[0][-1], "Wrong Task 1 baseline")
    for root, base in [(SAMPLE, RUNS / "experiments/task1_v15/sample.json"), (RELEASE, file)]:
        scores = {r["sample_id"]: r["output"] for r in read(base)}
        for k, exam, source in grading_inputs(root):
            kind = KINDS[exam["exam_id"]]
            if kind not in ("arm", "name", "uniq") or scores[k]["total_score"] < 9:
                continue
            probe = read(RUNS / "rl/tests" / (k + ".json"))
            if probe["compile"] and probe["kind"] == kind:
                yield k, kind, source


def collect():
    with ThreadPoolExecutor(max_workers=4) as pool:
        return dict(pool.map(measure, jobs()))


def zero_pairs():
    # Matching equality patterns, with zero as the maximum in exactly one arm.
    for size in (1, 2, 3, 5, 20, 37):
        for repeated in (False, True):
            pattern = [0] * size if repeated else [-(i % 5) for i in range(size)]
            if not repeated and size == 1:
                continue
            yield pattern, [x - 1 for x in pattern]


def probe_zero(job):
    key, kind, src = job
    require(kind == "uniq", "Wrong assignment")
    with TemporaryDirectory(dir="/tmp") as temp:
        folder = Path(temp)
        (folder / "main.cpp").write_text(src, encoding="utf8")
        states = {}
        for mode in ("-O0", "-O2"):
            compile_mode(folder, mode)
            state = states[mode] = []
            for pair in zero_pairs():
                verdicts = []
                for values in pair:
                    rc, raw = sandbox(folder, ["./main"], encode(kind, values))
                    if rc:
                        return key, "unstable"
                    tokens = raw.split()
                    distinct = list(dict.fromkeys(map(str, values)))
                    if tokens == [str(len(distinct)), *distinct]:
                        verdicts.append("correct")
                    elif "0" in distinct and tokens == [
                        str(len(distinct) - 1),
                        *[x for x in distinct if x != "0"],
                    ]:
                        verdicts.append("omits_zero")
                    else:
                        verdicts.append("wrong")
                state.append(tuple(verdicts))
    if states["-O0"] != states["-O2"]:
        return key, "unstable"
    pairs = set(states["-O0"])
    if pairs == {("omits_zero", "correct")}:
        return key, "zero_only"
    if pairs == {("correct", "correct")}:
        return key, "pass"
    return key, "other"


def confirm_zero():
    with ThreadPoolExecutor(max_workers=4) as pool:
        return dict(pool.map(probe_zero, [job for job in jobs() if job[1] == "uniq"]))
