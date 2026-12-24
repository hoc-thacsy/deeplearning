"""Independent offline checks, public-only proposals and immutable rollback references."""

from collections import Counter
from hashlib import sha256

from claude.task1_v4 import score as v4
from src.experiments.debate24 import checks, outputs
from src.experiments.focus24 import fixed_reader
from src.experiments.grade24 import ARCHIVE, BEST
from src.experiments.order24 import scored_order24
from src.experiments.research24 import (
    ORDER,
    FOCUS,
    CONTRAST,
    TRIALS,
    READERS,
    TIES,
    tags,
    pass_state,
    reader_score,
)
from src.experiments.score_ceiling import ceiling
from src.experiments.task2_v12 import loss_bound
from src.experiments.task3_v18 import inputs, LOCATION, ROLES
from src.contrast_archive import scored_result
from src.grading.feedback_audit import audit
from src.grading.guided_feedback import leakage
from src.grading.refined import write
from src.models.joint_llm import KINDS, PRIVATE, csv_for
from src.paths import SAMPLE, RELEASE, RESULTS_DIR, RUNS
from src.probes.behaviour25 import OUT, decision, panel
from src.probes.diagnostics25 import family
from src.probes.synthetic_data_generator import NAMES, ALGO, HARD, LOOP, LOGIC
from src.probes.task1_recheck import grading_inputs
from src.quickcheck import read, require, validate, grading
from src.submission_archive import digest

REPORT = RESULTS_DIR / "portable/next25"


def encoded(data):
    return [dict(sample_id=k, output=v) for k, v in data.items()]


def publish(trial, base, rows, info):
    path = TRIALS / trial / "predictions.json"
    require(not path.exists() or read(path) == rows, "Existing trial differs")
    write(path, rows, prediction=True)
    report = dict(
        info,
        base_sha256=digest(base),
        sha256=digest(path),
        rows=len(rows),
        public_score=None,
        generator="src.experiments.next25",
    )
    if trial == "Task2_Proof25":
        entry = read(RESULTS_DIR / "NOP_BAI/03_DA_NOP/2026-12-25_Proof25/manifest.json")[trial]
        require(report["sha256"] == entry["sha256"] and report["base_sha256"] == entry["base_sha256"],
                "Scored Proof25 differs from regenerated predictions")
        report.update(public_score=entry["public_score"], micro_f1=entry["micro_f1"])
    write(path.parent / "manifest.json", report)
    return report


def diagnostics(records):
    count = Counter()
    for k, r in records.items():
        cc = checks(k)
        require(not r["compiled"] and all(not c["compile"] for c in cc), "Not reproducible")
        count[r["split"]] += 1
        if r["split"] == "public":
            count["multi"] += r["multi"]
            count["permissive"] += r["permissive"]
            count["header"] += r["header"]
            count["multi_header"] += r["multi"] and r["header"]
            count["matched"] += all(family(c["err"]) == r["category"] for c in cc)
    return count


def controls(probes, challenge):
    result = Counter()
    parents = set()
    for k, p in probes.items():
        require(decision(p) == p["decision"], "Decision drift")
        if p["stable"]:
            require(sum(t["n"] for t in p["panels"]) == len(panel(p["kind"])), "Panel drift")
        if p["split"] == "control":
            exp = p["expected"]
            require(
                p["stable"] and p["decision"] == ("abstain" if exp == "io" else exp), "Failed control"
            )
            result[exp] += 1
            parents.add(k.rsplit("_", 1)[0])
    require(
        result == dict(algorithm=9, correct=9, edge=9, io=9) and len(parents) == 9, "Incomplete controls"
    )
    unique = Counter()
    for p in challenge.values():
        if p["group"] == "public":
            continue
        unique[p["group"]] += 1
        require((p["difference"] == 0) == (p["group"] == "algorithm"), "Decoy not rejected")
    require(unique == dict(algorithm=3, correct=3, decoy=3), "Missing independent tests")
    return dict(
        fixtures=result,
        holdout=unique,
        public=Counter(p["decision"] for p in probes.values() if p["split"] == "public"),
        disagreements_on_decoys=sorted(
            p["difference"] for p in challenge.values() if p["group"] == "decoy"
        ),
    )


def blocked(record):
    return record and pass_state(record) == "blocked"


