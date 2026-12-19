"""Task 3 v4: evidence-grounded feedback with graded claims and a layered audit.

Changes from Task 3 v3 (v4.py), answering the review in debai2.md:
  * P1 claims are graded by what the probes actually verified: file read, record count,
    names and order, detail fields, dependence on the initial n, limited interface.
    "P1 đúng" is only written as "P1 đúng trên các tệp thử" when every probe agrees.
  * P2–P4 are described from independent probes even when P1 blocks grading, marked as
    not graded, so an independent fault is not hidden by the prerequisite rule.
  * Unfinished parts are consistent with the labels: they carry "Lỗi logic" (task2_v5).
  * Compiler quotes drop any repair suggestion ("did you mean ...").
  * Every text passes feedback_audit; otherwise a minimal safe text for the level is used.
  * Task 3 labels = Task 2 v5 labels without "Lỗi edge case": Task 3 is scored per sample, so
    a label the instructors almost never use (0/32) costs more than it can gain there.
"""
import re

from src.grading.evidence import diagnosis
from src.grading.feedback_audit import audit, is_safe
from src.grading.guided_feedback import RESULTS, RUNTIME, compilation, feedback as feedback_v2, multi, runtime_message, single
from src.grading.v4 import LABEL_SENTENCE, STATE, PREREQ, BUG_LABEL

FIELDS = {"generals": "danh sách tướng", "battles": "danh sách trận đánh", "location": "địa điểm",
          "birth": "năm sinh", "death": "năm mất", "start": "ngày bắt đầu", "end": "ngày kết thúc",
          "nationality": "quốc tịch"}
EDGE = 7
LABELS = ["Lỗi biên dịch", "Lỗi nhập/xuất", "Lỗi logic", "Lỗi vòng lặp", "Lỗi mảng/chuỗi",
          "Lỗi hàm", "Lỗi edge case", "Lỗi thuật toán", "Lỗi hard-code", "Lỗi style"]


def compiler_quote(x):
    err, line = x["raw"].get("err", ""), x["raw"].get("line")
    if not err or err == "link" or not line:
        return ""
    err = re.split(r";?\s*did you mean", err)[0]
    err = re.sub(r"\s*\[-f[\w-]+\]|\s*\{aka [^}]*\}", "", err)
    err = re.sub(r"\b(?:std|__cxx11|__gnu_cxx)::", "", err)
    err = err.replace("';'", "dấu chấm phẩy").replace("'{'", "dấu mở khối").replace("'}'", "dấu đóng khối")
    text = f"Thông báo của trình biên dịch ở dòng {line}: “error: {err[:110]}”."
    return "" if audit(text, 2, []) else text


def p1_status(x, detail):
    """Graded statement about P1, never stronger than the evidence."""
    parts = x["parts"]
    if "1" in x["missing"] or x["data"] == "absent":
        return "P1 chưa được cài đặt nên chưa đọc được dữ liệu từ tệp."
    if x["data"] == "unknown":
        return "Bộ kiểm thử chưa gọi được P1 theo giao diện của đề nên chưa đủ bằng chứng để kết luận về P1."
    if not x["pass1"]:
        return "P1 sai. " + multi(x, set(), detail).replace("P2–P4 phụ thuộc vào kết quả đọc tệp ở P1.", "").strip()
    # pass1 uses the best run. A successful retry does not clear a runtime fault.
    runs = [parts[k] for k in "1567" if k in parts]
    issues = detail.get("issues", {})
    notes = []
    for opt in "1567":
        if opt in issues:
            notes.append(runtime_message("P1", *issues[opt]))
            break
        if parts.get(opt) in ("crash", "time"):
            notes.append(runtime_message("P1", "crash" if parts[opt] == "crash" else "timeout", None))
            break
    if any(isinstance(parts.get(a), list) and isinstance(parts.get(b), list) and parts[a] != parts[b]
           for a, b in (("1", "6"), ("5", "7"))):
        notes.append("Kết quả đọc tệp của P1 thay đổi theo giá trị ban đầu của tham số số lượng.")
    elif any(isinstance(v, list) and v[:2] != [1, 1] for v in runs):
        notes.append("P1 có ca sai số bản ghi, tên hoặc thứ tự.")
    if not notes and (not runs or any(not isinstance(v, list) for v in runs)):
        return "Chưa đủ bằng chứng để kết luận về P1."
    if parts.get("limited"):
        notes.append("Ở P1, cấu trúc dữ liệu khác khai báo của đề nên chưa kiểm tra được các trường chi tiết.")
        return " ".join(notes)
    names = sorted({n for opt in "1567" for n in detail.get("fields", {}).get(opt, [])})
    if names or any(isinstance(v, list) and v[:2] == [1, 1] and v[2] < 1.0 for v in runs):
        which = ", ".join(FIELDS.get(n, n) for n in names) or "một số trường chi tiết"
        prefix = "Ở P1," if notes else "P1 đọc đủ bản ghi, đúng tên và thứ tự, nhưng"
        notes.append(f"{prefix} {which} chưa khớp với tệp.")
    return " ".join(notes) or "P1 đúng trên các tệp thử."


