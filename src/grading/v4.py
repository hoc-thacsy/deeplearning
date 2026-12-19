"""Task 2 v4 and Task 3 v3, built on the cached Task 2 v3 pipeline.

Task 2 v4 changes two label decisions, each backed by the instructor's own wording on the
32 labelled samples (feedback is only read for this design analysis, never as model input):
  * "Lỗi edge case" is never predicted: 0/32 sample submissions carry it although 22 lost
    edge_case rubric points, so the label is near-degenerate in the instructors' practice.
  * In multi-problem exams an unimplemented part or a placeholder `return;` is not a
    "Lỗi hàm" (S101, S108, S109, S110, S112). Keep "Lỗi hàm" only with direct evidence:
    a failed string-to-number conversion (S113, S114), a reachable end of a non-void
    function, a call/signature mismatch, or an interface the harness could not call.

Task 3 v3 reuses these labels and rewrites L2/L3 feedback in the instructors' layout:
per-part status for multi-problem exams, the prerequisite rule when P1 fails, the compiler
message for compile errors and one sentence for every predicted label.
Outputs go to results/runs/v4 only; earlier submissions are left untouched.
"""
from collections import Counter
import re
import sys

from src.paths import LEVELS_FILE, RUNS
from src.grading.evidence import diagnosis
from src.grading.guided_feedback import RESULTS, RUNTIME, compilation, feedback as feedback_v2, leakage, multi, runtime_message, single
from src.models.joint_llm import PUBLIC, SAMPLE
from src.quickcheck import read, require, validate, audit_levels
from src.grading.refined import infer, write
from src.models.run_bandit import f1

OUT = RUNS / "v4"
EDGE = 7
FUNC = 6
FUNC_COMPILE = re.compile(r"no matching function|could not convert|cannot convert|invalid conversion"
                          r"|too (?:few|many) arguments")
P1_KEYS = {"1", "5", "6", "7"}


def part_of(key):
    return "1" if key in P1_KEYS else key


def function_evidence(x, detail):
    """Direct evidence that a written function is wrong, not merely absent."""
    if not x["compiled"]:
        return bool(FUNC_COMPILE.search(x["raw"].get("err", "")))
    if x["data"] == "unknown" or x["parts"].get("limited"):
        return True
    for key, issue in detail.get("issues", {}).items():
        if issue[0] == "conversion":
            return True
        if issue[0] == "return" and part_of(key) not in x["missing"]:
            return True
    return False


def refine_v4(x, detail, labels, drop_edge=True, func_rule=True):
    """No grade, requested level, reference label or feedback enters this function."""
    tags = set(labels)
    if drop_edge:
        tags.discard(EDGE)
    if (func_rule and x["multi"] and FUNC in tags and "1" not in x["missing"]
            and x["data"] != "absent" and not function_evidence(x, detail)):
        tags.discard(FUNC)
    return tags


# ---------------------------------------------------------------- Task 3 feedback

