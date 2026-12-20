"""New boundary panels for timeouts, edge cases and peak-sized arrays."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from src.experiments.task1_v6 import GCC11
from src.models.joint_llm import KINDS
from src.paths import RELEASE, RUNS, SAMPLE
from src.probes.probe_cpp import sandbox
from src.probes.robust20 import MODES, arm_goal, classify, encode
from src.probes.synthetic_data_generator import SEEDS
from src.quickcheck import read, require


def cases(kind):
    if kind == "arm":
        yield "example", [1634, 123]
        yield "ordinary", [153, 9475, 370, 122]
        yield "edge", [1, 10**9, 5, 146511208, 146511209, 912985153]
    elif kind == "name":
        yield "example", [("harry", "potter"), ("tom", "riddle")]
        yield "ordinary", [("della", "dora"), ("lana", "mia"), ("gemma", "ellen"), ("mei", "lin")]
        yield "edge", [("a", "a"), ("z", "b"), ("z" * 10, "z"), ("baaacaaaaa", "c" * 10),
                       ("za" * 5, "b" * 10), ("b" + "a" * 9, "z" * 10)]
    else:
        require(kind == "uniq", "Unsupported problem")
        yield "example", [[1, 5, 3, 7, 2, 3, 2, 5, 2, 6, 5, 6, 5, 7, 2, 3], [5] * 5]
        yield "ordinary", [[8, 6, 8, 7, 5, 5, 9], [41, 20, 41, 19, 20, 3], [10, 1, 10], [2, 1, 3]]
        yield "edge", [[0], [-10**9], [10**9, 0, -(10**9), 10**9], [0, 3, 0, 1],
                       [-2, -3, -2, -1], [4, 4]]
        # Ordered, reverse, alternating signs, singleton last and constant.
        yield "peak", [list(range(10000)), list(range(10000, 0, -1)),
                       [(-1)**i * i for i in range(10000)], [9]*9999 + [0], [71]*10000]


def exercise(job):
    key, kind, source, group, slow = job
    record = dict(kind=kind, group=group, slow=slow, runs={})
    with TemporaryDirectory(dir="/tmp") as temp:
        folder = Path(temp)
        (folder / "main.cpp").write_text(source, encoding="utf8")
        for mode in MODES:
            rc, _ = sandbox(folder, ["g++", "-std=c++11", mode, "-w", "-fmax-errors=2",
                                     "main.cpp", "-o", "main"], compile=True)
            require(rc == 0, "Compilation failed")
            run = record["runs"][mode] = {}
            for group_name, inputs in cases(kind):
                outcomes = run[group_name] = []
                for item in inputs:
                    data = str(item) + "\n" if kind == "arm" else encode(kind, item)
                    rc, raw = sandbox(folder, ["./main"], data)
                    if rc in (-9, -24, 124, 137, 152):
                        state = "timeout"
                    elif rc:
                        state = "crash"
                    elif kind == "arm":
                        state = "ok" if raw.strip() == arm_goal(item) else "wrong"
                    else:
                        state = classify(kind, item, raw)
                    outcomes.append(state)
    return key, record


def jobs():
    for kind in ("arm", "uniq", "name"):
        for key, source in SEEDS[kind].items():
            yield key, kind, source, "control", False
    for group, folder in (("sample", SAMPLE), ("public", RELEASE)):
        for row in read(folder / "task1_grading.json")["samples"]:
            key, inp = row["sample_id"], row["input"]
            kind = KINDS[inp["exam_id"]]
            if kind not in ("arm", "uniq", "name"):
                continue
            probes = [read(cc / "rl/tests" / (key + ".json")) for cc in (GCC11, RUNS)]
            require(all(p["kind"] == kind and p["revision"] == 4 for p in probes), "Wrong cache")
            if all(p["compile"] for p in probes):
                source = (folder / inp["code_file"]).read_text(encoding="utf-8-sig")
                yield key, kind, source, group, any("time" in p["tests"] for p in probes)


if __name__ == "__main__":
    work = list(jobs())
    with ThreadPoolExecutor(max_workers=4) as pool:
        result = dict(pool.map(exercise, work))
    require(len(result) == len(work), "Duplicate key")
    print(json.dumps(result, sort_keys=True))
