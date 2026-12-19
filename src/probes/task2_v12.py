"""Counterfactual probes for two single-program tasks. Store counts only."""

from collections import Counter
from hashlib import sha256
from pathlib import Path
from random import Random
import re
from tempfile import TemporaryDirectory

from src.grading.refined import write
from src.models.joint_llm import clean
from src.paths import RUNS
from src.probes.probe_cpp import sandbox
from src.probes.synthetic_data_generator import ARRAY, IO, LOGIC, LOOP
from src.quickcheck import read, require

OUT = RUNS / "experiments/task2_v12"
SEEDS = (191211, 201211)
OPTIONS = ("-O0", "-O2")
REV = "counterfactual-1"

# Match only an index used in the loop body. Inclusive substr lengths are legal.
STRING_LOOP = re.compile(
    r"\bfor\s*\(\s*(?:int|size_t|auto)\s+(\w+)\s*=\s*[01]\s*;\s*\1\s*(<=)\s*(?:\(int\)\s*)?(\w+(?:\[\d+\])?)\.(?:size|length)\(\)\s*;\s*(?:\+\+\1|\1\+\+)\s*\)"
)
ARRAY_LOOP = re.compile(
    r"\bfor\s*\(\s*(?:int|size_t|auto)\s+(\w+)\s*=\s*([01])\s*;\s*\1\s*(<=?)\s*(\w+)\s*(-\s*1)?\s*;\s*(?:\+\+\1|\1\+\+)\s*\)"
)


def edits(kind, src):
    # Match on uncommented text, require a unique verbatim header in the original.
    body = clean(src)
    for match in (STRING_LOOP if kind == "name" else ARRAY_LOOP).finditer(body):
        header = match[0]
        if src.count(header) != 1:
            continue
        if kind == "name":
            if not re.search(
                r"\b" + re.escape(match[3]) + r"\s*\[\s*" + re.escape(match[1]) + r"\s*\]",
                body[match.end() :].split("}", 1)[0],
            ):
                continue
            choices = [(2, "<", "terminator")]
        else:
            choices = []
            if match[2] == "1" and match[3] == "<":
                choices.append((2, "0", "start"))
            if match[3] == "<=" and not match[5]:
                choices.append((3, "<", "end"))
            if match[5] and match[3] == "<":
                choices.append((5, "", "short"))
        for group, value, rule in choices:
            offset = src.index(header) - match.start()
            yield rule, src[: offset + match.start(group)] + value + src[offset + match.end(group) :]


def cases(kind, seed):
    rng = Random(seed)
    if kind == "name":
        for i in range(4):
            a = rng.choice("abwz")
            b = rng.choice("fjns")
            last = b + "".join(rng.choices("abcdxyz", k=i + 1))
            for first in [a, a + "b", a + "a" * 9, a + "z", a + b + "a", a + "zca", a + "abz", a + "b" + b]:
                target = min(
                    first[:j] + last[:k] for j in range(1, len(first) + 1) for k in range(1, len(last) + 1)
                )
                yield first + " " + last + "\n", target
    elif kind == "uniq":
        for _ in range(4):
            a, b, c, d, e = rng.sample(range(11, 90), 5)
            for arr in (
                [c, a, b, d, e],
                [c, a, c, b, d, a, e],
                [a, a, a, b, c, b, b],
                [a, a, b, c, d, d, d],
                [a] * 8,
                [-c, 0, b, -c, 0, d],
                [10**9, -(10**9), 0, 10**9],
                [b],
            ):
                yield array_case(arr)
        for arr in (
            rng.sample(range(1, 20001), 10000),
            [20] * 10000,
            [rng.randrange(1, 32) for _ in range(10000)],
        ):
            yield array_case(arr)
    else:
        raise ValueError(kind)


def array_case(arr):
    values = list(dict.fromkeys(arr))
    return str(len(arr)) + "\n" + " ".join(map(str, arr)) + "\n", " ".join(map(str, [len(values), *values]))


def answers(kind, src, opt, inputs):
    with TemporaryDirectory(dir="/tmp") as tmp:
        folder = Path(tmp)
        (folder / "main.cpp").write_text(src, encoding="utf8")
        rc, _ = sandbox(
            folder, ["g++", "-std=c++11", opt, "-w", "-fmax-errors=2", "main.cpp", "-o", "main"], compile=True
        )
        require(rc in (0, 1), "Compiler resource error")
        if rc:
            return None
        out = []
        for inp, _ in inputs:
            rc, raw = sandbox(folder, ["./main"], inp)
            if rc:
                return None
            out.append(" ".join(raw.split()))
        return out


