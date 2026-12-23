"""Probe whitespace, loss of separators and extra output before normalizing C++ output."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from src.grading.refined import write
from src.models.joint_llm import KINDS, PRIVATE
from src.paths import RUNS, RELEASE, SAMPLE
from src.probes.task1_recheck import grading_inputs
from src.probes.probe_cpp import sandbox
from src.probes.paired_boundary import compile_mode
from src.quickcheck import read, require

OUT = RUNS/"experiments/hybrid23plus/raw.json"


def examples(kind):
    if kind == "arm":
        for n in (5, 11, 370, 183, 92727, 501, 8208, 14):
            digits = str(n)
            yield digits+"\n", str(n == sum(int(d)**len(digits) for d in digits))
    elif kind == "name":
        for a,b in (("g","h"),("ab","z"),("za","a"),("qaab","b"),("aa","aa"),
                    ("bob","k"),("abc","de"),("zabb","a")):
            yield a+" "+b+"\n", min(a[:i]+b[:j] for i in range(1,len(a)+1) for j in range(1,len(b)+1))
    elif kind == "uniq":
        for a in ([4,1,4],[8,7,6,5,6,5],[1,2],[5,5,5],[0,-1,0],[21,32,4,21],[-8,3,3,12],[77,4,7]):
            unique = list(dict.fromkeys(a))
            yield f"{len(a)}\n"+" ".join(map(str,a))+"\n", " ".join(map(str,[len(unique)]+unique))
    else:
        raise ValueError(kind)


def inspect(kind, out, expected):
    if not out.strip():
        return "blank"
    if out.strip().split() == expected.split():
        if out.startswith((" ", "\t", "\n", "\r")):
            return "leading"
        if kind == "uniq" and len(out.strip().splitlines()) == 1:
            return "one_line"
        return "ok"
    if out.strip().lower() == expected.lower() or kind == "arm" and out.strip() == str(int(expected=="True")):
        return "case"
    if kind == "uniq" and "".join(out.split()) == "".join(expected.split()):
        return "joined"
    if out.strip().endswith(expected) and ":" in out:
        return "prompt"
    if "\x00" in out:
        return "nul"
    return "wrong"


def measure(job):
    key, kind, source = job
    result = {}
    with TemporaryDirectory(dir="/tmp") as tmp:
        folder = Path(tmp)
        (folder/"main.cpp").write_text(source, encoding="utf8")
        for flag in ("-O0","-O2"):
            compile_mode(folder, flag)
            counts = Counter()
            for data, expected in examples(kind):
                rc, out = sandbox(folder, ["./main"], data)
                counts[inspect(kind,out,expected) if rc == 0 else "failed"] += 1
                if counts["failed"] >= 2:
                    break
            result[flag] = counts
    return key, result


def run():
    require(not PRIVATE, "Development only")
    jobs = []
    for root in (SAMPLE, RELEASE):
        for key, exam, source in grading_inputs(root):
            if exam["exam_type"] != "single_problem":
                continue
            probe = read(RUNS/"rl/tests"/(key+".json"))
            if probe["compile"] and "time" not in probe["tests"]:
                jobs.append((key, KINDS[exam["exam_id"]], source))
    with ThreadPoolExecutor(4) as pool:
        values = dict(pool.map(measure,jobs))
    require(len(values)==len(jobs), "Duplicate keys")
    write(OUT, values)
    print("Observed", len(values))


if __name__ == "__main__":
    run()
