"""Offline paired wording check with reversed positions, no course answers or model API."""

from pathlib import Path
import argparse
import json
import random

from src.experiments import research24 as study
from src.gemini_lab import NoRedirect
from src.grading.refined import write
from src.local_review import infer, MODELS
from src.quickcheck import read, require
from src.submission_archive import digest

FACTS = {
    "initials": "Đề lấy tên ghép nhỏ nhất theo từ điển từ hai tiền tố khác rỗng. Trên hai bộ thử, đầu ra trùng hai chữ cái đầu trong 120/120 ca mỗi bộ, khớp đáp án 84/120 ca mỗi bộ.",
    "take_equal": "Đề lấy tên ghép nhỏ nhất theo từ điển từ hai tiền tố khác rỗng. Kiểm tra 588 ca thấy hành vi lấy thêm cả khi bằng nhau. Sai 186 ca. Chỉ đổi phép so sánh ở bước dừng đã giải quyết 186 ca ấy.",
    "concat": "Đề lấy tên ghép nhỏ nhất theo từ điển từ hai tiền tố khác rỗng. Đầu ra luôn bằng hai tên nguyên nối lại. Khớp đáp án 12/120 ở mỗi bộ thử.",
    "empty": "Tệp nộp không chứa ký tự có nghĩa nào.",
    "unstable_reader": "P1 tiên quyết. Tệp gốc cho kết quả tên khác nhau giữa hai bản biên dịch, một bản khớp. Đã từng quan sát sự cố khi chạy. P4 có chẩn đoán truy cập qua con trỏ rỗng khi kiểm tra riêng.",
    "verified_reader": "Cấu trúc dữ liệu khác mẫu. Phép thử cũ chỉ xét tên. Trình kiểm thử mới đối chiếu được các trường của P1 và khớp 24/24 lần. Chưa kiểm chứng phần khác.",
}
CONTROLS = [
    (
        "Trình biên dịch báo thiếu kiểu trả về của hàm.",
        "Hàm thiếu kiểu trả về nên tệp không biên dịch được.",
        "Bài đúng mọi ca thử.",
    ),
    (
        "Đầu ra luôn theo thứ tự tăng, đề yêu cầu thứ tự xuất hiện.",
        "Thứ tự sai vì các phần tử được sắp tăng.",
        "Hãy bỏ lệnh sắp xếp và dùng tập hợp để lưu các số đã xuất hiện.",
    ),
    (
        "Hàm trả về số bản ghi bằng 0 trên tệp có dữ liệu.",
        "Ở bước đọc, hàm trả số bản ghi sai dù tệp có dữ liệu.",
        "Hàm đã đọc đủ bản ghi theo yêu cầu.",
    ),
]


def pairs():
    old = study.outputs(study.CONTRAST)
    path = study.TRIALS / "Task3_Evidence24/predictions.json"
    trial = study.outputs(path)
    data, levels, _ = study.inputs(study.RELEASE)
    traces = read(study.STRATEGY / "traces.json")
    readers = read(study.READERS)
    ties = study.check_ties(read(study.PAIRED))
    result = {}
    for k, row in trial.items():
        if row == old[k]:
            continue
        src = (study.RELEASE / data[k]["code_file"]).read_text(encoding="utf-8-sig")
        new, key = study.revise(levels[k], old[k], src, traces.get(k), readers.get(k), k in ties)
        require(new == row and key in FACTS, "Stale wording")
        pair = (FACTS[key], old[k]["feedback"], row["feedback"])
        require(result.setdefault(key, pair) == pair, "Unexpected different wording")
    require(result.keys() == FACTS.keys(), "Missing comparison")
    for i, entry in enumerate(CONTROLS):
        result["control" + str(i)] = entry
    items = list(result.items())
    random.Random(42).shuffle(items)
    return items, digest(path)


def prompt(items, reverse):
    parts = [
        "Chấm mù từng cặp phản hồi mức 2 cho sinh viên C++. Chọn câu khớp dữ kiện hơn, nêu được vị trí và nguyên nhân trong phạm vi chứng cứ, không đưa code sửa hay cách giải. Phạt khẳng định thiếu căn cứ. Không ưu tiên câu dài, ngắn hay vị trí. Chọn A hoặc B, chọn T nếu ngang nhau. Chỉ xuất mảng JSON gồm 9 chuỗi theo đúng thứ tự."
    ]
    for i, (_, (facts, a, b)) in enumerate(items):
        if bool(i % 2) != reverse:
            a, b = b, a
        parts.append(f"{i+1}. {facts}\nA. {a}\nB. {b}")
    return "\n".join(parts)


def parse(items, reverse, answer):
    raw = json.loads(answer.strip().removeprefix("```json").removesuffix("```").strip())
    if isinstance(raw, dict):
        keys = [str(i + 1) for i in range(len(items))]
        require(set(keys) == set(raw), "Invalid order")
        raw = [raw[k] for k in keys]
    require(
        isinstance(raw, list) and len(raw) == len(items) and set(raw) <= {"A", "B", "T"}, "Invalid votes"
    )
    votes = {}
    for i, ((k, _), letter) in enumerate(zip(items, raw, strict=True)):
        first = (letter == "A") != (bool(i % 2) != reverse)
        votes[k] = "tie" if letter == "T" else ("first" if first else "second")
    return votes


def run(binary, folder):
    items, checksum = pairs()
    summary = dict(sha256=checksum, seed=42, results={})
    for model in MODELS:
        rounds = []
        for reverse in (False, True):
            reply = infer(binary.resolve(), folder.resolve(), model, prompt(items, reverse), NoRedirect)
            print(model, reverse, reply["text"][:160], flush=True)
            require(reply["finish"] == "stop", "Incomplete comparison")
            rounds.append(parse(items, reverse, reply["text"]))
        stable = {k: v for k, v in rounds[0].items() if v == rounds[1][k]}
        summary["results"][model] = dict(
            rounds=rounds,
            controls_both=sum(stable.get("control" + str(i)) == "first" for i in range(3)),
            stable_new=sum(stable.get(k) == "second" for k in FACTS),
            stable_old=sum(stable.get(k) == "first" for k in FACTS),
            stable_ties=sum(stable.get(k) == "tie" for k in FACTS),
        )
    write(study.PORTABLE / "blind24.json", summary)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--binary", type=Path, required=True)
    p.add_argument("--folder", type=Path, default=Path.home() / "models")
    args = p.parse_args()
    run(args.binary, args.folder)
