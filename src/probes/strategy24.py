"""Compare complete output traces to competing algorithms using two C++ builds."""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

from src.grading.refined import write
from src.models.joint_llm import PRIVATE
from src.paths import RUNS
from src.probes.contrast23 import jobs
from src.probes.paired_boundary import all_positive, sandbox, encode
from src.quickcheck import require

OUT = RUNS / "experiments/strategy24"


def cases(kind, seed):
    rng = Random(seed)
    if kind == "uniq":
        for _ in range(4):
            a, b, c = rng.sample(range(1, 130), 3)
            for x in [
                [a],
                [a, b],
                [b, a, c],
                [a, a, b, c],
                [a, b, a, c, b],
                [a, b, a, b, c, a],
                [a] * 4,
                [c, b, a] + rng.choices([a, b, c], k=9),
            ]:
                yield x
                yield [1 - i for i in x]
    elif kind == "name":
        for _ in range(6):
            a, b, c = sorted(rng.sample("abcdefghijklmnopqrstuvwxy", 3))
            for left in (
                a,
                c,
                a + b + a,
                a + c + a,
                a + a + c,
                a + b + b + a,
                c + a + b,
                c + b + c,
                c + a * 8 + c,
                c + c * 9,
            ):
                yield left, b
                yield left, b + c + a
    elif kind == "arm":
        for val in sorted(all_positive()):
            yield val
            if val > 10:
                yield val + rng.choice([-1, 1, 2])
        yield 10**9
    else:
        raise ValueError(kind)


def targets(kind, x):
    if kind == "uniq":
        first = list(dict.fromkeys(x))
        patterns = {
            "ok": first,
            "sorted": sorted(first),
            "desc": sorted(first, reverse=True),
            "last": list(reversed(dict.fromkeys(reversed(x)))),
            "adjacent": [v for i, v in enumerate(x) if i == 0 or v != x[i - 1]],
            "once": [v for v in x if x.count(v) == 1],
            "raw": x,
            "reverse": first[::-1],
            "drop_zero": [v for v in first if v != 0],
        }
        return {k: [str(len(v)), *map(str, v)] for k, v in patterns.items()} | {
            "no_count": list(map(str, first)),
            "drop_first": [str(len(first)), *map(str, first[1:])],
        }
    if kind == "arm":
        return {
            "ok": [str(x in all_positive())],
            "cube": [str(x == sum(int(d) ** 3 for d in str(x)))],
            "constant_false": ["False"],
            "constant_true": ["True"],
        }
    a, b = x

    def prefix(inclusive):
        return (
            a[: next((i for i in range(1, len(a)) if (a[i] > b[0] if inclusive else a[i] >= b[0])), len(a))]
            + b[0]
        )

    val = min(a[:i] + b[:j] for i in range(1, len(a) + 1) for j in range(1, len(b) + 1))
    return {
        k: [v]
        for k, v in {
            "ok": val,
            "take_equal": prefix(True),
            "initials": a[0] + b[0],
            "full_left": a + b[0],
            "full_right": a[0] + b,
            "concat": a + b,
            "skip": a[0] + "".join(c for c in a[1:] if c < b[0]) + b[0],
            "skip_equal": a[0] + "".join(c for c in a[1:] if c <= b[0]) + b[0],
            "first": a[0],
            "left": a,
            "reverse": b + a,
            "min": min(a) + min(b),
        }.items()
    }


def trace(folder, kind, seed):
    hits = Counter()
    records = []
    for x in cases(kind, seed):
        rc, out = sandbox(folder, ["./main"], str(x) + "\n" if kind == "arm" else encode(kind, x))
        if rc:
            return {"error": "execution"}
        y = out.split()
        options = targets(kind, x)
        matches = sorted(k for k, t in options.items() if t == y)
        hits.update(matches)
        records.append(["ok" in matches, len(y), len(y) == len(options["ok"]), matches])
    return {"n": len(records), "hits": dict(hits), "trace": records}


def measure(job):
    key, kind, src, label = job
    runs = []
    with TemporaryDirectory(dir="/tmp") as d:
        folder = Path(d)
        (folder / "main.cpp").write_text(src, encoding="utf8")
        for mode in ("-O0", "-O2"):
            rc, _ = sandbox(
                folder, ["g++", "-std=c++11", mode, "-w", "main.cpp", "-o", "main"], compile=True
            )
            if rc:
                break
            run = trace(folder, kind, 2412)
            if not run.get("n"):
                break
            if run["hits"].get("ok", 0) < run["n"] and max(run["hits"].values(), default=0) == run["n"]:
                run["extra"] = trace(folder, kind, 24122026)
            runs.append(run)
    stable = len(runs) == 2 and runs[0] == runs[1]
    return key, dict(
        kind=kind,
        control=label,
        stable=stable,
        source=sha256(src.encode()).hexdigest(),
        result=runs[0] if stable else None,
    )


def run():
    require(not PRIVATE, "Public evaluation only")
    tasks = list(jobs())
    records = {}
    with ThreadPoolExecutor(5) as pool:
        for k, r in pool.map(measure, tasks):
            records[k] = r
            if len(records) % 20 == 0:
                print(len(records), len(tasks), flush=True)
    require(len(tasks) == len(records), "Duplicate input")
    write(OUT / "traces.json", records)
    print("Stable", sum(v["stable"] for v in records.values()))


if __name__ == "__main__":
    run()
