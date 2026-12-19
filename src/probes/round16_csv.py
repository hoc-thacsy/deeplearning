"""Audit P1 sensitivity to final newline and CRLF vs LF. Never grant dependent credit."""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import csv
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from src.experiments.task1_v6 import GCC11, STABLE
from src.grading.evidence import features
from src.grading.refined import write
from src.models.joint_llm import PRIVATE, csv_for
from src.paths import RUNS, RELEASE, SAMPLE
from src.probes.probe_cpp import sandbox
from src.probes.round16 import OUT, FLAGS
from src.probes.task1_v10 import compile_driver, csv_driver, expected_record
from src.quickcheck import require, read


def jobs(root):
    unstable = {
        k
        for v in ("gcc11", "gcc15")
        for k, flags in read(STABLE / (v + "_checks.json")).items()
        if not all(flags)
    }
    exams = {e["exam_id"]: e for e in read(root / "exams.json")["exams"]}
    for r in read(root / "task1_grading.json")["samples"]:
        k, inp = r["sample_id"], r["input"]
        if k in unstable or inp["exam_type"] != "multi_problem":
            continue
        src = (root / inp["code_file"]).read_text(encoding="utf-8-sig")
        obs = [features(src, read(cc / "rl/tests" / (k + ".json")), None) for cc in (RUNS, GCC11)]
        if not all(x["compiled"] and x["blocked"] for x in obs):
            continue
        path = csv_for(exams[inp["exam_id"]])
        key = sha256(("csv-1" + obs[0]["kind"] + src + path.name).encode() + path.read_bytes()).hexdigest()
        yield key, obs[0]["kind"], src, path


def audit(kind, src, path, mode):
    lines = path.read_bytes().decode("utf-8-sig").splitlines()
    require(len(lines) == 21, "Unexpected CSV")
    with TemporaryDirectory(dir="/tmp") as tmp:
        folder = Path(tmp)
        driver = csv_driver(kind, src).replace('"records.csv"', '"' + path.name + '"')
        if not compile_driver(folder, driver, mode):
            return {}
        result = {}
        for label, sep, end in (
            ("original", "\r\n", True),
            ("unix", "\n", True),
            ("crlf_trim", "\r\n", False),
            ("lf_trim", "\n", False),
        ):
            section = {}
            for name, subset in (("source", lines[1:]), ("reverse", lines[:0:-1]), ("short", lines[1:6])):
                n = len(subset)
                data = sep.join([lines[0], *subset]) + (sep if end else "")
                (folder / path.name).write_bytes(data.encode())
                target = [f"@N {n}"] + [expected_record(kind, row) for row in csv.reader(subset)]
                section[name] = []
                for initial in ([0] if kind == "tree" else [0, n]):
                    rc, text = sandbox(folder, ["./main", str(initial)])
                    if rc in (124, -9, -24, 137, 152):
                        return {"timeout": True}
                    found = [s for s in text.splitlines() if s.startswith(("@N ", "@V "))]
                    section[name].append(not rc and found == target)
                if not any(section[name]):
                    break
            result[label] = section
        return result


def collect(job):
    key, kind, src, path = job
    dest = OUT / "csv" / (key + ".json")
    if not dest.exists():
        modes = [audit(kind, src, path, mode) for mode in FLAGS]
        write(dest, dict(key=key, kind=kind, modes=modes))
    rec = read(dest)
    require(rec["key"] == key, "Unexpected CSV key")
    a, b = rec["modes"]
    if not a or not b:
        return "unavailable"
    if a != b:
        return "different"
    if "timeout" in a:
        return "timeout"
    if any(len(d) == 3 and any(all(col) for col in zip(*d.values())) for d in a.values()):
        return "passes_all"
    if any(any(d["source"]) for d in a.values()):
        return "passes_source_only"
    return "no_match"


def main():
    require(not PRIVATE, "Public inputs only")
    with ThreadPoolExecutor(max_workers=4) as pool:
        for group, root in (("sample", SAMPLE), ("public", RELEASE)):
            report = Counter(pool.map(collect, jobs(root)))
            write(OUT / (group + "_csv.json"), report)
            print(group, report, flush=True)


if __name__ == "__main__":
    main()