def score(prior, reader, probe, history, penalty):
    if blocked(reader):
        return reader_score(prior, "blocked")
    if not penalty or not probe or not probe["stable"] or prior["rubric"]["logic"] != 4:
        return prior
    repeated = all(p["interior"] >= 3 for p in probe["panels"])
    genuine = all("wrong" in c.get("tests", []) and set(c["tests"]) <= {"wrong", "ok"} for c in history)
    if genuine and repeated:
        return dict(rubric=dict(prior["rubric"], logic=3), total_score=prior["total_score"] - 1)
    return prior


def task1(readers, probes):
    old = outputs(BEST)
    meta = read(ARCHIVE)["Task1_Claude_V4"]
    require(meta["sha256"] == digest(BEST), "V4 changed")
    sample = outputs(RUNS / "experiments/task1_v15/sample.json")
    gold = {
        r["sample_id"]: r["output"]["total_score"] for r in read(SAMPLE / "task1_grading.json")["samples"]
    }
    limits = {
        r["name"]: r["range"][1] for r in read(RELEASE / "label_space.json")["rubric"]["dimensions"]
    }
    results = {}
    for penalty in (False, True):
        local = {}
        trial = {}
        for split in (SAMPLE, RELEASE):
            for k, exam, src in grading_inputs(split):
                history = checks(k)
                reader = readers.get(k)
                if reader:
                    require(
                        reader["csv"] == digest(csv_for(exam))
                        and reader["source"] == sha256(src.encode()).hexdigest(),
                        "Reader drift",
                    )
                prior = (
                    old[k]
                    if split == RELEASE
                    else v4(exam["exam_type"] == "multi_problem", src, history[0], sample[k])[0]
                )
                output = score(prior, reader, probes.get(k), history, penalty)
                if split == SAMPLE:
                    local[k] = output["total_score"]
                else:
                    trial[k] = output
        name = "policy_and_logic" if penalty else "policy"
        validate(encoded(trial), set(old), 1, limits, NAMES)
        require(len(local) == len(gold) == 32 and len(old) == 328, "Split mismatch")
        result = dict(
            changed=sum(old[k] != trial[k] for k in old),
            sample=grading(list(gold.values()), [local[k] for k in gold]),
            conditional_ceiling=ceiling(
                [r["total_score"] for r in old.values()],
                [trial[k]["total_score"] for k in old],
                meta["public_score"],
                meta["mae_total"],
            ),
        )
        write(OUT / (name + ".KHONG_NOP.json"), encoded(trial))
        results[name] = result
    return results


def verified(p, c, t):
    if not p or not c or not t:
        return False
    return (
        p["kind"] == "name"
        and p["split"] == c["group"] == t["split"] == "public"
        and p["source"] == c["source"] == t["source"]
        and decision(p) == "algorithm"
        and c["difference"] == 0
        and c["wrong"] > 0
        and c["n"] >= 350
        and t["verified"]
        and t["edits"] == 1
        and t["wrong"] > 0
        and t["n"] >= 588
    )


def update(old, focus, loop, source, tie):
    changes = focus - old
    require(old <= focus and changes in (set(), {LOOP}, {HARD}), "Non-additive reference")
    if LOOP in changes:
        require(
            loop
            and loop["source"] == sha256(source.encode()).hexdigest()
            and loop["errors"] > 0
            and len(loop["passing"]) == 1
            and loop["n"] >= 500,
            "Unconfirmed loop",
        )
    if HARD in changes:
        require(fixed_reader(source), "Unconfirmed literal binding")
    if tie and old == {LOGIC}:
        changes.add(ALGO)
    return changes


