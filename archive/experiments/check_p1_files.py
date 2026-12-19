"""Retest blocked P1 with the original CSV bytes and common filenames in Bubblewrap."""
import csv
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import tempfile

from src.paths import RUNS
from src.grading.improve_task13 import load_rows
from src.probes.probe_cpp import build, harness, sandbox
from src.quickcheck import read
from src.grading.refined import PUBLIC, SAMPLE, write


def retest(item):
    src, kind, csvpath = item
    raw = csvpath.read_bytes()
    names = [r[0] for r in list(csv.reader(raw.decode("utf-8-sig").splitlines()))[1:]]
    aliases = ["battles.csv", "battle.csv"] if kind == "battle" else ["generals.csv", "general.csv"]
    expected = [(str(i), name) for i, name in enumerate(names)]
    with tempfile.TemporaryDirectory(dir="/tmp") as tmp:
        folder = Path(tmp)
        body, _ = harness(kind, src, csvpath.name, names_only=True)
        if not body or not build(folder, body)[0]:
            return "unsupported"
        for mode in ("original", "aliases"):
            for path in ([csvpath.name] if mode == "original" else aliases):
                (folder / path).write_bytes(raw)
            for opt in (["1"] if kind == "tree" else ["1","6"]):
                rc, out = sandbox(folder, ["./main", opt])
                records = re.findall(r"^@R (\d+)\|([^\r\n]*)", out, re.M)
                if not rc and f"@N {len(names)}\n" in out and records == expected:
                    return mode
    return "unconfirmed"


def test_files(root):
    rows = load_rows(root)[0]
    exams = {e["exam_id"]:e for e in read(root / "exams.json")["exams"]}
    jobs, controls = [], []
    for row in read(root / "task1_grading.json")["samples"]:
        x = rows[row["sample_id"]]["x"]
        if x["compiled"] and x["multi"] and (x["blocked"] or x["pass1"]) and "1" not in x["missing"]:
            inp = row["input"]
            filename = exams[inp["exam_id"]].get("data_file") or "50-best-european-generals-cleaned-first-20.csv"
            group = controls if x["pass1"] else jobs
            group.append(((root / inp["code_file"]).read_text(encoding="utf-8-sig"),
                          x["kind"], PUBLIC / "data_files" / filename))
    with ThreadPoolExecutor(max_workers=5) as pool:
        return dict(blocked=Counter(pool.map(retest, jobs)), passed=Counter(pool.map(retest, controls)))


if __name__ == "__main__":
    report = dict(sample=test_files(SAMPLE), public=test_files(PUBLIC))
    write(RUNS / "improvements/p1_files.json", report)
    print(report)
