"""C++11 paired functional diagnostics on three single-program exercises.

Never use requested feedback levels, grading targets, instructor feedback or label fields.
The cache only contains category codes, build mode and input fingerprints.
"""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from random import Random
import re
from tempfile import TemporaryDirectory

from src.grading.refined import write
from src.models.joint_llm import KINDS, PRIVATE
from src.paths import RELEASE, RUNS, SAMPLE
from src.probes.probe_cpp import sandbox
from src.quickcheck import require, read

OUT = RUNS / "experiments/round16"
SEEDS = (241219, 371219)
FLAGS = ("-O0", "-O2")
VERSION = "r16-1"


def panel(kind, seed):
    """Eight ordinary, eight structural and four limiting cases per panel."""
    rng = Random(seed)
    if kind == "name":
        for i in range(20):
            m = rng.randint(3, 8)
            first = chr(rng.randint(98, 120))
            begin = chr(rng.randint(97, 122))
            last = first + "".join(rng.choices("abcdefghijklmnopqrstuvwxyz", k=rng.randrange(1, 9)))
            if i < 8:
                a = begin + "".join(rng.choices("abcdefghijklmnopqrstuvwxyz", k=m - 1))
            elif i < 12:
                a = begin + chr(ord(first) - 1) * (m - 2) + first
            elif i < 16:
                a = begin + chr(ord(first) + 1) + chr(ord(first) - 1) * (m - 2)
            elif i == 16:
                a = begin
            elif i == 17:
                a = begin + chr(ord(first) - 1) * 9
            elif i == 18:
                a = begin + first * 9
                last = first
            else:
                a = begin + chr(ord(first) - 1) * 8 + chr(ord(first) + 1)
                last = first + begin * 9
            target = min(a[:x] + last[:y] for x in range(1, len(a) + 1) for y in range(1, len(last) + 1))
            yield a + " " + last + "\n", target
    elif kind == "uniq":
        for i in range(20):
            values = rng.sample(range(2, 85), 6)
            if i < 4:
                arr = values[: i + 3]
            elif i < 8:
                arr = values + values[1:4] + values[::-1]
            elif i < 12:
                arr = [0, *values, -values[0], 0, -values[0], values[3]]
            elif i < 16:
                arr = [v for v in values for _ in range(i - 10)]
            elif i == 16:
                arr = [-values[2]]
            elif i == 17:
                arr = [10**9, -(10**9), 0, *values, -(10**9), 10**9]
            elif i == 18:
                arr = (values * 60)[: rng.randint(280, 320)]
            else:
                arr = (values * 1700)[: 10000 if seed == SEEDS[0] else 9999]
            distinct = list(dict.fromkeys(arr))
            yield f"{len(arr)}\n" + " ".join(map(str, arr)) + "\n", " ".join(
                map(str, [len(distinct), *distinct])
            )
    elif kind == "arm":
        # The supply of true positives is small. Split by value, pair with near misses.
        pos = (
            [153, 407, 8208, 54748, 93084, 1741725, 24678050, 472335975]
            if seed == SEEDS[0]
            else [370, 371, 1634, 9474, 92727, 548834, 146511208, 912985153]
        )
        for n in [j for a in pos for j in (a, a + rng.randrange(2, 18))] + (
            [2, 10, 999999999, 1000000000] if seed == SEEDS[0] else [8, 100, 998999999, 999999990]
        ):
            digits = str(n)
            yield digits + "\n", str(n == sum(int(d) ** len(digits) for d in digits))
    else:
        raise ValueError(kind)


def classify(kind, stdin, target, raw):
    value = " ".join(raw.split())
    if not value:
        return "silent"
    if value == target:
        return "ok"
    if value.casefold() == target.casefold():
        return "case"
    if "\x00" in value and value.replace("\x00", "") == target:
        return "nul"
    if value.endswith(target) and re.fullmatch(r"[a-zA-ZÀ-ỹ :?=\-]{2,90}[:=] *", value[: -len(target)]):
        return "prompt"
    if kind == "arm":
        return (
            "miss"
            if target == "True" and value == "False"
            else "false_alarm" if target == "False" and value == "True" else "other"
        )
    if kind == "name":
        a, b = stdin.split()
        if value in {a[:i] + b[:j] for i in range(1, len(a) + 1) for j in range(1, len(b) + 1)}:
            return "nonminimal"
        if value == target[1:]:
            return "no_initial"
        if value == target[:-1]:
            return "no_suffix"
        if value.replace(" ", "") == target:
            return "spaces"
        return "invalid"
    want = target.split()
    got = value.split()
    if got == want[1:]:
        return "list_only"
    if got == want[:1]:
        return "count_only"
    if got[1:] == want[1:]:
        return "wrong_count"
    if got[0] == want[0] and sorted(got[1:]) == sorted(want[1:]):
        return "order"
    if re.findall(r"-?\d+", value) == want:
        return "decorated"
    if got[0] == want[0]:
        return "count_match"
    return "other"


def jobs(split):
    unstable = set()
    for v in ("gcc11", "gcc15"):
        unstable.update(
            k
            for k, checks in read(OUT.parent / "stability" / (v + "_checks.json")).items()
            if not all(checks)
        )
    for item in read(split / "task1_grading.json")["samples"]:
        k, inp = item["sample_id"], item["input"]
        if inp["exam_type"] != "single_problem" or k in unstable:
            continue
        kind = KINDS[inp["exam_id"]]
        obs = [read(cache / "rl/tests" / (k + ".json")) for cache in (RUNS, OUT.parent / "gcc11")]
        if not all(x["compile"] and x["kind"] == kind and "time" not in x["tests"] for x in obs):
            continue
        src = (split / inp["code_file"]).read_text(encoding="utf-8-sig")
        tag = sha256(
            (VERSION + kind + src + repr([list(panel(kind, seed)) for seed in SEEDS])).encode()
        ).hexdigest()
        yield k, tag, kind, src


def build_run(kind, src, flag):
    with TemporaryDirectory(dir="/tmp") as tmp:
        folder = Path(tmp)
        (folder / "main.cpp").write_text(src, encoding="utf-8")
        rc, _ = sandbox(
            folder,
            ["g++", "-std=c++11", flag, "-w", "-fmax-errors=3", "main.cpp", "-o", "main"],
            compile=True,
        )
        require(rc in (0, 1), "Compiler resource error")
        if rc:
            return []
        results = []
        for seed in SEEDS:
            for inp, target in panel(kind, seed):
                rc, raw = sandbox(folder, ["./main"], inp)
                code = (
                    ("timeout" if rc in (124, -9, -24, 137, 152) else "crash")
                    if rc
                    else classify(kind, inp, target, raw)
                )
                results.append(code)
                if code == "timeout" or results.count("crash") >= 3:
                    return results
        return results


def collect(job):
    _, tag, kind, src = job
    path = OUT / "cases" / (tag + ".json")
    if not path.exists():
        modes = [build_run(kind, src, f) for f in FLAGS]
        write(path, dict(tag=tag, kind=kind, results=modes))
    data = read(path)
    require(data["tag"] == tag and data["kind"] == kind, "Unexpected functional cache")
    return data["results"]


if __name__ == "__main__":
    require(not PRIVATE, "Public inputs only")
    with ThreadPoolExecutor(max_workers=5) as pool:
        for split in (SAMPLE, RELEASE):
            todo = {job[1]: job for job in jobs(split)}
            results = list(pool.map(collect, todo.values()))
            print(
                split.name,
                len(todo),
                Counter("complete" if len(a) == 40 and a == b else "unresolved" for a, b in results),
                flush=True,
            )
