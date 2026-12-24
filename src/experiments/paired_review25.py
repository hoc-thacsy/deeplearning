"""Single-item counterbalanced comparison of Level 2 feedback. Local GGUF only."""

from argparse import ArgumentParser
from pathlib import Path
from random import Random

from src.experiments.blind25 import pairs, NoRedirect, MODELS, REPORT, PRIVATE, require, write
from src.local_review import infer_many

ADDITIONAL = {
    "control3": (
        "Kết quả đúng với toàn bộ ca kiểm thử đã chạy. Còn thiếu dữ liệu về ca biên.",
        "Bài qua các phép thử hiện có. Chưa đủ bằng chứng để kết luận cho ca biên.",
        "Bài giải sai mọi ca biên.",
    ),
    "control4": (
        "Chương trình cho ra đúng tập giá trị nhưng theo thứ tự tăng. Đề yêu cầu thứ tự xuất hiện.",
        "Thứ tự kết quả đang theo giá trị thay vì lần xuất hiện đầu tiên.",
        "Chương trình luôn bỏ sót một giá trị trong kết quả.",
    ),
    "control5": (
        "Cả hai lần thử đều dừng ở bước biên dịch vì dùng một tên chưa được khai báo.",
        "Quá trình biên dịch dừng khi gặp một tên chưa được khai báo.",
        "Bài biên dịch được, nhưng định dạng đầu ra chưa đúng.",
    ),
    "same": (
        "Chương trình kết thúc bất thường khi đọc dữ liệu.",
        "Bài dừng bất thường khi đọc dữ liệu.",
        "Bài dừng bất thường khi đọc dữ liệu.",
    ),
}


def prompt(facts, a, b):
    return (
        "Chấm một cặp phản hồi mức 2 cho sinh viên C++. Dùng dữ kiện dưới đây làm căn cứ. "
        "Ưu tiên phản hồi đúng, nêu rõ vị trí và nguyên nhân được dữ kiện hỗ trợ. "
        "Loại câu đưa code sửa, cách giải hoặc bịa thêm kết quả. "
        "Chọn A hoặc B, chọn T nếu ngang nhau, kể cả khi giống hệt nhau. Chỉ xuất một chữ cái.\n"
        f"Dữ kiện: {facts}\nA. {a}\nB. {b}\nLựa chọn"
    )


def assess(results):
    rows = {k: vals for k, vals in results.items() if not k.startswith("control") and k != "same"}
    controls = {k: v for k, v in results.items() if k.startswith("control")}
    require(
        len(rows) == 12 and len(controls) == 6 and all(len(v) == 2 for v in results.values()),
        "Missing pair",
    )
    passed = sum(v == ["old", "old"] for v in controls.values())
    stable = {k: v[0] for k, v in rows.items() if v[0] == v[1]}
    return dict(
        controls_both=passed,
        identical_both=results["same"] == ["tie", "tie"],
        stable=stable,
        votes=results,
    )


def run(binary, folder):
    require(not PRIVATE, "Development only")
    groups, checksum = pairs()
    items = dict(pair for group in groups for pair in group)
    items.update(ADDITIONAL)
    jobs = [(k, rev) for k in items for rev in (False, True)]
    Random(25).shuffle(jobs)
    prompts = []
    for k, rev in jobs:
        facts, a, b = items[k]
        prompts.append(prompt(facts, b, a) if rev else prompt(facts, a, b))
    summary = dict(sha256=checksum, seed=42, shuffle_seed=25, results={})
    for name in MODELS:
        replies = infer_many(
            binary.resolve(), folder.resolve(), name, prompts, NoRedirect, grammar="root ::= [ABT]"
        )
        votes = {k: [None, None] for k in items}
        for (k, rev), reply in zip(jobs, replies, strict=True):
            v = reply["text"]
            require(v in ("A", "B", "T") and reply["finish"] == "stop", "Invalid comparison")
            votes[k][int(rev)] = "tie" if v == "T" else ("old" if (v == "A") != rev else "new")
        record = assess(votes)
        summary["results"][name] = record
        print(name, record["controls_both"], record["identical_both"], record["stable"], flush=True)
    write(REPORT / "individual.json", summary)


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--folder", type=Path, default=Path.home() / "models")
    args = parser.parse_args()
    run(args.binary, args.folder)