def masked(inputs, outputs):
    # Ignore decoration, but require both the correct count and every value for a clean array.
    records = Counter()
    for (inp, goal), out in zip(inputs, outputs, strict=True):
        n, *arr = inp.split()
        nums = re.findall(r"-?\d+", out)
        if not nums or not re.search("[a-zA-Z,:]", out):
            return False
        group = "distinct" if len(set(arr)) == int(n) else "repeat"
        if " ".join(nums) == goal:
            records[group] += 1
        elif group == "distinct":
            return False
        elif len(nums) == len(arr) + 1 and nums[0] == n and nums[1:] == arr:
            records["unchanged"] += 1
    return records["distinct"] >= 4 and records["unchanged"] >= 8


def compare(kind, inputs, old, new):
    if not old or not new or len(old) != len(new) or len(old) != len(inputs):
        return False
    good = 0
    for (_, target), a, b in zip(inputs, old, new, strict=True):
        if kind == "name":
            if "\x00" in b or a.count("\x00") > 1 or a.replace("\x00", "") != b:
                return False
        elif b != target:
            return False
        good += int(a != target and b == target)
    return good >= 8


def measure(kind, src, rule):
    inputs = [list(cases(kind, s)) for s in SEEDS]
    all_inputs = inputs[0] + inputs[1]
    cuts = len(inputs[0])

    def both(a, b):
        return all(
            compare(kind, panel, x, y)
            for panel, x, y in zip(inputs, (a[:cuts], a[cuts:]), (b[:cuts], b[cuts:]), strict=True)
        )

    runs = [answers(kind, src, opt, all_inputs) for opt in OPTIONS]
    if not runs[0] or runs[0] != runs[1]:
        return "unstable"
    original = runs[0]
    if rule == "masked":
        return (
            "masked"
            if masked(inputs[0], original[:cuts]) and masked(inputs[1], original[cuts:])
            else "negative"
        )
    hits = []
    for reason, copy in edits(kind, src):
        first = answers(kind, copy, OPTIONS[0], all_inputs)
        if first and both(original, first) and answers(kind, copy, OPTIONS[1], all_inputs) == first:
            hits.append(reason)
    return hits[0] if len(hits) == 1 else "negative"


def eligible(src, probe, tags):
    kind = probe["kind"]
    if kind not in ("name", "uniq") or not probe["compile"]:
        return
    outcomes = set(probe.get("tests", []))
    if "wrong" not in outcomes or outcomes & {"time", "crash", "silent"}:
        return
    if kind == "uniq" and LOGIC not in tags and IO in tags:
        yield "masked", LOGIC
    if (ARRAY if kind == "name" else LOOP) not in tags and any(edits(kind, src)):
        yield "terminator" if kind == "name" else "loop", ARRAY if kind == "name" else LOOP


def collect(job):
    kind, src, rule = job
    key = sha256((REV + repr((SEEDS, OPTIONS, kind, src, rule))).encode()).hexdigest()
    path = OUT / "checks" / (key + ".json")
    if not path.exists():
        write(path, dict(key=key, rule=rule, result=measure(kind, src, rule)))
    data = read(path)
    require(data["key"] == key and data["rule"] == rule, "Wrong probe cache")
    return data["result"]


def confirmation(kind, source, reason):
    """Summarize the only passing edit, without saving source or program outputs."""
    panel = [case for s in SEEDS for case in cases(kind, s)]
    previous = answers(kind, source, OPTIONS[1], panel)
    require(previous is not None, "Failed to replay the unmodified program")
    passing = []
    for label, copy in edits(kind, source):
        if label != reason:
            continue
        changed = answers(kind, copy, OPTIONS[1], panel)
        if compare(kind, panel, previous, changed):
            passing.append(changed)
    require(len(passing) == 1, "Ambiguous confirmation")

    def correct(outputs):
        return sum(x == target for x, (_, target) in zip(outputs, panel, strict=True))

    return dict(
        reason=reason,
        runs=len(panel),
        unique_inputs=len(set(x for x, _ in panel)),
        before_correct=correct(previous),
        after_correct=correct(passing[0]),
        nul_before=sum("\x00" in x for x in previous),
        nul_after=sum("\x00" in x for x in passing[0]),
    )


def controls():
    """Plant the same faults in known seeds, including an unrelated output defect."""
    from src.probes.synthetic_data_generator import NAME_A, UNIQ_A

    name = NAME_A.replace("i<(int)a.size()", "i<=(int)a.size()")
    uniq = UNIQ_A.replace("i=0;i<m", "i=1;i<m")
    require(name != NAME_A and uniq != UNIQ_A, "Seed has changed")
    tests = [
        ("name", name, "terminator", "terminator"),
        ("name", NAME_A, "terminator", "negative"),
        ("uniq", uniq, "loop", "start"),
        ("uniq", UNIQ_A, "loop", "negative"),
        ("uniq", uniq.replace("cout<<m;", "cout<<m+1;"), "loop", "negative"),
    ]
    result = {}
    for index, (kind, src, rule, expected) in enumerate(tests):
        result[kind + str(index)] = collect((kind, src, rule)) == expected
    require(all(result.values()), "Failed C++ controls")
    return result
