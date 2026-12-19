"""Paired functional tests for partial algorithms. Batch 0 determines eligibility."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from random import Random
import re
from tempfile import TemporaryDirectory

from src.experiments.task1_v6 import GCC11, STABLE
from src.grading.evidence import features
from src.grading.refined import write
from src.models.joint_llm import PRIVATE
from src.paths import RELEASE, RUNS, SAMPLE
from src.probes.probe_cpp import sandbox
from src.quickcheck import read, require

OUT = RUNS / "experiments/task1_v12"
SEEDS = (1501, 2763)


def cases(kind, seed):
    """Four groups, each of eight inputs. Each group isolates one change."""
    rng = Random(seed)
    if kind == "name":
        groups = [[], [], [], []]
        for i in range(8):
            pivot = rng.choice("hklmpst")
            below = "".join(rng.choices("abcdef", k=1+i%3))
            above = "".join(rng.choices("uvwxyz", k=2+i%2))
            low = "".join(rng.choices("abcdef", k=1+i%2))
            first = rng.choice("abcdfgxz")
            second = pivot + "".join(rng.choices("abcghijkxtzy", k=i+1))
            words = [first+below, first+below+above, first+below+pivot+above, first+above+low]
            for group, a in zip(groups, words):
                group.append((a, second))
        for group in groups:
            for a, b in group:
                target = min(a[:i]+b[:j] for i in range(1,len(a)+1) for j in range(1,len(b)+1))
                yield a+" "+b+"\n", target
    elif kind == "uniq":
        groups = [[], [], [], []]
        for i in range(8):
            keys = rng.sample(range(1, 100), 3+i)
            signed = [v * (-1 if j%2 else 1) for j, v in enumerate(keys)]
            signed[i % len(keys)] = 0
            data = [keys, [v for v in keys for _ in range(2 + i%2)],
                    keys + keys[:2] + keys, signed + signed[::-1] + signed[:2]]
            for group, arr in zip(groups, data):
                group.append((str(len(arr))+"\n"+" ".join(map(str,arr))+"\n", list(dict.fromkeys(arr))))
        for group in groups:
            yield from group
    elif kind == "arm":
        # There are only four three-digit positives. Include fresh negatives.
        positives = [153, 370, 371, 407, 1634, 8208, 9474, 54748,
                     92727, 93084, 548834, 1741725, 24678050, 146511208, 472335975, 912985153]
        rng.shuffle(positives)
        negatives = []
        for n in positives:
            q = n + rng.randint(1, 99)
            while q in positives:
                q += 1
            negatives.append(q)
        for n in positives + negatives:
            digits = str(n)
            yield digits+"\n", str(sum(int(v)**len(digits) for v in digits) == n)
    else:
        raise ValueError(kind)


def classify(kind, stdin, target, out):
    tokens = out.split()
    if not tokens:
        return "empty"
    if kind == "arm":
        return "ok" if tokens == [target] else "wrong"
    if kind == "name":
        a, b = stdin.split()
        if tokens == [target]:
            return "ok"
        if len(tokens) != 1:
            return "invalid"
        token = tokens[0]
        if "\0" in token and token.replace("\0", "") == target:
            return "nul"
        if token == target[1:]:
            return "no_initial"
        if token == a+b:
            return "concatenated"
        if token == a[0]+b[0]:
            return "initials"
        if token == a[0] + "".join(c for c in a[1:] if c < b[0]) + b[0]:
            return "filtered"
        if token.startswith(target):
            return "extended"
        return "invalid"
    if not all(re.fullmatch(r"-?\d{1,12}", t) for t in tokens):
        return "invalid"
    vals = list(map(int, tokens))
    items = list(map(int, stdin.split()[1:]))
    run = [x for i, x in enumerate(items) if i == 0 or items[i-1] != x]
    ref = [len(target), *target]
    if vals == ref:
        return "ok"
    if vals == [len(run), *run]:
        return "adjacent"
    if vals == target:
        return "no_count"
    if vals == [len(target), *target[1:]]:
        return "no_first"
    if vals[:-1] == ref:
        return "extra_last"
    if vals[1:] == sorted(target):
        return "sorted"
    return "wrong"


def jobs(root):
    ref = OUT.parent / "task1_v11" / ("sample.json" if root == SAMPLE else "predictions.json")
    scores = {r["sample_id"]:r["output"]["rubric"] for r in read(ref)}
    unstable = {k for v in ("gcc11", "gcc15")
                for k, flags in read(STABLE / (v+"_checks.json")).items() if not all(flags)}
    for row in read(root/"task1_grading.json")["samples"]:
        k, inp = row["sample_id"], row["input"]
        if k in unstable or inp["exam_type"] != "single_problem" or scores[k]["logic"] == 4:
            continue
        src = (root / inp["code_file"]).read_text(encoding="utf-8-sig")
        both = [features(src,read(path/"rl/tests"/(k+".json")),None) for path in (GCC11,RUNS)]
        if not all(x["compiled"] and not x["counts"]["time"] and not x["hard"] and not x["pow"]
                   and x["counts"]["wrong"] + x["counts"]["ok"] > 0 for x in both):
            continue
        kind = both[0]["kind"]
        key = sha256(("paired_v1"+kind+src).encode()).hexdigest()
        yield k, key, kind, src


def check(kind, src, mode):
    with TemporaryDirectory(dir="/tmp") as temp:
        folder = Path(temp)
        (folder / "main.cpp").write_text(src, encoding="utf-8")
        rc, _ = sandbox(folder, ["g++", "-std=c++11", mode, "-w", "-fmax-errors=3",
                                 "main.cpp", "-o", "main"], compile=True)
        require(rc in (0,1), "Compiler not available")
        if rc:
            return []
        checks = []
        for seed in SEEDS:
            for inp, target in cases(kind, seed):
                rc, raw = sandbox(folder, ["./main"], inp)
                result = "failed" if rc else classify(kind, inp, target, raw)
                checks.append(result)
                if checks.count("failed") >= 3:
                    return checks
        return checks


def collect(job):
    _, key, kind, src = job
    path = OUT / "probes" / (key + ".json")
    if not path.exists():
        values = [check(kind, src, mode) for mode in ("-O0", "-O2")]
        write(path, dict(key=key, kind=kind, results=values))
    rec = read(path)
    require(rec["key"] == key and rec["kind"] == kind, "Invalid probe")
    return rec["results"]


if __name__ == "__main__":
    require(not PRIVATE, "Public only")
    with ThreadPoolExecutor(max_workers=3) as pool:
        for root in (SAMPLE, RELEASE):
            items = {job[1]:job for job in jobs(root)}
            results = list(pool.map(collect, items.values()))
            print(root.name,len(items),sum(a == b and len(a) == 64 for a,b in results),flush=True)