LABEL_SENTENCE = {
    2: ("Cách đọc hoặc in dữ liệu chưa đúng định dạng mà đề yêu cầu.",
        "Em thử so sánh từng ký tự in ra với ví dụ của đề."),
    3: ("Kết quả xử lý còn sai ở một số ca thử, logic tính toán chưa đúng hoàn toàn.",
        "Em thử mô phỏng tay một ca nhỏ và so sánh từng bước."),
    4: ("Vòng lặp có vấn đề về điều kiện dừng, chỉ số hoặc biến được cập nhật trong thân lặp.",
        "Em thử in giá trị biến lặp ở vài lượt đầu và lượt cuối."),
    5: ("Thao tác trên mảng hoặc chuỗi chưa đúng, chẳng hạn chỉ số hoặc kích thước vùng lưu trữ.",
        "Em thử theo dõi chỉ số lớn nhất được truy cập."),
    6: ("Hàm tự viết chưa trả về đúng giá trị hoặc được gọi chưa đúng cách.",
        "Em thử kiểm tra riêng hàm đó với vài giá trị nhỏ."),
    8: ("Cách giải hiện tại chưa đáp ứng đúng yêu cầu thuật toán của đề.",
        "Em thử đối chiếu lại từng bước của thuật toán với mô tả trong đề."),
    9: ("Bài có dấu hiệu gán cứng giá trị, tên tệp hoặc kích thước thay vì xử lý tổng quát.",
        "Em thử chạy với một đầu vào khác ví dụ để kiểm tra."),
    10: ("Mã còn phần dư thừa hoặc trình bày khó theo dõi.",
         "Em thử rà soát các biến không dùng và các nhánh lặp lại."),
}
# Which label each single-problem observation already speaks for.
BUG_LABEL = {"bounds": 5, "null": 5, "pointer": 5, "return": 6, "zero": 3, "overflow": 3,
             "timeout": 4, "crash": 3, "runtime": 3, "conversion": 6,
             "order": 3, "duplicate": 3, "different_values": 3, "wrong_count": 3,
             "missing_count": 2, "count_only": 2, "silent": 2, "other_output": 2, "format": 2,
             "invalid_prefix": 3, "excess_prefix": 8, "nonminimal": 8,
             "false_positive": 3, "false_negative": 3, "wrong": 3}
STATE = {"wrong": "cho kết quả sai trong ca thử", "crash": "dừng bất thường khi chạy thử",
         "time": "không kết thúc trong thời gian thử, có dấu hiệu lặp vô hạn"}
PREREQ = "P1 là câu tiên quyết nên P2–P4 không được chấm."


def compiler_excerpt(x):
    """The first compiler message, as instructors quote it, without code or library prefixes."""
    err, line = x["raw"].get("err", ""), x["raw"].get("line")
    if not err or err == "link" or not line:
        return ""
    err = re.sub(r"\s*\[-f[\w-]+\]|\s*\{aka [^}]*\}", "", err)
    err = re.sub(r"\b(?:std|__cxx11|__gnu_cxx)::", "", err).replace("';'", "dấu chấm phẩy")
    err = err.replace("'{'", "dấu mở khối").replace("'}'", "dấu đóng khối")
    text = f"Thông báo của trình biên dịch ở dòng {line}: “error: {err[:110]}”."
    return "" if leakage(text, 2) else text


def compile_v3(x, tags, level):
    parts = [compilation(x, 2)]
    quote = compiler_excerpt(x)
    if quote:
        parts.insert(0, quote)
    for tag in sorted(tags - {1}):
        if tag in LABEL_SENTENCE and tag != 6:
            parts.append(LABEL_SENTENCE[tag][0])
    if level >= 3:
        parts.append(compilation(x, 3)[len(compilation(x, 2)):].strip())
    return " ".join(p for p in parts if p)


def multi_v3(x, tags, detail, level):
    if not x["pass1"]:
        text = multi(x, tags, detail).replace("P2–P4 phụ thuộc vào kết quả đọc tệp ở P1.", "").strip()
        if 9 in tags and "tên tệp" not in text:
            text += " Phần đọc dữ liệu có dấu hiệu phụ thuộc vào tên tệp hoặc kích thước cố định."
        return f"P1 sai. {text} {PREREQ}".replace("  ", " ")
    issues = detail.get("issues", {})
    notes = {}
    for tag, text, _ in diagnosis(x):
        m = re.search(r"\bP([234])\b", text)
        if m and m[1] not in notes:
            notes[m[1]] = text
    # Instructors write "P1 đúng" once the prerequisite gate is passed (S101, S104), even when
    # a detail field differs, so the field-level remarks of v2 are not repeated here.
    sentences = ["P1 đúng."]
    for i in "234":
        state = x["parts"].get(i)
        if i in x["missing"]:
            sentences.append(f"P{i} chưa làm.")
        elif state == "ok":
            sentences.append(f"P{i} đúng.")
        elif i in issues:
            sentences.append(runtime_message("P" + i, *issues[i]))
        elif i in notes and state in ("wrong", "time", "crash"):
            sentences.append(notes[i])
        elif state in STATE:
            sentences.append(f"P{i} {STATE[state]}.")
    if 9 in tags and "tên tệp" not in " ".join(sentences):
        sentences.append("Phần đọc dữ liệu có dấu hiệu phụ thuộc vào tên tệp hoặc kích thước cố định.")
    if level >= 3:
        sentences.append("Em thử kiểm tra từng hàm trên một tệp nhỏ.")
    return " ".join(sentences)