def task2(probes, challenge, loops, ties):
    base = scored_order24()
    require(digest(FOCUS) == read(FOCUS.parent / "manifest.json")["sha256"], "Focus changed")
    names = {v["sample_id"] for v in read(RELEASE / "task2_error_taxonomy.json")["samples"]}
    old = validate(read(ORDER), names, 2, {}, NAMES)
    focus = validate(read(FOCUS), names, 2, {}, NAMES)
    trial = dict(old)
    before = Counter(x for item in old.values() for x in tags(item))
    additions = Counter()
    for k, exam, src in grading_inputs(RELEASE):
        edits = update(
            tags(old[k]),
            tags(focus[k]),
            loops.get(k),
            src,
            verified(probes.get(k), challenge.get(k), ties.get(k)),
        )
        if not edits:
            continue
        require(
            all(r["compile"] and r["kind"] == KINDS[exam["exam_id"]] for r in checks(k)),
            "Inconsistent compiler",
        )
        trial[k] = dict(taxonomy_error=[NAMES[i - 1] for i in sorted(tags(old[k]) | edits)])
        additions.update(edits)
    require(
        additions == {LOOP: 3, HARD: 2, ALGO: 2} and sum(trial[k] != old[k] for k in old) == 7,
        "Unexpected changes",
    )
    validate(encoded(trial), names, 2, {}, NAMES)
    info = dict(
        base="Task2_Order24",
        base_score=base["public_score"],
        changed=7,
        removed=0,
        additions={NAMES[i - 1]: dict(before=before[i], added=m) for i, m in additions.items()},
        max_loss=sum(float(loss_bound(before[i], m)) for i, m in additions.items()),
        max_gain=sum(2 * m / (10 * (before[i] + 2 * m)) for i, m in additions.items()),
        loop_errors=sorted(p["errors"] for p in loops.values()),
        extra_pairs=[
            {f: v[f] for f in ("n", "wrong", "difference")}
            for v in challenge.values()
            if v["group"] == "public"
        ],
    )
    return publish("Task2_Proof25", ORDER, encoded(trial), info)


def compilation(prior, record, history):
    """Only trusted phrases and confirmed line numbers. Do not quote code or fix-its."""
    match = LOCATION.fullmatch(prior)
    if not match or not record or not record["line"]:
        return None
    part, line, column, cause = match.groups()
    category = record["category"]
    if (int(line), int(column)) != (record["line"], record["column"]) or category in {"other", "link"}:
        return None
    if not all(
        not c["compile"] and c["line"] == int(line) and family(c["err"]) == category for c in history
    ):
        return None
    place = (
        f" khi {ROLES[record['kind']][int(part[-1])-1]} ở {part}"
        if part and record["kind"] in ROLES
        else ""
    )
    if category == "struct_end":
        cause = cause.replace(
            "thiếu dấu kết thúc sau phần định nghĩa", "thiếu dấu chấm phẩy kết thúc định nghĩa"
        ).replace("thiếu dấu kết thúc.", "thiếu dấu chấm phẩy kết thúc định nghĩa.")
    elif category == "undeclared":
        cause = "Tên được dùng ở đây chưa có khai báo trong phạm vi hiện tại."
    elif category == "empty_return" and cause.startswith("Hàm có kiểu"):
        cause = "Hàm có kiểu kết quả nhưng lệnh trả về tại đây lại thiếu giá trị."
    elif category == "shadow":
        cause = "Một tên đã có trong danh sách tham số lại được khai báo trong cùng phạm vi của hàm."
    elif category == "scope":
        cause = "Định nghĩa hàm xuất hiện bên trong một khối không cho phép định nghĩa hàm."
    elif category == "syntax" and all("primary-expression" in c["err"] for c in history):
        cause = "Biểu thức tại vị trí này thiếu toán hạng hợp lệ."
    elif not place:
        return None
    return f"Lỗi biên dịch{place} tại dòng {line}, cột {column}. {cause}"


