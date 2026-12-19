"""Check P2 record preservation, not just a boolean pass/fail, after P1 succeeds."""

from concurrent.futures import ThreadPoolExecutor
from collections import Counter
from hashlib import sha256
from random import Random
from tempfile import TemporaryDirectory
from pathlib import Path
import re

from src.probes.round17 import OUT, FLAGS, SEEDS
from src.probes.probe_task1_v4 import fixture
from src.probes.task1_v10 import compile_driver, prefix, probe
from src.probes.probe_cpp import sandbox
from src.grading.evidence import features
from src.grading.refined import write
from src.experiments.task1_v6 import GCC11, STABLE
from src.models.joint_llm import PRIVATE, csv_for
from src.paths import RUNS, SAMPLE, RELEASE
from src.quickcheck import read, require


def cases():
    for seed in SEEDS:
        rng = Random(seed)
        for n in [1, 2, 4, 6, 11, 20]:
            yield rng.sample(range(n), n)


def driver(kind, src):
    expected = []
    code = (
        prefix(src).replace("#undef main", "#undef main\n#include <functional>\n#include <vector>")
        + "int t=stoi(argv[1]);"
    )
    for i, order in enumerate(cases()):
        h, goal = fixture(kind, "2", order)
        # Distinguish a blank dummy node from a correct list. Markers are outside the tested code.
        h = h.replace(
            "cout<<x->" + ("battle" if kind == "battle" else "general") + ".name;",
            'cout<<"|"<<x->' + ("battle" if kind == "battle" else "general") + ".name;",
        )
        h = h.replace("cout<<p->general.name;", 'cout<<"|"<<p->general.name;')
        code += f"if(t=={i}){{" + h + "return 0;}"
        expected.append(list(goal[4:-1]))
    return code + "return 1;}", expected


def classify(raw, goal):
    hits = re.findall(r"^@V4\[([^\]\n]*)\]$", raw, re.M)
    if len(hits) != 1:
        return "unmeasured"
    if not hits[0]:
        return "empty"
    if not hits[0].startswith("|") or "!" in hits[0]:
        return "invalid"
    seq = hits[0][1:].split("|")
    if seq == goal:
        return "ok"
    if seq == goal[::-1]:
        return "reversed"
    if Counter(seq) == Counter(goal):
        return "reordered"
    if seq == ["", *goal]:
        return "sentinel"
    if seq == goal + [""]:
        return "extra"
    if seq == goal[:-1]:
        return "lost_last"
    if seq == goal[1:]:
        return "lost_first"
    if seq == goal[:1]:
        return "head"
    if seq == goal[-1:]:
        return "tail"
    return "other"


def run(kind, src, path, flag):
    prior = probe(kind, src, path, flag)
    if not prior["p1"]:
        return prior
    with TemporaryDirectory(dir="/tmp") as tmp:
        folder = Path(tmp)
        body, targets = driver(kind, src)
        if not compile_driver(folder, body, flag):
            return prior
        prior["p2"] = []
        for i, target in enumerate(targets):
            rc, raw = sandbox(folder, ["./main", str(i)])
            if rc:
                prior["p2"].append("runtime")
                break
            prior["p2"].append(classify(raw, target))
    return prior


def jobs(root):
    unstable = {
        k
        for v in ("gcc11", "gcc15")
        for k, flags in read(STABLE / (v + "_checks.json")).items()
        if not all(flags)
    }
    exams = {e["exam_id"]: e for e in read(root / "exams.json")["exams"]}
    for s in read(root / "task1_grading.json")["samples"]:
        k, inp = s["sample_id"], s["input"]
        if k in unstable or inp["exam_type"] != "multi_problem":
            continue
        src = (root / inp["code_file"]).read_text(encoding="utf-8-sig")
        obs = [features(src, read(cc / "rl/tests" / (k + ".json")), None) for cc in (GCC11, RUNS)]
        if not all(
            x["compiled"] and x["pass1"] and not x["blocked"] and "2" not in x["missing"] for x in obs
        ):
            continue
        path = csv_for(exams[inp["exam_id"]])
        kind = obs[0]["kind"]
        tag = sha256(
            (("r17.2" if kind == "tree" else "r17.1") + kind + src + repr(list(cases()))).encode()
            + path.read_bytes()
        ).hexdigest()
        yield k, tag, kind, src, path


def collect(job):
    _, tag, kind, src, path = job
    dest = OUT / "multi" / (tag + ".json")
    if not dest.exists():
        modes = [run(kind, src, path, f) for f in FLAGS]
        write(dest, dict(key=tag, kind=kind, modes=modes))
    rec = read(dest)
    require(rec["key"] == tag and rec["kind"] == kind, "Bad multi cache")
    return rec["modes"]


if __name__ == "__main__":
    require(not PRIVATE, "Public inputs only")
    with ThreadPoolExecutor(max_workers=4) as pool:
        for split in (SAMPLE, RELEASE):
            print(
                split.name,
                Counter(
                    "unstable" if a != b else "passed" if a["p1"] else "no_match"
                    for a, b in pool.map(collect, jobs(split))
                ),
                flush=True,
            )
