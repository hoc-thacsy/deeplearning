"""Task 1 only. Measure performance, missing fields and near misses on paired C++ inputs."""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from random import Random
import re
from tempfile import TemporaryDirectory

from src.experiments.task1_v6 import GCC11, STABLE
from src.grading.evidence import features
from src.grading.refined import write
from src.models.joint_llm import PRIVATE, KINDS
from src.paths import RELEASE, SAMPLE, RUNS
from src.probes.probe_cpp import sandbox
from src.probes.round16 import FLAGS
from src.quickcheck import read, require

OUT = RUNS / "experiments/round17"
SEEDS = (150919, 291503)
REV = "17.1"


def panel(kind, seed):
    rng = Random(seed)
    for i in range(8):
        if kind == "uniq":
            a, b, c, d, e, f = rng.sample(range(12, 96), 6)
            sets = [
                [c, b, a, f, e],
                [c, b, c, a, f, b, e, a],
                [c, c, c, b, b, a, f, e],
                [a, b, b, c, b, b, d, f, d],
                [0, b, c, 0, -a, b, c],
                [-a, b, -a, c, d, -e, d],
            ]
            for group, arr in zip(("distinct", "scattered", "runs", "mixed", "zero", "negative"), sets):
                yield group, arr
        elif kind == "name":
            a = chr(rng.randint(97, 104))
            b = chr(rng.randint(110, 116))
            u, v = chr(ord(b) - 1), chr(ord(b) + 1)
            right = b + chr(rng.randint(97, 122))
            for label, left in (
                ("one", a),
                ("take", a + u + u),
                ("cut", a + v + v),
                ("equal", a + b + u),
                ("skip", a + v + u),
                ("long", a + u * 8 + v),
            ):
                yield label, (left, right)
        else:
            raise ValueError(kind)
    if kind == "uniq":
        for group, arr in (
            ("one", [rng.randint(100, 999)]),
            ("all_equal", [rng.randint(-50, -1)] * 9),
            ("limit", [10**9, 0, -(10**9), 10**9]),
            ("many", [rng.choice([6, 3, 8, 2, 4, 5]) for _ in range(10000)]),
            ("max_repeat", [42] * 10000),
            ("max_distinct", rng.sample(range(101, 20000), 10000)),
        ):
            yield group, arr


def encode(kind, item):
    if kind == "name":
        return " ".join(item) + "\n"
    return str(len(item)) + "\n" + " ".join(map(str, item)) + "\n"


def evaluate_name(pair, raw):
    a, b = pair
    prefixes = {a[:i] + b[:j] for i in range(1, len(a) + 1) for j in range(1, len(b) + 1)}
    target = min(prefixes)
    text = raw.strip()
    if not text:
        return "silent"
    if text == target:
        return "ok"
    if re.sub(r"[\s\x00]+", "", text) == target:
        return "layout"
    if text in prefixes:
        return "valid"
    if text == target[:-1]:
        return "no_last"
    if text == target[1:]:
        return "no_first"
    if text == a:
        return "left"
    if text == b:
        return "right"
    if text == a[0]:
        return "initial"
    if text == b[0]:
        return "suffix"
    if text.isalpha() and text[0] == a[0] and text[-1] == b[0]:
        return "endpoints"
    return "wrong"


def evaluate_array(values, raw):
    unique = list(dict.fromkeys(map(str, values)))
    tokens = [str(len(unique)), *unique]
    out = raw.split()
    if not out:
        return "silent"
    if out == tokens:
        return "ok"
    if out == unique:
        return "no_count"
    if out == tokens[:1]:
        return "count_only"
    if out[1:] == unique:
        return "wrong_count"
    if "".join(out) == "".join(tokens):
        return "compact"
    nums = re.findall(r"-?\d+", raw)
    if nums == tokens:
        return "decorated"
    if nums == unique:
        return "values"
    if nums[1:] == unique:
        return "first_field"
    if not nums:
        return "unparsed"
    if len(unique) > 2 and nums[0] == tokens[0]:
        data = nums[1:]
        if sorted(data) == sorted(unique):
            return "permutation"
        if data == unique[1:]:
            return "drop_first"
        if data == unique[:-1]:
            return "drop_last"
        if data[:-1] == unique:
            return "extra_tail"
        if set(data) == set(unique):
            return "repeated"
        return "count_match"
    if len(unique) > 2 and len(nums) > len(unique) and nums[-len(unique) :] == unique:
        return "suffix"
    return "wrong"


def measure(kind, src, opt):
    with TemporaryDirectory(dir="/tmp") as tmp:
        folder = Path(tmp)
        (folder / "main.cpp").write_text(src, encoding="utf8")
        rc, _ = sandbox(
            folder, ["g++", "-std=c++11", opt, "-w", "-fmax-errors=2", "main.cpp", "-o", "main"], compile=True
        )
        require(rc == 0, "Cannot compile previously runnable program")
        out = {}
        for seed in SEEDS:
            for group, item in panel(kind, seed):
                rc, raw = sandbox(folder, ["./main"], encode(kind, item))
                if rc:
                    val = "timeout" if rc in (-9, -24, 124, 137, 152) else "crash"
                else:
                    val = (evaluate_name if kind == "name" else evaluate_array)(item, raw)
                out.setdefault(group, []).append(val)
                if val == "timeout" or out[group].count("crash") >= 4:
                    return out
        return out


def jobs(root):
    unstable = {
        k
        for v in ("gcc11", "gcc15")
        for k, flags in read(STABLE / (v + "_checks.json")).items()
        if not all(flags)
    }
    for s in read(root / "task1_grading.json")["samples"]:
        k, inp = s["sample_id"], s["input"]
        kind = KINDS[inp["exam_id"]]
        if k in unstable or kind not in ("name", "uniq"):
            continue
        src = (root / inp["code_file"]).read_text(encoding="utf-8-sig")
        obs = [features(src, read(cc / "rl/tests" / (k + ".json")), None) for cc in (GCC11, RUNS)]
        if not all(
            x["compiled"] and not x["counts"]["time"] and not x["hard"] and x["kind"] == kind for x in obs
        ):
            continue
        if all(x["f"] == 1 for x in obs):
            continue
        h = sha256((REV + kind + src + repr(SEEDS)).encode()).hexdigest()
        yield k, h, kind, src


def collect(job):
    _, key, kind, src = job
    path = OUT / "partial" / (key + ".json")
    if not path.exists():
        modes = [measure(kind, src, opt) for opt in FLAGS]
        write(path, dict(key=key, kind=kind, modes=modes))
    r = read(path)
    require(r["key"] == key and r["kind"] == kind, "Bad partial cache")
    return r["modes"]


def complete(kind, runs):
    a, b = runs
    return (
        a == b
        and len(a) == (6 if kind == "name" else 12)
        and all(
            len(v)
            == (
                2
                if g in ("one", "all_equal", "limit", "many", "max_repeat", "max_distinct") and kind == "uniq"
                else 16
            )
            for g, v in a.items()
        )
        and all("timeout" not in v for v in a.values())
    )


if __name__ == "__main__":
    require(not PRIVATE, "Public only")
    with ThreadPoolExecutor(max_workers=4) as pool:
        for split in (SAMPLE, RELEASE):
            todo = {j[1]: j for j in jobs(split)}
            print(
                split.name,
                Counter(
                    (j[2], complete(j[2], vals))
                    for j, vals in zip(todo.values(), pool.map(collect, todo.values()), strict=True)
                ),
                flush=True,
            )
