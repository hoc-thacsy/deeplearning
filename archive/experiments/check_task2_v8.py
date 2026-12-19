"""Paired C++11 regression fixtures for hard-coded CSV paths. Run in WSL."""
from collections import Counter
import csv
import re
from pathlib import Path
from tempfile import TemporaryDirectory

from src.models.joint_llm import clean
from src.probes.probe_cpp import build, harness, sandbox
from src.quickcheck import read, require
from src.grading.refined import PUBLIC, write
from src.grading.task2_v2 import fixed_file
from src.grading.task2_v7 import REPORTS, SYN
from archive.experiments.task2_v8 import CSV, collect, fixed_input


def check_reader(code, kind, csv_path):
    """Vary just the path, then just the record order. Check names and count only."""
    rows = list(csv.reader(csv_path.read_text(encoding="utf-8-sig").splitlines()))
    header, records = rows[0], rows[1:]
    require(len(records) == 20, "Expected 20 records")
    src, _ = harness(kind, code, csv_path.name, names_only=True)
    head, found, tail = src.rpartition('string path=(id==1||id==6)?')
    require(found and ";" in tail, "Missing P1 harness")
    src = head + "string path=argv[2];" + tail.split(";", 1)[1]
    with TemporaryDirectory(dir="/tmp") as tmp:
        folder = Path(tmp)
        if not build(folder, src)[0]:
            return "unsupported"
        observed = []
        for filename, data in [(csv_path.name, records), ("renamed.csv", records),
                               ("renamed.csv", records[::-1])]:
            path = folder / filename
            with path.open("w", encoding="utf-8", newline="") as f:
                csv.writer(f, lineterminator="\n").writerows([header, *data])
            expected = [(str(i), r[0]) for i,r in enumerate(data)]
            passed = False
            for option in (["1"] if kind == "tree" else ["1", "6"]):
                rc, out = sandbox(folder, ["./main", option, filename])
                actual = re.findall(r"^@R (\d+)\|([^\r\n]*)", out, re.M)
                if rc == 0 and "@N 20\n" in out and actual == expected:
                    passed = True
                    break
            observed.append(passed)
            path.unlink()
    return " / ".join("match" if status else "unconfirmed" for status in observed)


def check_changed_readers():
    variants, _ = collect(PUBLIC)
    exams = {e["exam_id"]:e for e in read(PUBLIC / "exams.json")["exams"]}
    counts = Counter()
    from src.models.joint_llm import KINDS
    for row in read(PUBLIC / "task2_error_taxonomy.json")["samples"]:
        variant = variants[row["sample_id"]]
        if variant["filename"] == variant["v7"]:
            continue
        if variant["evidence"] == "no_executable":
            counts["no_executable"] += 1
            continue
        inp = row["input"]
        code = (PUBLIC / inp["code_file"]).read_text(encoding="utf-8-sig")
        exam = inp["exam_id"]
        path = PUBLIC / "data_files" / exams[exam]["data_file"]
        counts[check_reader(code, KINDS[exam], path)] += 1
    print("P1 original / renamed / reordered", counts)
    write(REPORTS / "task2_v8_readers.json", counts)


def rewrite(code, form, fixed):
    def replace(match):
        var, name = match.groups()
        arg = name if fixed else "filename"
        if form == "temporary":
            return f"auto {var} = ifstream({arg});"
        return f"string src_{var} = {arg}; ifstream {var}(src_{var});"
    out, n = re.subn(r'\bifstream\s+(\w+)\s*\(\s*(' + CSV + r')\s*\);', replace, code)
    require(n > 0, "Expected a CSV literal")
    return out


def run():
    report = {}
    for row in read(SYN / "dataset.json")["rows"]:
        if row["mutations"] != ["fixed_name"]:
            continue
        code = (SYN / "programs" / (row["id"] + ".cpp")).read_text(encoding="utf8")
        for form in ("temporary", "variable"):
            counts = report.setdefault(form, Counter())
            for fixed in (False, True):
                src = rewrite(code, form, fixed)
                with TemporaryDirectory(dir="/tmp") as tmp:
                    require(build(Path(tmp), src, syntax=True)[0], "Fixture failed C++11 syntax check")
                before = fixed_file(clean(src))
                after = before or bool(fixed_input(src))
                counts["n"] += 1
                counts["v7_correct"] += int(before == fixed)
                counts["v8_correct"] += int(after == fixed)
                counts["v8_fp"] += int(after and not fixed)
    require(bool(report), "Missing fixtures")
    print(report)
    write(REPORTS / "task2_v8_filenames.json", report)


if __name__ == "__main__":
    run()
    check_changed_readers()