def single_v3(x, tags, detail, level):
    text = single(x, tags, detail, level) if tags else ""
    covered = set()
    if text:
        for bug, label in BUG_LABEL.items():
            reason = (RUNTIME.get(bug) or ("", ""))[0]
            if reason and reason in text:
                covered.add(label)
        for bug, (reason, _) in RESULTS.items():
            if reason in text:
                covered.add(BUG_LABEL.get(bug, 3))
    extra = []
    for tag in sorted(tags - covered - {1, EDGE}):
        if tag in LABEL_SENTENCE:
            body, hint = LABEL_SENTENCE[tag]
            extra.append(body + (" " + hint if level >= 3 else ""))
    if not text and not extra:
        return feedback_v2(x, tags, detail, level)
    return " ".join([t for t in [text] if t] + extra[:2])


def feedback_v3(x, tags, detail, level):
    if level == 1 or x["blank"]:
        return feedback_v2(x, tags, detail, level)
    if not x["compiled"]:
        return compile_v3(x, tags, level)
    if x["multi"]:
        return multi_v3(x, tags, detail, level)
    return single_v3(x, tags, detail, level)


# ---------------------------------------------------------------- evaluation and output

def label_report(gold, pred, names):
    macro, micro = f1(gold, pred)
    per = {}
    for i, name in enumerate(names, 1):
        tp = sum(i in a and i in b for a, b in zip(gold, pred))
        g = sum(i in a for a in gold)
        p = sum(i in b for b in pred)
        per[name] = {"tp": tp, "fp": p - tp, "fn": g - tp, "f1": round(2 * tp / max(1, g + p), 4)}
    present = [i for i in range(1, len(names) + 1) if any(i in a or i in b for a, b in zip(gold, pred))]
    macro_present = sum(per[names[i - 1]]["f1"] for i in present) / max(1, len(present))
    sample_f1 = sum(1.0 if not a and not b else 2 * len(a & b) / (len(a) + len(b))
                    for a, b in zip(gold, pred)) / len(gold)
    return {"macro": round(macro, 5), "micro": round(micro, 5), "macro_present_labels": round(macro_present, 5),
            "mean_sample_f1": round(sample_f1, 5), "exact": sum(a == b for a, b in zip(gold, pred)),
            "per_label": per}


VARIANTS = {
    "v3": dict(drop_edge=False, func_rule=False),
    "v3_no_edge": dict(drop_edge=True, func_rule=False),
    "v3_func_rule": dict(drop_edge=False, func_rule=True),
    "v4": dict(drop_edge=True, func_rule=True),
}


def labels_for(result):
    return {k: {v: refine_v4(r["x"], r["detail"], r["v3"], **opt) for v, opt in VARIANTS.items()}
            for k, r in result.items()}


