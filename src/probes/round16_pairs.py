"""Cross-check counterexamples by changing only one input property in each pair."""

from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from random import Random
from tempfile import TemporaryDirectory
from pathlib import Path
from src.probes.round16 import jobs, collect, OUT, FLAGS, classify
from src.probes.probe_cpp import sandbox
from src.grading.refined import write
from src.models.joint_llm import PRIVATE
from src.quickcheck import require, read
from src.paths import SAMPLE, RELEASE


def pairs(kind):
    rng = Random(19122026)
    if kind == "name":
        for trial in range(6):
            head = chr(97 + trial)
            u = chr(101 + trial)
            v = chr(ord(u) + 1)
            w = chr(ord(v) + 1)
            rhs = v + head + u
            for label, first, second in [
                ("tie", head + u + w, head + v + w),
                ("resume", head + w + w, head + w + u),
                ("short", head + w, head),
                ("tail", head + u, head + u + u),
            ]:
                for a in [first, second]:
                    # Independent oracle. The optimal right prefix always has length one.
                    text = a[0]
                    for ch in a[1:]:
                        if ch >= rhs[0]:
                            break
                        text += ch
                    yield trial, label, a + " " + rhs + "\n", text + rhs[0]
    elif kind == "uniq":
        for trial in range(6):
            a, b, c, d = rng.sample(range(11, 87), 4)
            for label, first, second in [
                ("repeat", [a, b, c, a, b, d], [a, b, c, a, b, d, b, c]),
                ("zero", [a, b, c, a, d], [0, b, c, 0, d]),
                ("sign", [a, b, a, c, d], [-a, b, -a, c, d]),
                ("permutation", [a, b, a, c, d], [b, a, b, c, d]),
            ]:
                for arr in [first, second]:
                    target = [x for i, x in enumerate(arr) if x not in arr[:i]]
                    yield trial, label, str(len(arr)) + "\n" + " ".join(map(str, arr)) + "\n", " ".join(
                        map(str, [len(target), *target])
                    )
    elif kind == "arm":
        for trial, n in enumerate((153, 370, 371, 407, 1634, 8208)):
            for label, first, second in [
                ("digit", n, trial + 1),
                ("near", n, n + 41),
                ("large", n, 999990000 + trial),
                ("zero", n, 10000 * (trial + 1)),
            ]:
                for val in (first, second):
                    s = str(val)
                    yield trial, label, s + "\n", str(val == sum(int(ch) ** len(s) for ch in s))
    else:
        raise ValueError(kind)


def run(kind, src, opt):
    with TemporaryDirectory(dir="/tmp") as temp:
        folder = Path(temp)
        (folder / "main.cpp").write_text(src, encoding="utf8")
        rc, _ = sandbox(
            folder, ["g++", "-std=c++11", opt, "-w", "-fmax-errors=3", "main.cpp", "-o", "main"], compile=True
        )
        require(rc == 0, "Cannot rebuild a previously executable submission")
        out = {}
        for _, label, inp, expected in pairs(kind):
            rc, text = sandbox(folder, ["./main"], inp)
            if rc:
                return {}
            verdict = classify(kind, inp, expected, text)
            out.setdefault(label, []).append(verdict)
        return out


def paired(job, runs):
    _, key, kind, src = job
    if not (len(runs[0]) == 40 and runs[0] == runs[1] and not set(runs[0]) & {"crash", "timeout"}):
        return {}
    fingerprint = sha256((key + repr(list(pairs(kind))) + "pairs-v1").encode()).hexdigest()
    target = OUT / "pairs" / (fingerprint + ".json")
    if not target.exists():
        vals = [run(kind, src, opt) for opt in FLAGS]
        write(target, dict(key=fingerprint, results=vals))
    rec = read(target)
    require(rec["key"] == fingerprint, "Bad pair fingerprint")
    a, b = rec["results"]
    return a if a == b else {}


def verify(job):
    a, b = collect(job)
    if a != b or len(a) != 40 or a == ["ok"] * 40 and job[2] != "arm":
        return False
    return bool(paired(job, (a, b)))


def diagnostics(root):
    """Only promote stable full panels. Perfect non-Armstrong runs need no pair tests."""
    for job in jobs(root):
        k, _, kind, _ = job
        a, b = collect(job)
        if a != b or len(a) != 40 or set(a) & {"timeout", "crash"}:
            continue
        if a == ["ok"] * 40 and kind != "arm":
            continue
        probes = paired(job, (a, b))
        expect = {label for _, label, _, _ in pairs(kind)}
        if set(probes) == expect and all(len(v) == 12 for v in probes.values()):
            yield k, a, probes


if __name__ == "__main__":
    require(not PRIVATE, "Public cases only")
    with ThreadPoolExecutor(max_workers=5) as pool:
        for split in (SAMPLE, RELEASE):
            todo = {job[1]: job for job in jobs(split)}
            print(split.name, sum(pool.map(verify, todo.values())), flush=True)
