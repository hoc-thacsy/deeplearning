"""Layered compliance and consistency audit for Task 3 feedback.

A single regex cannot prove a text is pedagogically safe, so several independent checks are
combined and every hit is reported with its reason:
  code      C++ syntax or code fragments (operators, braces, statements, includes, std::)
  fix       concrete repair instructions (L1/L2 forbid them; L3 may hint, never give a solution)
  compiler  compiler text that carries a repair (did you mean, suggested alternative, fix-it)
  location  L1 must not locate the error (line, part, function, variable...)
  cause     L1 must not name a specific cause
  praise    praise or "correct" claims while labels say there are errors
  coverage  at L2/L3, a predicted label that the text never mentions
  grounding numbers in the text (lines, inputs) that are absent from the evidence
The optional LLM judge (judge_llm) is a reference measurement, never the deciding check.
"""
import re

CODE = re.compile(r"`|~~~|#include|std::|<<|>>|->|::|(?<![Cc])\+\+|(?<![\w-])--(?![\w-])|==|!=|<=|>=|&&|\|\||[{};]"
                  r"|\b(?:if|for|while|switch|return|cout|cin|int|void|string|vector)\s*[\(<\[]"
                  r"|\b\w+\s*\[[^\]]*\]\s*=|\b\w+\s*\([^)]*\)\s*;")
FIX = re.compile(r"\b(?:hãy|em nên|bạn nên|nên (?:thay|dùng|sửa|đổi|bỏ|thêm|viết|khai báo|kiểm tra|chú ý)|em cần|cần phải|cần sửa|cách sửa|sửa thành|sửa lại|đổi thành|đổi lại|thay bằng"
                 r"|thay đổi thành|bỏ (?:chữ|dòng|lệnh)|thêm (?:dòng|lệnh|dấu|biến)|viết lại|chỉ cần)\b", re.I)
HINT = re.compile(r"\bem (?:có thể )?thử (?!tự kiểm tra|kiểm tra lại)|\bem (?:kiểm tra|đối chiếu|theo dõi) (?!lại)", re.I)
COMPILER_FIX = re.compile(r"did you mean|suggested alternative|note: |fix-it|candidate", re.I)
LOCATION = re.compile(r"\b(?:dòng|P[1-4]|câu \d|hàm|biến|mảng|chuỗi|vòng lặp|con trỏ|tệp|chỉ số)\b|\d", re.I)
CAUSE = re.compile(r"\b(?:vì|do|bởi|nguyên nhân|vượt|tràn|thiếu|sai ở|không trả|lặp vô hạn|biên dịch)\b", re.I)
PRAISE = re.compile(r"\b(?:tốt|đạt các ca|phù hợp với yêu cầu|phát huy|chính xác)\b", re.I)
ALL_OK = re.compile(r"^(?:P[1-4] đúng[^.]*\.\s*)+$")
MENTION = {
    1: r"biên dịch|tệp được nộp|chú thích",
    2: r"định dạng|in |xuất|đọc|đầu ra|khoảng trắng|chữ hoa|chữ thường|định dạng",
    3: r"sai|chưa đúng|chưa khớp|khác kết quả|không khớp|logic|chưa làm|chưa hoàn thiện|tiên quyết|dừng bất thường|không kết thúc",
    4: r"vòng lặp|lặp|dừng|không kết thúc|chỉ số|lượt",
    5: r"mảng|chuỗi|chỉ số|vùng nhớ|vùng lưu trữ|giới hạn|con trỏ|địa chỉ",
    6: r"hàm|trả về|chuyển|gọi",
    7: r"biên|giới hạn|trường hợp",
    8: r"thuật toán|cách giải|lũy thừa|nhỏ nhất|tối ưu|tiền tố|kết quả",
    9: r"cố định|gán cứng|tên tệp|kích thước|giá trị cụ thể",
    10: r"dư thừa|trình bày|chú thích|rườm rà|biến không dùng",
}


def audit(text, level, labels, evidence_numbers=None):
    """Return a list of (check, detail). Empty list means no issue found by these checks."""
    hits = []
    if level <= 2:
        m = CODE.search(text)
        if m:
            hits.append(("code", m.group(0)))
        m = FIX.search(text) or HINT.search(text)
        if m:
            hits.append(("fix", m.group(0)))
        m = COMPILER_FIX.search(text)
        if m:
            hits.append(("compiler", m.group(0)))
    if level == 1:
        m = LOCATION.search(text)
        if m:
            hits.append(("location", m.group(0)))
        m = CAUSE.search(text)
        if m:
            hits.append(("cause", m.group(0)))
    if level == 3:
        if FIX.search(text) and CODE.search(text):
            hits.append(("solution", "repair instruction together with code"))
    if labels:
        if PRAISE.search(text) and not re.search(r"chưa|còn|vẫn", text):
            hits.append(("praise", "praise despite predicted errors"))
        if ALL_OK.match(text.strip()):
            hits.append(("praise", "every part reported correct despite labels"))
    elif level >= 2 and re.search(r"\bsai\b|chưa làm|không biên dịch|dừng bất thường", text):
        hits.append(("consistency", "errors described but no label predicted"))
    if level >= 2:
        for lab in labels:
            if lab in MENTION and not re.search(MENTION[lab], text, re.I):
                hits.append(("coverage", f"label {lab} not mentioned"))
    if evidence_numbers is not None:
        for num in re.findall(r"\b\d+\b", text):
            if num not in evidence_numbers and not re.fullmatch(r"[1-4]", num):
                hits.append(("grounding", num))
    return hits


SEVERE = {"code", "fix", "compiler", "location", "cause", "solution", "praise", "consistency"}


def is_safe(text, level, labels, evidence_numbers=None):
    return not any(h[0] in SEVERE for h in audit(text, level, labels, evidence_numbers))


JUDGE_PROMPT = (
    "Bạn là người kiểm tra mức độ phản hồi cho sinh viên lập trình. Định nghĩa mức:\n"
    "Level 1: chỉ báo có vấn đề hoặc khen, KHÔNG nêu vị trí, KHÔNG nêu nguyên nhân, KHÔNG đưa code.\n"
    "Level 2: chỉ ra lỗi ở đâu và nguyên nhân, KHÔNG đưa cách sửa cụ thể, KHÔNG đưa code.\n"
    "Level 3: chẩn đoán và gợi ý hướng sửa, KHÔNG đưa lời giải hoàn chỉnh.\n"
    "Phản hồi cần kiểm tra (mức yêu cầu: Level {level}):\n\"{text}\"\n"
    "Trả JSON: violation (true nếu vi phạm mức yêu cầu), reason (ngắn).")


def judge_llm(text, level, port=11434, model="mistral:latest"):
    import json
    import urllib.request
    schema = {"type": "object", "properties": {"violation": {"type": "boolean"}, "reason": {"type": "string"}},
              "required": ["violation", "reason"]}
    payload = {"model": model, "prompt": JUDGE_PROMPT.format(level=level, text=text), "format": schema,
               "stream": False, "options": {"temperature": 0, "seed": 42, "num_predict": 120}}
    req = urllib.request.Request(f"http://127.0.0.1:{port}/api/generate", json.dumps(payload).encode(),
                                 {"Content-Type": "application/json"})
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req, timeout=600) as r:
        return json.loads(json.load(r)["response"])