def main():
    sample, names = infer(SAMPLE)
    gold = {r["sample_id"]: {names.index(v) + 1 for v in r["output"]["taxonomy_error"]}
            for r in read(SAMPLE / "task2_error_taxonomy.json")["samples"]}
    s_labels = labels_for(sample)
    report = {"sample": {v: label_report([gold[k] for k in sample], [s_labels[k][v] for k in sample], names)
                         for v in VARIANTS}}
    # The original v3 file must be reproduced exactly before anything new is written.
    public, other = infer(PUBLIC)
    require(names == other, "Label definitions differ")
    p_labels = labels_for(public)
    v3_file = validate(read(RUNS / "refined/task2/predictions.json"), set(public), 2, {}, names)
    for k in public:
        require(set(v3_file[k]["taxonomy_error"]) == {names[i - 1] for i in p_labels[k]["v3"]},
                "v3 not reproduced for " + k)

    space = read(PUBLIC / "label_space.json")
    rows = {r["sample_id"]: r for r in read(PUBLIC / "task3_feedback.json")["samples"]}
    requests = read(LEVELS_FILE)
    report["levels"] = audit_levels(requests, rows, space["feedback_level"])
    levels = {r["sample_id"]: r["requested_level"] for r in requests}
    old3 = validate(read(RUNS / "refined/task3/predictions.json"), set(public), 3, {}, names)

    outputs = {2: [], 3: []}
    stats = Counter()
    for k, r in public.items():
        tags = p_labels[k]["v4"]
        labels = [names[i - 1] for i in sorted(tags)]
        text = feedback_v3(r["x"], tags, r["detail"], levels[k])
        require(text.strip(), "Empty feedback " + k)
        require(not leakage(text, levels[k]), "Level check failed for " + k + ": " + text)
        require(not (labels and text.startswith("Kết quả phù hợp")), "Contradictory praise for " + k)
        outputs[2].append({"sample_id": k, "output": {"taxonomy_error": labels}})
        outputs[3].append({"sample_id": k, "output": {"taxonomy_error": labels, "feedback": text}})
        for v in VARIANTS:
            stats["changed_vs_v3_" + v] += p_labels[k][v] != p_labels[k]["v3"]
        stats["feedback_changed"] += text != old3[k]["feedback"]
        stats["level_%d" % levels[k]] += 1
        if r["x"]["multi"] and levels[k] >= 2:
            stats["multi_with_part_status"] += bool(re.search(r"\bP[1-4] (?:đúng|sai|chưa làm)", text))
        if not r["x"]["compiled"] and levels[k] >= 2:
            stats["compile_with_message"] += "Thông báo của trình biên dịch" in text
            stats["compile_total_l2plus"] += 1
    for task, out in outputs.items():
        validate(out, set(public), task, {}, names)
        path = OUT / f"task{task}" / "predictions.json"
        write(path, out)
        validate(read(path), set(public), task, {}, names)
    # Single-change files, so each rule can be measured on its own if submission quota allows.
    for v in ("v3_no_edge", "v3_func_rule"):
        out = [{"sample_id": k, "output": {"taxonomy_error": [names[i - 1] for i in sorted(p_labels[k][v])]}}
               for k in public]
        path = OUT / "task2_ablation" / v / "predictions.json"
        write(path, out)
        validate(read(path), set(public), 2, {}, names)
    report["public"] = dict(stats)
    report["public_counts"] = {name: {v: sum(i in p_labels[k][v] for k in public) for v in ("v3", "v4")}
                               for i, name in enumerate(names, 1)}
    # Sample feedback under the requested sample levels, for manual reading next to the instructor text.
    s_rows = read(SAMPLE / "task3_feedback.json")["samples"]
    report["sample_feedback"] = [
        {"sample_id": r["sample_id"], "level": int(r["input"]["target_feedback_level"][6]),
         "labels": [names[i - 1] for i in sorted(s_labels[r["sample_id"]]["v4"])],
         "feedback": feedback_v3(sample[r["sample_id"]]["x"], s_labels[r["sample_id"]]["v4"],
                                 sample[r["sample_id"]]["detail"], int(r["input"]["target_feedback_level"][6]))}
        for r in s_rows]
    for item in report["sample_feedback"]:
        require(not leakage(item["feedback"], item["level"]), "Sample level check failed " + item["sample_id"])
    write(OUT / "report.json", report)
    for v, m in report["sample"].items():
        print(f"{v:14s} macro {m['macro']:.5f} micro {m['micro']:.5f} "
              f"macro_present {m['macro_present_labels']:.5f} sample_f1 {m['mean_sample_f1']:.5f} exact {m['exact']}/32")
    print(report["public"])
    print({n: c for n, c in report["public_counts"].items() if c["v3"] != c["v4"]})


if __name__ == "__main__":
    sys.exit(main())
