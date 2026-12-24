"""Look for a reproducible one-bound repair in a disposable C++11 sandbox."""

import hashlib
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from random import Random

from src.experiments.task2_v17 import masked, WHILE
from src.grading.refined import write
from src.models.joint_llm import PRIVATE
from src.paths import RUNS, SYNTHETIC, RELEASE, SAMPLE
from src.probes.probe_cpp import sandbox
from src.probes.strategy24 import targets, encode, all_positive
from src.quickcheck import read, require

OUT = RUNS / "experiments/loop24"
BOUND = re.compile(
    r"\bfor\s*\(\s*(?:(?:int|long|size_t|auto|ll|unsigned)\s+)*(\w+)\s*=\s*([012])\s*;\s*\1\s*(<=?)\s*(?:\(int\)\s*)?(\w+(?:\s*\.\s*(?:length|size)\s*\(\))?)(\s*-\s*1)?\s*;\s*(?:\+\+\1|\1\+\+)\s*\)"
)
DIGITS = re.compile(r"\bwhile\s*\(\s*(\w+)\s*(%\s*10\s*(?:!=|>)\s*0)\s*\)")
GUARD = re.compile(r"\bwhile\s*\(\s*((\w+)\s*\[\s*(\w+)\s*\]\s*<\s*\w+\s*\[\s*0\s*\])\s*\)")


def mutations(src):
    body = masked(src)
    for pat in (DIGITS, WHILE):
        for m in pat.finditer(body):
            yield "digits", src[: m.start(2)] + ">0" + src[m.end(2) :]
    for m in BOUND.finditer(body):
        if m[5]:
            yield "drop_last", src[: m.start(5)] + src[m.end(5) :]
        else:
            yield "upper", src[: m.start(3)] + ("<=" if m[3] == "<" else "<") + src[m.end(3) :]
        if m[2] != "0":
            yield "start", src[: m.start(2)] + str(int(m[2]) - 1) + src[m.end(2) :]
    for m in GUARD.finditer(body):
        yield "guard", src[: m.start(1)] + f"({m[2]}[{m[3]}]!=0) && " + src[m.start(1) :]


def panels(kind):
    rng = Random(8413)
    if kind == "arm":
        seq = [1, 5, 10, 123, 153, 154, 370, 371, 407, 8208, 9474, 9475, 54748, 100, 1000000000, 999999999]
        extra = (
            sorted(all_positive() - set(seq))
            + [101, 10001, 999999, 912985154]
            + [rng.randrange(11, 10**9) for _ in range(12)]
        )
    elif kind == "name":
        seq = [
            ("a", "b"),
            ("ab", "z"),
            ("aca", "b"),
            ("a", "a"),
            ("zz", "zz"),
            ("ab", "b"),
            ("xab", "c"),
            ("zyx", "x"),
            ("abaa", "a"),
            ("aaaaaaaaaa", "z"),
            ("aba", "ca"),
            ("aa", "a"),
        ]
        extra = [
            ("k", "zzz"),
            ("ac", "zzzzzzzzzz"),
            ("fff", "fa"),
            ("bzzb", "c"),
            ("abcde", "d"),
            ("az", "az"),
        ]
        for n in range(1, 11):
            for _ in range(4):

                def word(count):
                    return "".join(rng.choices("abcdef", k=count))

                extra.append((word(n), word(rng.randint(1, 10))))
    elif kind == "uniq":
        seq = [
            [1],
            [3, 2, 3],
            [2, 1],
            [0],
            [0, 0],
            [5] * 5,
            [4, 4, 2, 4, 3],
            [-1, 0, -1],
            [3, 1, 1, 1, 1, 3, 2],
            [1, 2, 3, 4, 4],
            [10**9, -(10**9), 10**9],
        ]
        extra = [[0, 1, 2, 0], [-1, -1, 0, 0, 1, 1], [-(10**9)] * 2, [10**9], [3, 8, 1, 8, 2]]
        extra.extend(rng.choices([-2, -1, 0, 1, 2, 6], k=1 + i % 19) for i in range(36))
    else:
        raise ValueError(kind)
    for panel in (seq, extra):
        yield [(str(x) + "\n" if kind == "arm" else encode(kind, x), targets(kind, x)["ok"]) for x in panel]


def test(src, flag, inputs, stop=False):
    with TemporaryDirectory(dir="/tmp") as tmp:
        path = Path(tmp)
        (path / "main.cpp").write_text(src, encoding="utf8")
        ret, _ = sandbox(
            path,
            [
                "g++",
                "-std=c++11",
                flag,
                "-w",
                "-fsanitize=undefined",
                "-fno-sanitize-recover=all",
                "main.cpp",
                "-o",
                "main",
            ],
            compile=True,
        )
        if ret:
            return None
        result = []
        for x, expected in inputs:
            rc, out = sandbox(path, ["./main"], x)
            if rc:
                return None
            result.append(out.split())
            if stop and result[-1] != expected:
                return None
        return result


def inspect(record):
    k, kind, src = record
    train, check = panels(kind)
    meta = dict(
        kind=kind, sha256=hashlib.sha256(src.encode()).hexdigest(), edits=[], n=[len(train), len(check)]
    )
    seq = train + check
    original = test(src, "-O0", train)
    if not original:
        return k, meta
    failed = [i for i, r in enumerate(original) if r != train[i][1]]
    if not failed:
        return k, meta
    todo = [train[i] for i in failed] + [row for j, row in enumerate(train) if j not in failed] + check
    for tag, edited in mutations(src):
        if test(edited, "-O0", todo, True) and test(edited, "-O2", todo, True):
            meta["edits"].append(tag)
    if meta["edits"]:
        second = test(src, "-O0", check)
        if second and original + second == test(src, "-O2", seq):
            meta["wrong"] = [len(failed), sum(v != x[1] for v, x in zip(second, check))]
    return k, meta


def candidates():
    for folder in (RELEASE, SAMPLE):
        for row in read(folder / "task2_error_taxonomy.json")["samples"]:
            k = row["sample_id"]
            p = read(RUNS / "rl/tests" / (k + ".json"))
            if (
                p["kind"] in ("arm", "name", "uniq")
                and p["compile"]
                and "wrong" in p["tests"]
                and "time" not in p["tests"]
            ):
                yield k, p["kind"], (folder / row["input"]["code_file"]).read_text(encoding="utf-8-sig")
    for row in read(SYNTHETIC / "dataset.json")["rows"]:
        k = row["id"]
        p = row["evidence"]["probe"]
        if (
            p["kind"] in ("arm", "name", "uniq")
            and p["compile"]
            and "wrong" in p["tests"]
            and "time" not in p["tests"]
        ):
            yield k, p["kind"], (SYNTHETIC / "programs" / (k + ".cpp")).read_text(encoding="utf-8-sig")


def run():
    require(not PRIVATE, "Public development only")
    jobs = [r for r in candidates() if any(mutations(r[2]))]
    print("Jobs", len(jobs), flush=True)
    result = {}
    with ThreadPoolExecutor(6) as pool:
        for k, meta in pool.map(inspect, jobs):
            result[k] = meta
            if meta["edits"]:
                print(len(result), meta["kind"], meta["edits"], meta.get("wrong"), flush=True)
    write(OUT / "repairs.json", result)


if __name__ == "__main__":
    run()
