"""Local paired comparisons for a stratified set of twelve Level 2 edits."""

from pathlib import Path
from random import Random
import argparse
from src.experiments.blind24 import parse, prompt, CONTROLS
from src.experiments.next25 import OUT, TRIALS, CONTRAST, REPORT, revise, verified, checks, outputs, TIES
from src.experiments.task3_v18 import inputs
from src.gemini_lab import NoRedirect
from src.local_review import MODELS, infer
from src.grading.refined import write
from src.models.joint_llm import PRIVATE
from src.paths import RELEASE
from src.submission_archive import digest
from src.quickcheck import read, require

GROUPS = [
    dict(
        empty_return="GCC phát hiện lệnh trả về trống trong một hàm có kết quả.",
        undeclared="Trình biên dịch không tìm thấy khai báo của một tên trong phạm vi đang xét.",
        struct_end="Thông báo đầu tiên của GCC chỉ ra thiếu dấu kết thúc định nghĩa cấu trúc.",
        shadow="Tên trong khai báo trùng tham số của hàm.",
        scope="GCC báo định nghĩa hàm không hợp lệ trong phạm vi hiện tại.",
        type="Trình biên dịch phát hiện hai kiểu dữ liệu không tương thích.",
    ),
    dict(
        equal="Đề yêu cầu ghép hai tiền tố để tên nhỏ nhất. Sai khi giữ cả chữ bằng chữ đầu tên sau.",
        initials="Đề yêu cầu ghép hai tiền tố để tên nhỏ nhất. 150 ca chỉ in hai chữ cái đầu, 80 ca sai.",
        concat="Đề yêu cầu ghép hai tiền tố để tên nhỏ nhất. 150 ca đều ghép nguyên hai tên và đều sai.",
        loop2="Đề yêu cầu ghép hai tiền tố để tên nhỏ nhất. Sai 41/536 ca. Thay một cận vòng lặp khắc phục hết các ca sai.",
        empty="Tệp nộp trống.",
        csv="Đề truyền dữ liệu cho P2 qua tham số. P2 gọi hàm đọc với tên tệp cố định. Các phát hiện khác đã được ghi nhận độc lập.",
    ),
]


def pairs():
    old = outputs(CONTRAST)
    path = TRIALS / "Task3_Ground25/predictions.json"
    after = outputs(path)
    data, levels, _ = inputs(RELEASE)
    records, probes, challenge, loops, ties = [
        read(p)
        for p in [
            OUT / "compile.json",
            OUT / "behaviour.json",
            OUT / "challenge.json",
            OUT / "loops.json",
            TIES,
        ]
    ]
    pool = {}
    for k, item in old.items():
        if levels[k] != 2 or item == after[k]:
            continue
        p = probes.get(k)
        source = (RELEASE / data[k]["code_file"]).read_text(encoding="utf-8-sig")
        category, row = revise(
            item,
            2,
            source,
            p,
            records.get(k),
            checks(k),
            loops.get(k),
            verified(p, challenge.get(k), ties.get(k)),
        )
        require(row == after[k], "Stale change")
        key = records[k]["category"] if category == "diagnostic" else category
        pool.setdefault(key, (item["feedback"], row["feedback"]))
    batches = []
    for group in GROUPS:
        values = [(k, (fact, *pool[k])) for k, fact in group.items()]
        values.extend((f"control{i}", pair) for i, pair in enumerate(CONTROLS))
        Random(25).shuffle(values)
        batches.append(values)
    return batches, digest(path)


def run(binary, folder):
    require(not PRIVATE, "Public development only")
    batches, checksum = pairs()
    summary = dict(sha256=checksum, seed=42, results={})
    for model in MODELS:
        results = []
        for items in batches:
            rounds = []
            for reverse in [False, True]:
                answer = infer(
                    binary.resolve(),
                    folder.resolve(),
                    model,
                    prompt(items, reverse),
                    NoRedirect,
                    grammar='root ::= "[" '
                    + ' "," '.join(["vote"] * len(items))
                    + ' "]"\nvote ::= ["] [ABT] ["]',
                )
                print(model, reverse, answer["text"][:110], flush=True)
                require(answer["finish"] == "stop", "Incomplete comparison")
                rounds.append(parse(items, reverse, answer["text"]))
            stable = {k: v for k, v in rounds[0].items() if rounds[1][k] == v}
            results.append(
                dict(
                    rounds=rounds,
                    controls_both=sum(stable.get(f"control{i}") == "first" for i in range(3)),
                    stable={k: v for k, v in stable.items() if not k.startswith("control")},
                )
            )
        summary["results"][model] = results
    write(REPORT / "blind.json", summary)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--binary", type=Path, required=True)
    p.add_argument("--folder", type=Path, default=Path.home() / "models")
    args = p.parse_args()
    run(args.binary, args.folder)