def revise(prior, level, src, probe, diagnostic, history, loop, tie):
    labels = tags(prior)

    def new(reason, text, *additions, remove=()):
        values = (labels | set(additions)) - set(remove)
        return reason, dict(taxonomy_error=[NAMES[i - 1] for i in sorted(values)], feedback=text)

    if level == 2 and 1 in labels:
        if not src.strip() and labels == {1, 10}:
            return new("empty", "Tệp được nộp trống nên chưa có chương trình để biên dịch.", remove=(10,))
        text = compilation(prior["feedback"], diagnostic, history)
        if text and text != prior["feedback"]:
            return new("diagnostic", text)
    if (
        level == 2
        and history[0]["kind"] == "battle"
        and HARD not in labels
        and all(c["compile"] for c in history)
        and fixed_reader(src)
    ):
        return new(
            "csv",
            prior["feedback"]
            + " Trong phần cài đặt riêng của P2, lời gọi hàm đọc dùng tên tệp CSV cố định. Dữ liệu đọc lại có thể khác dữ liệu truyền vào P2.",
            HARD,
        )
    if probe and probe["stable"] and LOGIC in labels:
        if level == 2 and tie:
            return new(
                "equal",
                "Ở bước chọn tiền tố, thuật toán vẫn lấy thêm ký tự khi nó bằng chữ đầu của tên sau. Tên ghép có thể dài hơn một tiền tố hợp lệ đã đứng trước nó trong thứ tự từ điển, nên kết quả sai.",
                ALGO,
            )
        if loop and len(loop["passing"]) == 1 and loop["n"] >= 500 and loop["errors"] > 0:
            if level == 1:
                return new("loop1", prior["feedback"], LOOP)
            if level == 2 and loop["passing"] == ["upper"]:
                return new(
                    "loop2",
                    "Ở bước chọn tiền tố của tên đầu, cận trên của vòng lặp làm số ký tự được xét bị sai. Vì vậy có trường hợp tên ghép hợp lệ nhưng chưa nhỏ nhất theo thứ tự từ điển.",
                    LOOP,
                )

        def pattern(key):
            return all(v["matches"] == [key] and v["interior"] >= 3 for v in probe["panels"])

        if level == 2 and pattern("concat"):
            return new(
                "concat",
                "Ở bước tạo tên đăng nhập, thuật toán ghép nguyên hai tên trong các ca đã thử. Kết quả sai khi có cách ghép tiền tố đứng trước nó theo thứ tự từ điển.",
                ALGO,
            )
        if level == 2 and pattern("initials"):
            return new(
                "initials",
                "Ở bước tạo tên đăng nhập, thuật toán chỉ lấy chữ đầu của mỗi tên trong các ca đã thử. Kết quả sai khi một tiền tố dài hơn của tên đầu cho tên ghép nhỏ hơn theo thứ tự từ điển.",
                ALGO,
            )
        if level == 3 and pattern("sorted") and probe["decision"] == "algorithm":
            return new(
                "sorted",
                prior["feedback"] + " Thuật toán hiện ưu tiên thứ tự giá trị thay vì thứ tự xuất hiện.",
                ALGO,
            )
    return None, prior


def task3(probes, challenge, loops, ties, diagnostics_data):
    data, levels, names = inputs(RELEASE)
    ref = scored_result(3, CONTRAST)
    old = validate(read(CONTRAST), set(data), 3, {}, names)
    result = {}
    changes = Counter()
    label_edits = 0
    supported = 0
    eligible = 0
    for k, row in old.items():
        src = (RELEASE / data[k]["code_file"]).read_text(encoding="utf-8-sig")
        p = probes.get(k)
        cc = diagnostics_data.get(k)
        if cc and levels[k] == 2:
            eligible += 1
            supported += int(
                cc["category"] != "other" and all(family(h["err"]) == cc["category"] for h in checks(k))
            )
        reason, next_row = revise(
            row,
            levels[k],
            src,
            p,
            cc,
            checks(k),
            loops.get(k),
            verified(p, challenge.get(k), ties.get(k)),
        )
        require(
            not audit(next_row["feedback"], levels[k], sorted(tags(next_row)))
            and not leakage(next_row["feedback"], levels[k]),
            "Feedback guard failed",
        )
        if next_row != row:
            require(
                reason and (levels[k] != 1 or next_row["feedback"] == row["feedback"]), "Unexpected edit"
            )
            changes[reason] += 1
            label_edits += int(tags(row) != tags(next_row))
        result[k] = next_row
    require(supported >= 0.8 * eligible and eligible > 0, "Insufficient diagnostic coverage")
    validate(encoded(result), set(old), 3, {}, NAMES)
    info = dict(
        base="Task3_Contrast",
        base_score=ref["public_score"],
        changed=sum(changes.values()),
        groups=changes,
        changed_labels=label_edits,
        level2_diagnostics=eligible,
        recognized=supported,
        automatic_flags=0,
    )
    return publish("Task3_Ground25", CONTRAST, encoded(result), info)


def run():
    require(not PRIVATE, "Development only")
    records, probes, challenge, loops = [
        read(OUT / name) for name in ("compile.json", "behaviour.json", "challenge.json", "loops.json")
    ]
    for root in (RELEASE, SAMPLE):
        for k, _, src in grading_inputs(root):
            for folder in (records, probes, loops, challenge):
                if k in folder:
                    require(folder[k]["source"] == sha256(src.encode()).hexdigest(), "Stale input")
    proof = controls(probes, challenge)
    checks_compile = diagnostics(records)
    ties = read(TIES)
    one = task1(read(READERS), probes)
    two = task2(probes, challenge, loops, ties)
    three = task3(probes, challenge, loops, ties, records)
    write(
        REPORT / "summary.json",
        dict(controls=proof, compilation=checks_compile, task1=one, task2=two, task3=three),
    )
    print(one, two, three)


if __name__ == "__main__":
    run()
