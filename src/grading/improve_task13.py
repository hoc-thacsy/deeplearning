"""Task 1 v2 and Task 3 v5. Run with Python 3.10+ after probe_task13.py."""
from collections import Counter

from src.paths import LEVELS_FILE
from src.grading.evidence import DIMS, score
from src.grading.feedback_audit import audit
from src.grading.guided_feedback import RESULTS, compilation, leakage, single
from src.probes.probe_task13 import OUT, jobs
from src.quickcheck import audit_levels, read, require, validate
from src.submission_archive import historical
from src.grading.refined import PUBLIC, SAMPLE, infer, write
from src.grading.task3_v4 import compiler_quote, coverage, multi_v4
from src.grading.v4 import refine_v4


def grade(row, retry, *, comment_credit=True):
    """Use evidence from the submitted code only. No feedback or level."""
    x = row["x"]
    points = score(x, 1)
    if x["multi"]:
        return points, "original"
    tests = Counter(retry.get("results", []))
    n = sum(tests.values())
    if not n:
        return points, "original"
    correct = tests["ok"] + tests["padding"]
    if retry.get("unwrapped"):
        # Diagnostic copy only. The submitted version still has no executable main.
        if comment_credit and x["commented"] and correct > n / 2 and not tests["timeout"]:
            return [0, 0, round(4 * correct / n), 0, 0, 1], "commented_solution"
        return points, "original"
    checks = Counter(bug for bug, _ in row["detail"].get("checks", []))
    if tests["padding"] == n and x["good"]:
        points[1] = 0
        return points, "leading_space"
    if tests["timeout"] == n and checks["return"] and checks["return"] == sum(checks.values()):
        return [1, 0, 0, 0, 0, points[5]], "missing_return"
    # Count partial progress when exact stdout matching hid correct values.
    # The total count alone is never accepted as a complete list.
    if (not x["counts"]["ok"] and tests["presentation"] >= 3 and not checks["return"]
            and not tests["timeout"] and not x["good"] and not x["hard"]):
        fraction = tests["presentation"] / n
        if fraction >= .4:
            points[1] = 0
            points[2] = max(points[2], 3 if fraction >= .8 else 2)
            points[3] = max(points[3], int(fraction >= .5))
            return points, "partial_output"
    if x["good"] and x["counts"]["ok"] and n > len(x["raw"]["tests"]):
        # Require the regular and instrumented builds to agree on an extra failed test.
        paired = zip(retry["results"], row["detail"].get("checks", []))
        if any(a == b and a not in {"ok", "padding", "presentation", "format"}
               for a, (b, _) in paired):
            points[3] = min(1, points[3])
            return points, "extra_failure"
    return points, "original"


def tags_for(row):
    # Keep the rule stage of Task 3 v4, before the logistic model expanded the set.
    x = row["x"]
    tags = refine_v4(x, row["detail"], row["v3"])
    if x["multi"] and x["compiled"] and x["pass1"] and any(i in x["missing"] for i in "234"):
        tags.add(3)
    return tags


def explain_single(x, d, tags, level, retry):
    """Give one concrete failure, then describe other observed symptoms before the hint."""
    text = single(x, tags, d, level) if tags else ""
    if not tags:
        text = "Kết quả đúng trên các ca đã kiểm tra."
        if level == 3:
            text += " " + {"uniq": "Em thử thêm dãy có số âm lặp ở hai đầu.",
                            "name": "Em thử thêm hai tên có nhiều ký tự đầu giống nhau.",
                            "arm": "Em thử thêm số có chữ số không ở giữa."}[x["kind"]]
        return text
    if not text and 2 in tags and "padding" in retry.get("results", []):
        text = "Ở đầu ra, có khoảng trắng thừa trước kết quả."
        if level == 3:
            text += " Em thử đối chiếu ký tự đầu tiên được in với mẫu của đề."
    if not text and 8 in tags and x["pow"]:
        text = "Ở bước tính lũy thừa, bài dùng hàm có sẵn mà đề đã cấm."
        if level == 3:
            text += " Em thử biểu diễn phép tính bằng các phép toán cơ bản."
    if not text and 8 in tags and not x["eff"]:
        text = "Ở phần loại trùng, các vòng lặp lồng nhau có thể làm thuật toán chậm trên dãy dài."
        if level == 3:
            text += " Em thử đếm số lần so sánh khi mọi phần tử đều khác nhau."
    body, sep, hint = text.partition(" Em thử ")
    observed = Counter(bug for bug, _ in d.get("checks", []))
    if x["kind"] == "name" and 3 in tags and any(
            RESULTS[bug][0] in body for bug in ("invalid_prefix", "nonminimal", "excess_prefix")):
        body = body.replace("Ở phần ghép tên,", "Ở phần ghép tên, logic chọn tiền tố chưa đúng vì")
    if x["kind"] == "uniq" and 3 in tags:
        for bug in ("duplicate", "order", "different_values", "wrong_count"):
            if observed[bug]:
                symptom = RESULTS[bug][0]
                if symptom in body:
                    body = body.replace("Ở phần loại trùng,", "Ở phần loại trùng, kết quả sai vì")
                else:
                    body += " Có ca sai kết quả vì " + symptom + "."
                break
    if 2 in tags and observed["missing_count"] and "thiếu số lượng" not in body:
        body += " Có ca đầu ra thiếu số lượng phần tử phân biệt."
    if 4 in tags and observed["timeout"] and "không kết thúc" not in body:
        body += " Có ca chương trình không kết thúc trong thời gian thử."
    return coverage(body, tags, 2).strip() + sep + hint


