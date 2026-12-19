"""New, disjoint C++11 checks for Task 1. Write only categories, never program output."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

from src.experiments.task1_v6 import GCC11, STABLE, tests_for
from src.experiments.task1_v8 import supplement, consistent
from src.grading.evidence import features
from src.grading.refined import write
from src.models.joint_llm import PRIVATE
from src.paths import RELEASE, RUNS, SAMPLE
from src.probes.probe_cpp import sandbox
from src.probes.probe_task1_v4 import driver
from src.probes.round13 import panel, classify
from src.probes.round13_holdout import disjoint
from src.quickcheck import read, require

OUT = RUNS / "experiments/task1_v9"
MULTI = {"list", "tree", "battle"}


@lru_cache(maxsize=None)
def fresh(kind):
    """Split balanced typical examples from endpoints. Reject overlap with earlier inputs."""
    rng = Random(709)
    rows = []
    if kind == "name":
        # Equal characters at the cut, and both possible directions of comparison.
        for n in (4, 6, 8, 9, 1, 10):
            for first, second in (("a", "m"), ("m", "m"), ("z", "m"), ("q", "r")):
                a = (rng.choice("dbfgtz") + first + "".join(rng.choices("abcdfgtz", k=n)))[:n]
                b = second + "".join(rng.choices("gykil", k=3 if n < 10 else 9))
                target = min(a[:i]+b[:j] for i in range(1, n+1) for j in range(1, len(b)+1))
                rows.append((a+" "+b+"\n", target))
    elif kind == "uniq":
        for n in (8, 15, 37, 64):
            for m in (2, 3, n//2, n-1):
                keys = rng.sample(range(1, 92), m)
                a = keys + rng.choices(keys, k=n-m)
                rng.shuffle(a)
                rows.append(array_case(a))
        for a in ([17], [-10**9], [17]*11, [0, 3, 0, -5, 3, 9], [-2, 4, 4, -1, -2],
                  [10**9, 1, 10**9, -10**9], list(range(1, 10001)), [j%59+1 for j in range(10000)]):
            rows.append(array_case(a))
    else:
        raise ValueError(kind)
    previous = ({s for s, _ in tests_for(kind)} | {s for s, _ in disjoint(kind)}
                | {s for _, s, _ in panel(kind)})
    inputs = {s for s, _ in rows}
    require(len(inputs) == len(rows) == 24 and not inputs & previous, "Repeated validation cases")
    return tuple(rows)


def array_case(a):
    ref = list(dict.fromkeys(a))
    return str(len(a))+"\n"+" ".join(map(str, a))+"\n", " ".join(map(str, [len(ref), *ref]))


def status(kind, stdin, target, rc, raw):
    if not rc and kind == "name" and "\0" in raw and raw.replace("\0", "").strip() == target:
        return "nul"
    return classify(kind, stdin, target, rc, raw)


def key(kind, code):
    return sha256(("v9a"+kind+code).encode()).hexdigest()


def test_source(kind, src, mode):
    multi = kind in MULTI
    if multi:
        src, expected = driver(src, kind, "2")
    with TemporaryDirectory(dir="/tmp") as temp:
        folder = Path(temp)
        (folder / "main.cpp").write_text(src, encoding="utf-8")
        rc, _ = sandbox(folder, ["g++", "-std=c++11", "-w", mode, "-fmax-errors=2",
                                "main.cpp", "-o", "main"], compile=True)
        require(rc in (0, 1), "Compiler resource limit")
        if rc:
            return []
        results = []
        if multi:
            for i, target in enumerate(expected):
                rc, out = sandbox(folder, ["./main", str(i)])
                marks = [s for s in out.splitlines() if s.startswith("@V4[")]
                reverse = "@V4[" + target[4:-1][::-1] + "]"
                results.append("failed" if rc else "ok" if marks == [target]
                               else "reverse" if marks == [reverse] else "wrong")
        else:
            for stdin, target in fresh(kind):
                rc, out = sandbox(folder, ["./main"], stdin)
                results.append(status(kind, stdin, target, rc, out))
                if results.count("time") >= 2:
                    break
        return results


def collect(item):
    kind, src = item
    name = key(kind, src)
    dest = OUT / "probes" / (name + ".json")
    if not dest.exists():
        modes = {m: test_source(kind, src, m) for m in ("-O0", "-O2")}
        write(dest, dict(key=name, kind=kind, modes=modes))
    rec = read(dest)
    require(rec["key"] == name and rec["kind"] == kind, "Wrong evidence")
    return rec["modes"]["-O0"] == rec["modes"]["-O2"]


def jobs():
    chosen = {}
    unstable = {k for v in ("gcc11", "gcc15")
                for k, flags in read(STABLE / (v + "_checks.json")).items() if not all(flags)}
    for root, filename in ((SAMPLE, "sample.json"), (RELEASE, "predictions.json")):
        base = read(OUT.parent / "task1_v8" / filename)
        totals = {s["sample_id"]: s["output"]["total_score"] for s in base}
        for s in read(root / "task1_grading.json")["samples"]:
            k = s["sample_id"]
            if totals[k] == 10 or k in unstable:
                continue
            src = (root / s["input"]["code_file"]).read_text(encoding="utf-8-sig")
            both = [features(src, read(cc / "rl/tests" / (k+".json")), None) for cc in (GCC11, RUNS)]
            kind = both[0]["kind"]
            if not all(x["compiled"] and not x["blocked"] for x in both):
                continue
            if kind in MULTI:
                if not all(x["pass1"] and "2" not in x["missing"] for x in both):
                    continue
            elif kind in ("name", "uniq"):
                runs = consistent(supplement(kind, src)[0])
                if len(runs) != 24 or "time" in runs or set(runs) <= {"crash", "silent"}:
                    continue
            else:
                continue
            chosen[key(kind, src)] = (kind, src)
    return list(chosen.values())


def main():
    require(not PRIVATE, "Public trials only")
    for kind in ("name", "uniq"):
        fresh(kind)
    items = jobs()
    print(Counter(kind for kind, _ in items), flush=True)
    with ThreadPoolExecutor(max_workers=3) as pool:
        print("Agreement", Counter(pool.map(collect, items)))


if __name__ == "__main__":
    main()
