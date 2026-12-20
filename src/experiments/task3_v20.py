"""Task 3 V20. Recheck Level 3 output diagnoses for duplicate removal, starting at V18b."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from src.experiments.task3_v18 import TRIAL, inputs
from src.grading.feedback_audit import CODE, audit
from src.grading.guided_feedback import leakage
from src.models.joint_llm import KINDS, PRIVATE
from src.paths import RELEASE, RUNS, SAMPLE
from src.probes import task3_v20 as tests
from src.probes.probe_cpp import sandbox
from src.quickcheck import read, require, validate
from src.submission_archive import digest

BASE = TRIAL / "Task3_V18b/predictions.json"
BASE_SHA = "d59855d5380f889b7e43955f6163b54e29197a7a9608b7482e0d56b21d96bb14"
DEST = TRIAL / "Task3_V20"
OUT = RUNS / "experiments/task3_v20"
MESSAGES = {
    "count_then_drop_first": (
        "Với mảng 7, 6, 7, chương trình đếm đúng hai giá trị phân biệt nhưng chỉ in số 6 sau số đếm. "
        "Kết quả sai vì thiếu giá trị đầu tiên. Em thử kiểm tra chỉ số bắt đầu của vòng lặp in mảng."
    ),
    "first_only": (
        "Với mảng 7, 6, 7, chương trình chỉ in số 7. Đầu ra sai vì thiếu cả số lượng lẫn giá trị 6. "
        "Em thử theo dõi độ dài mảng sau mỗi lượt của vòng lặp, nhất là khi hai phần tử cạnh nhau khác nhau."
    ),
    "glued_raw": (
        "Với mảng 7, 6, 7, chương trình in liền độ dài ban đầu và phần tử đầu thành 37. "
        "Số lượng sai vì vẫn tính cả lần lặp lại của số 7. Em thử kiểm tra bước loại trùng trước khi in và cách tách hai phần của đầu ra."
    ),
    "adjacent_only": (
        "Với dãy 7, 7, 6, chương trình đếm đúng hai giá trị phân biệt. Khi đổi thành 7, 6, 7, "
        "kết quả sai vì số 7 được tính hai lần. Em thử xem vòng lặp đã so sánh số cuối với những phần tử nào."
    ),
    "zero_stream": (
        "Trong vòng lặp loại trùng, điều kiện rẽ nhánh ghi đè một phần tử mảng bằng giá trị kế tiếp. "
        "Với dãy 7, 6, 7, đầu ra chỉ có hai số 0 nên số lượng bị sai. Em thử theo dõi giá trị hai ô trước và sau khi xét điều kiện."
    ),
}


def revise(reason, old):
    if reason not in MESSAGES:
        return old
    text = MESSAGES[reason]
    # Keep independently observed out-of-bounds evidence on larger inputs.
    if "phép truy cập" in old:
        if reason != "adjacent_only" or "cho mảng" not in old:
            return old
        text = old.split(". ", 1)[0] + ". " + text
    return text


def verify(before, records, samples, levels, names):
    after = validate(records, set(samples), 3, {}, names)
    changed = []
    for key, r in after.items():
        text = r["feedback"]
        require(r["taxonomy_error"] == before[key]["taxonomy_error"], "Taxonomy changed")
        tags = [names.index(t) + 1 for t in r["taxonomy_error"]]
        require(not audit(text, levels[key], tags) and not leakage(text, levels[key]), "Compliance failure")
        if r != before[key]:
            require(levels[key] == 3 and KINDS[samples[key]["exam_id"]] == "uniq", "Outside scope")
            require("Em thử" in text and not CODE.search(text), "Missing hint or contains code")
            changed.append(key)
    return changed


def baseline(samples, names):
    require(digest(BASE) == BASE_SHA, "Expected scored V18b")
    return validate(read(BASE), set(samples), 3, {}, names)


def check():
    report = read(DEST / "manifest.json")
    path = DEST / "predictions.json"
    require(digest(path) == report["sha256"] and report["base_sha256"] == BASE_SHA, "Changed release")
    samples, levels, names = inputs(RELEASE)
    before = baseline(samples, names)
    changed = verify(before, read(path), samples, levels, names)
    require(len(changed) == sum(report["rules"].values()) == report["changed"], "Changes differ from report")
    print(f"V20 | {len(samples)} rows | {len(changed)} changes | {digest(path)}")


def build():
    from src.experiments.package_trials import publish
    from src.grading.refined import write

    require(not PRIVATE, "Public development only")
    samples, levels, names = inputs(RELEASE)
    before = baseline(samples, names)
    jobs = {}
    for key, inp in samples.items():
        if levels[key] != 3 or KINDS[inp["exam_id"]] != "uniq" or names[0] in before[key]["taxonomy_error"]:
            continue
        path = (RELEASE / inp["code_file"]).resolve()
        require(
            path.is_relative_to((RELEASE / "submissions").resolve()) and path.suffix == ".cpp", "Bad path"
        )
        jobs[key] = path.read_text(encoding="utf-8-sig")
    controls = list(tests.controls())
    with TemporaryDirectory(dir="/tmp") as tmp:
        rc, compiler = sandbox(Path(tmp), ["g++", "-dumpfullversion"], compile=True)
        require(not rc and compiler.strip().startswith("15."), "Expected GCC 15")
    with ThreadPoolExecutor(4) as pool:
        require(
            list(pool.map(tests.probe, [s for _, s in controls])) == [r for r, _ in controls],
            "Control failed",
        )
        evidence = dict(zip(jobs, pool.map(tests.probe, jobs.values()), strict=True))
    rules = Counter()
    records = []
    for key, r in before.items():
        reason = evidence.get(key)
        new = revise(reason, r["feedback"])
        if new != r["feedback"]:
            rules[reason] += 1
        records.append(dict(sample_id=key, output=dict(r, feedback=new)))
    changed = verify(before, records, samples, levels, names)
    require(changed and len(changed) == sum(rules.values()), "No verified effect")
    samples_real, levels_real, _ = inputs(SAMPLE)
    covered = sum(levels_real[k] == 3 and KINDS[r["exam_id"]] == "uniq" for k, r in samples_real.items())
    path = OUT / "predictions.json"
    write(path, records, prediction=True)
    report = dict(
        base="Task3_V18b",
        base_sha256=BASE_SHA,
        sha256=digest(path),
        rows=len(records),
        public_score=None,
        changed=len(changed),
        rules=rules,
        changed_labels=0,
        level=3,
        kind="uniq",
        programs_tested=len(jobs),
        real_sample_coverage=covered,
        controls=len(controls),
        primary_cases=len(tests.PRIMARY),
        additional_cases=len(tuple(tests.holdout())),
        seed=tests.SEED,
        gcc=compiler.strip(),
        flags=["-O0", "-O2"],
        sanitizer="undefined",
    )
    write(OUT / "manifest.json", report)
    publish(DEST, {n: (OUT / n).read_bytes() for n in ("predictions.json", "manifest.json")})
    print(report)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", action="store_true")
    if parser.parse_args().build:
        build()
    check()
