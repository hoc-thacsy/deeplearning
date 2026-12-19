"""Independent tests of login construction and first-occurrence deduplication."""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from random import Random
import re
from tempfile import TemporaryDirectory

from src.experiments.task1_v6 import GCC11
from src.grading.evidence import features
from src.grading.refined import write
from src.models.joint_llm import KINDS, PRIVATE
from src.paths import RUNS, RELEASE, SAMPLE
from src.probes.probe_cpp import sandbox
from src.probes.round17 import encode
from src.quickcheck import read, require

OUT = RUNS / "experiments/task1_v15"
SEEDS = (191234, 201234)
HOLDOUT = (231291, 241291)
FLAGS = ("-O0", "-O2")


def panel(kind, seed):
    rng = Random(seed)
    if kind == "name":
        # Test both ends of the alphabet. Swap the order of the first characters
        # independently of the optimal stopping position.
        for i in range(4):
            pivot = chr(rng.randrange(101, 119))
            lo, hi = chr(ord(pivot) - 2), chr(ord(pivot) + 2)
            head = "az"[i % 2]
            tail = "".join(rng.choices("abcdefghijklmnopqrstuvwxyz", k=1 + i))
            last = pivot + tail
            for label, a, b in [
                ("cut", head + hi + lo + tail, last),
                ("take", head + lo + lo + tail, last),
                ("tie", head + lo + pivot + hi, last),
                ("left_one", head, last),
                ("right_one", head + lo + hi, pivot),
                ("max", head + lo * 8 + hi, pivot + tail.ljust(9, "q")),
                ("all", head + lo * 9, pivot + "t" * 9),
                ("same", pivot * 3, pivot * 2),
            ]:
                yield label, (a, b)
    elif kind == "uniq":
        for i in range(4):
            a, b, c, d, e = rng.sample(range(1, 10), 5)
            for label, arr in [
                ("distinct", [c, b, d, a, e]),
                ("repeat", [c, b, d, c, a, c, b, e]),
                ("adjacent", [a, a, b, b, c, c, c, d]),
                ("tails", [b, c, a, c, b, d, d, d]),
                ("zero", [0, c, a, 0, c]),
                ("negative", [-b, c, -a, -b, c]),
                ("limit", [10**9, c, -(10**9), a, 10**9, -(10**9)]),
                ("equal", [b] * (5 + i)),
                ("one", [(-1) ** i * a]),
            ]:
                yield label, arr
        for label, arr in [
            ("max_unique", rng.sample(range(1, 20001), 10000)),
            ("max_equal", [3] * 10000),
            ("max_repeat", [rng.randrange(1, 10) for _ in range(10000)]),
        ]:
            yield label, arr
    else:
        raise ValueError(kind)


def classify(kind, item, text):
    text = text.strip()
    if not text:
        return "empty"
    if kind == "name":
        a, b = item
        valid = {a[:i] + b[:j] for i in range(1, len(a) + 1) for j in range(1, len(b) + 1)}
        best = min(valid)
        if text == best:
            return "ok"
        if text in valid:
            return "prefix"
        if text.replace("\x00", "") == best:
            return "nul"
        if re.fullmatch(r"[^\n:]{2,60}:\s*" + best, text):
            return "prompt"
        if text == best[:-1]:
            return "left"
        if text == best[1:]:
            return "right"
        return "wrong"
    reference = list(dict.fromkeys(map(str, item)))
    target = [str(len(reference)), *reference]
    tokens = text.split()
    if tokens == target:
        return "ok"
    if tokens == reference:
        return "missing_count"
    if tokens[1:] == reference:
        return "bad_count"
    if len(reference) >= 3 and tokens[:-1] == target:
        return "extra"
    if len(reference) >= 3 and tokens == [target[0], *reference[1:]]:
        return "drop_first"
    if len(reference) >= 3 and tokens[:1] == target[:1] and sorted(tokens[1:]) == sorted(reference):
        return "order"
    if len(reference) >= 3 and sorted(tokens) == sorted(reference):
        return "set_only"
    if re.findall(r"-?\d+", text) == target:
        return "prompt"
    if len(reference) >= 3 and "".join(tokens) == "".join(target):
        return "compact"
    if len(reference) >= 3 and tokens == target[:1]:
        return "count_only"
    return "wrong"


def measure(kind, src, mode, seeds):
    with TemporaryDirectory(dir="/tmp") as tmp:
        folder = Path(tmp)
        (folder / "main.cpp").write_text(src, encoding="utf8")
        rc, _ = sandbox(
            folder,
            ["g++", "-std=c++11", mode, "-w", "-fmax-errors=3", "main.cpp", "-o", "main"],
            compile=True,
        )
        require(not rc, "Build failed in V15 probe")
        results = {}
        for seed in seeds:
            for label, item in panel(kind, seed):
                rc, raw = sandbox(folder, ["./main"], encode(kind, item))
                if rc in (-9, -24, 124, 137, 152):
                    return {"timeout": ["timeout"]}
                value = "crash" if rc else classify(kind, item, raw)
                results.setdefault(label, []).append(value)
        return results


def jobs(root):
    for r in read(root / "task1_grading.json")["samples"]:
        k, inp = r["sample_id"], r["input"]
        kind = KINDS[inp["exam_id"]]
        if kind not in ("name", "uniq"):
            continue
        src = (root / inp["code_file"]).read_text(encoding="utf-8-sig")
        both = [features(src, read(cc / "rl/tests" / (k + ".json")), None) for cc in (GCC11, RUNS)]
        if not all(x["compiled"] and not x["hard"] and not x["counts"]["time"] for x in both):
            continue
        if all(x["f"] == 1 for x in both):
            continue
        key = sha256(("15a" + kind + src + repr(SEEDS)).encode()).hexdigest()
        yield k, key, kind, src


def collect(job, holdout=False):
    _, key, kind, src = job
    seeds = HOLDOUT if holdout else SEEDS
    if holdout:
        key = sha256((key + repr(seeds)).encode()).hexdigest()
    dest = OUT / ("holdout" if holdout else "checks") / (key + ".json")
    if not dest.exists():
        write(dest, dict(key=key, kind=kind, results=[measure(kind, src, m, seeds) for m in FLAGS]))
    rec = read(dest)
    require(rec["key"] == key and rec["kind"] == kind, "Probe mismatch")
    a, b = rec["results"]
    sizes = Counter(g for seed in seeds for g, _ in panel(kind, seed))
    if a != b or {g: len(v) for g, v in a.items()} != sizes:
        return {}
    return a


if __name__ == "__main__":
    require(not PRIVATE, "Public only")
    with ThreadPoolExecutor(5) as pool:
        for root in (SAMPLE, RELEASE):
            unique = {j[1]: j for j in jobs(root)}
            print(root.name, len(unique), flush=True)
            print(Counter(map(bool, pool.map(collect, unique.values()))), flush=True)
