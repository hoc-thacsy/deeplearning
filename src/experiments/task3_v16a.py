"""Task 3 V16a. Remove quoted compiler diagnostics only at Level 2."""

import argparse
from collections import Counter
from pathlib import Path
import re

from src.paths import LEVELS_FILE, RELEASE, RESULTS_DIR, RUNS, SAMPLE
from src.quickcheck import audit_levels, read, require, validate
from src.submission_archive import digest

TRIAL = RESULTS_DIR / "NOP_BAI/02_THU_NGHIEM"
BASE = TRIAL / "Task3_V15b/predictions.json"
BASE_SHA = "f2855ec37a9abd2ee7601c4ad003c5a937947a1847563f56a3ca4d3549706e85"
FILE = TRIAL / "Task3_V16a/predictions.json"
FILE_SHA = "bebef59a37c90ab27c8e0ce553f251e55bb21e87b8da1b1864ae08cd0baca4da"
OUT = RUNS / "experiments/task3_v16a"
QUOTE = re.compile(r" GCC báo “[^“”\r\n]+”\.$")
LOCATION = re.compile(r"Lỗi biên dịch(?: ở P[1-4])? tại dòng [1-9]\d*, cột [1-9]\d*\. \S.+\.")
REPAIR = re.compile(r"\b(?:GCC báo|must be initialized|did you mean|suggested alternative|fix-it)\b", re.I)


def revise(text, level):
    """Keep the diagnosis intact. Fail closed on an unexpected or incomplete template."""
    require(level in (1, 2, 3), "Unsupported feedback level")
    if level == 2:
        cleaned = QUOTE.sub("", text)
        if cleaned != text:
            require(LOCATION.fullmatch(cleaned), "Missing location or Vietnamese diagnosis")
        text = cleaned
    if level <= 2:
        require(not REPAIR.search(text), "Unreviewed compiler hint or quotation")
    return text


def run(root):
    from src.grading.feedback_audit import audit
    from src.grading.guided_feedback import leakage
    from src.grading.refined import write
    from src.reproduce_best import feedback_level

    require(root in (SAMPLE, RELEASE), "Expected course sample or public release")
    public = root == RELEASE
    part, name = ("public", "predictions.json") if public else ("sample", "sample.json")
    prev = OUT.parent / "task3_v15b"
    src = BASE if public else prev / name
    require(digest(src) == read(prev / "report.json")[part]["sha256"], "Unexpected V15b input")
    if public:
        require(digest(src) == BASE_SHA, "Not the scored V15b release")

    space = read(root / "label_space.json")
    labels = space["taxonomy_error"]
    task = read(root / "task3_feedback.json")
    samples = {r["sample_id"]: r for r in task["samples"]}
    require(len(samples) == len(task["samples"]) == task["n_samples"], "Invalid Task 3 sample list")
    if public:
        audit_levels(read(LEVELS_FILE), samples, space["feedback_level"])

    base = validate(read(src), set(samples), 3, {}, labels)
    rows, levels, changes = [], Counter(), Counter()
    for key, prior in base.items():
        level = feedback_level(samples[key]["input"]["target_feedback_level"], space)
        levels[level] += 1
        text = revise(prior["feedback"], level)
        if text != prior["feedback"]:
            require(level == 2 and "Lỗi biên dịch" in prior["taxonomy_error"], "Unexpected edit")
            changes[level] += 1
        codes = [labels.index(tag) + 1 for tag in prior["taxonomy_error"]]
        require(not audit(text, level, codes) and not leakage(text, level), "Feedback audit failed")
        rows.append(dict(sample_id=key, output=dict(prior, feedback=text)))

    updated = validate(rows, set(samples), 3, {}, labels)
    require(all(updated[k]["taxonomy_error"] == base[k]["taxonomy_error"] for k in base), "Label drift")
    dest = OUT / name
    require(not dest.exists() or read(dest) == rows, "Different output already exists")
    write(dest, rows, prediction=True)
    return dict(
        n=len(rows),
        levels=levels,
        changed_feedback=changes,
        changed_labels=0,
        level_2_quotes_remaining=0,
        static_flags=0,
        baseline_sha256=digest(src),
        sha256=digest(dest),
    )


def build():
    from src.experiments.package_trials import publish
    from src.grading.refined import write

    report = dict(sample=run(SAMPLE), public=run(RELEASE))
    public = report["public"]
    require(public["n"] == 328 and public["changed_feedback"] == {2: 38}, "V16a scope changed")
    require(public["sha256"] == FILE_SHA, "Different V16a payload")
    public["public_score"] = None
    publish(FILE.parent, {FILE.name: (OUT / FILE.name).read_bytes()})
    write(OUT / "report.json", report)


def check(path):
    """No model, dataset or third-party package required on the submission PC."""
    info = read(OUT / "report.json")["public"]
    require(digest(BASE) == info["baseline_sha256"] == BASE_SHA, "V15b baseline mismatch")
    require(
        path.name == "predictions.json" and digest(path) == info["sha256"] == FILE_SHA,
        "Wrong file for Task 3 V16a",
    )
    before, after = read(BASE), read(path)
    require(len(before) == len(after) == info["n"] == 328, "Unexpected row count")
    changed = 0
    for a, b in zip(before, after, strict=True):
        if a == b:
            continue
        old = a["output"]
        text = revise(old["feedback"], 2)
        expected = dict(a, output=dict(old, feedback=text))
        require(b == expected, "Unexpected change outside the compiler quote")
        changed += 1
    require(changed == 38, "Expected 38 changes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    args = parser.add_mutually_exclusive_group()
    args.add_argument("--build", action="store_true", help="Regenerate with course inputs and V15b cache")
    args.add_argument("--file", type=Path, default=FILE, help="Check a downloaded copy")
    options = parser.parse_args()
    try:
        if options.build:
            build()
        check(options.file)
    except (OSError, ValueError) as error:
        parser.exit(1, f"STOP: {error}\n")
    print("OK Task 3 V16a | 328 rows | SHA-256", digest(options.file))
    print(options.file)