def feedback(row, tags, level, retry):
    """Use only measured facts at L2 and one next step at L3."""
    x, d = row["x"], row["detail"]
    if level == 1:
        if x["blank"]:
            return "Bài nộp của em chưa thể đánh giá đầy đủ. Em xem lại nhé."
        if not tags:
            return "Tốt, bài làm của em đạt các ca đã kiểm tra."
        return "Bài làm của em còn điểm chưa đáp ứng yêu cầu. Em xem lại nhé."
    if not x["compiled"]:
        text = compilation(x, level)
        # Retain the actual GCC diagnostic for locating the fault, without fix-it suggestions.
        text = (compiler_quote(x) + " " + text).strip()
    elif x["multi"]:
        text = multi_v4(x, tags, d, level)
        if x["pass1"] and x["parts"].get("1") in ("crash", "time") and "6" in x["parts"]:
            text = ("P1 đọc đủ tên và đúng thứ tự khi được truyền sẵn số bản ghi. "
                    + text.replace("Ở P1,", "Khi thử P1 với số lượng ban đầu bằng không,", 1))
        if x["parts"].get("limited"):
            text = text.replace(
                "cấu trúc dữ liệu khác khai báo", "cấu trúc dữ liệu của hàm khác khai báo")
    else:
        return explain_single(x, d, tags, level, retry)
    # Cover further labels without appending one generic hint per label.
    return coverage(text, tags, 2).strip()


def load_rows(root):
    rows, names = infer(root)
    retries = {}
    for k, _, _, _, key in jobs(root, rows):
        record = read(OUT / "probes" / (k + ".json"))
        require(record["key"] == key, "Stale diagnostic " + k)
        retries[k] = record
    return rows, names, retries


def run(root):
    rows, names, retries = load_rows(root)
    space = read(root / "label_space.json")
    limits = {d["name"]: d["range"][1] for d in space["rubric"]["dimensions"]}
    require(list(limits) == list(DIMS), "Unexpected rubric")
    source = read(root / "task1_grading.json")["samples"]
    ids = {r["sample_id"] for r in source}
    require(len(source) == len(ids) == len(rows) and ids == rows.keys(), "Task 1 IDs")
    first, third, reasons = [], [], Counter()
    for k, row in rows.items():
        points, reason = grade(row, retries.get(k, {}))
        reasons[reason] += 1
        require(not row["x"]["blocked"] or sum(points) <= 1, "P1 gate")
        first.append(dict(sample_id=k, output=dict(rubric=dict(zip(DIMS, points)), total_score=sum(points))))
    validate(first, ids, 1, limits, names)

    samples = read(root / "task3_feedback.json")["samples"]
    inputs = {r["sample_id"]: r["input"] for r in samples}
    require(len(samples) == len(inputs) and inputs.keys() == ids, "Task 3 IDs")
    if root == PUBLIC:
        audit_levels(read(LEVELS_FILE),
                     {r["sample_id"]: r for r in samples}, space["feedback_level"])
    for k, row in rows.items():
        level = int(inputs[k]["target_feedback_level"][6])
        require(level in (1, 2, 3), "Unsupported feedback level")
        tags = tags_for(row)
        text = feedback(row, tags, level, retries.get(k, {}))
        hits = audit(text, level, sorted(tags))
        require(not hits and not leakage(text, level), f"Feedback audit {k}: {hits}")
        third.append(dict(sample_id=k, output=dict(taxonomy_error=[names[i-1] for i in sorted(tags)],
                                                    feedback=text)))
    validate(third, ids, 3, limits, names)
    if root == PUBLIC:
        for task, output in [(1, first), (3, third)]:
            path = OUT / f"task{task}/predictions.json"
            if historical(path).exists():
                require(read(path) == output, f"Refusing to overwrite a different {path}")
            else:
                write(path, output)
            validate(read(path), ids, task, limits, names)
    return rows, retries, first, third, reasons


if __name__ == "__main__":
    for split in (SAMPLE, PUBLIC):
        print(split, run(split)[-1])