def later_parts(x, detail, graded):
    issues = detail.get("issues", {})
    notes = {}
    for _, text, _ in diagnosis(x):
        m = re.search(r"\bP([234])\b", text)
        if m and m[1] not in notes:
            notes[m[1]] = text
    out = []
    for i in "234":
        state = x["parts"].get(i)
        if i in x["missing"]:
            out.append(f"P{i} chưa làm.")
        elif i in issues:
            out.append(runtime_message("P" + i, *issues[i]))
        elif state == "ok":
            out.append(f"P{i} đúng trên ca thử." if graded else f"P{i} chạy đúng trên ca thử riêng.")
        elif graded and i in notes and state in ("wrong", "time", "crash"):
            out.append(notes[i])
        elif state in STATE:
            out.append(f"P{i} {STATE[state]}.")
    return out


def multi_v4(x, tags, detail, level):
    s = [p1_status(x, detail)]
    graded = x["pass1"]
    rest = later_parts(x, detail, graded)
    if not graded:
        s.append(PREREQ)
        independent = [r for r in rest if "chưa làm" not in r and "đúng" not in r]
        if independent:
            s.append("Kiểm tra riêng (không tính điểm): " + " ".join(independent))
    else:
        s += rest
    if 9 in tags and "tên tệp" not in " ".join(s):
        s.append("Phần đọc dữ liệu có dấu hiệu phụ thuộc vào tên tệp hoặc kích thước cố định.")
    if level >= 3:
        s.append("Em thử kiểm tra từng hàm trên một tệp nhỏ.")
    return " ".join(s)


def compile_v4(x, tags, level):
    s = []
    quote = compiler_quote(x)
    if quote:
        s.append(quote)
    s.append(compilation(x, 2))
    for tag in sorted(tags - {1, 6, EDGE}):
        if tag in LABEL_SENTENCE:
            s.append(LABEL_SENTENCE[tag][0])
    if level >= 3:
        s.append(compilation(x, 3)[len(compilation(x, 2)):].strip())
    return " ".join(t for t in s if t)


def single_v4(x, tags, detail, level):
    text = single(x, tags, detail, level) if tags else ""
    covered = set()
    for bug, label in BUG_LABEL.items():
        reason = (RUNTIME.get(bug) or RESULTS.get(bug) or ("", ""))[0]
        if reason and reason in text:
            covered.add(label)
    extra = [LABEL_SENTENCE[t][0] + (" " + LABEL_SENTENCE[t][1] if level >= 3 else "")
             for t in sorted(tags - covered - {1, EDGE}) if t in LABEL_SENTENCE]
    if not text and not extra:
        return feedback_v2(x, tags, detail, level)
    return " ".join([t for t in [text] if t] + extra[:2])


def coverage(text, tags, level):
    """Mention every predicted label at L2/L3 so the text and the label set agree."""
    missing = [h[1].split()[1] for h in audit(text, level, sorted(tags)) if h[0] == "coverage"]
    for lab in missing:
        lab = int(lab)
        if lab in LABEL_SENTENCE:
            text += " " + LABEL_SENTENCE[lab][0] + (" " + LABEL_SENTENCE[lab][1] if level >= 3 else "")
    return text


SAFE = {1: ("Bài làm của em đạt các ca đã thử. Em tiếp tục phát huy nhé!",
            "Bài làm chưa đáp ứng hết yêu cầu. Em tự kiểm tra lại nhé.")}


def feedback_v4(x, tags, detail, level):
    tags = set(tags) - {EDGE}
    if level == 1 or x["blank"]:
        text = feedback_v2(x, tags, detail, level)
    elif not x["compiled"]:
        text = compile_v4(x, tags, level)
    elif x["multi"]:
        text = multi_v4(x, tags, detail, level)
    else:
        text = single_v4(x, tags, detail, level)
    if level >= 2:
        text = coverage(text, tags, level)
    if not is_safe(text, level, sorted(tags)):
        if level == 1:
            text = SAFE[1][bool(tags)]
        else:
            names = ", ".join(LABELS[t - 1].replace("Lỗi ", "") for t in sorted(tags)) or "không phát hiện lỗi"
            text = f"Bài làm còn vấn đề thuộc nhóm: {names}." if tags else "Kết quả phù hợp với yêu cầu trên các ca đã kiểm tra."
    return text
