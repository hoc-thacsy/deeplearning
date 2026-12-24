"""Offline comparison with three archived baselines. No network or leaderboard writes."""

from collections import Counter
from hashlib import sha256

import numpy as np
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import f1_score

from claude.task1_v4 import score as v4
from src.contrast_archive import scored_result
from src.experiments.debate24 import outputs, checks
from src.experiments.grade24 import ARCHIVE, BEST
from src.experiments.score_ceiling import ceiling
from src.experiments.task2_v12 import loss_bound
from src.experiments.task3_v18 import inputs
from src.grading.feedback_audit import audit
from src.grading.guided_feedback import leakage
from src.grading.refined import write
from src.models.joint_llm import PRIVATE, csv_for
from src.paths import RELEASE, SAMPLE, RUNS, RESULTS_DIR
from src.probes.paired24 import OUT as PAIRED, inputs as paired_inputs, SEED, KINDS_SINGLE
from src.probes.reader24 import OUT as READERS, REPAIRED
from src.probes.ties24 import OUT as TIES
from src.probes.strategy24 import OUT as STRATEGY
from src.probes.synthetic_data_generator import NAMES, LOGIC, ALGO
from src.probes.task1_recheck import grading_inputs
from src.quickcheck import read, require, validate, grading
from src.submission_archive import digest

ROOT = RESULTS_DIR / "NOP_BAI"
EXPERIMENT = RUNS / "experiments/research24"
PORTABLE = RESULTS_DIR / "portable/research24"
ORDER = ROOT / "01_TOT_NHAT/Task2_Order24_0.3820/predictions.json"
CONTRAST = ROOT / "01_TOT_NHAT/Task3_Contrast_0.5305/predictions.json"
FOCUS = ROOT / "02_THU_NGHIEM/Task2_Focus24/predictions.json"
TRIALS = ROOT / "02_THU_NGHIEM"


def profile(row):
    edge, _ = paired_inputs(row["kind"], SEED)
    require(row["valid"] and len(edge) == len(row["correct"]), "Incomplete evaluation")
    wrong = 1 - np.array(row["correct"])
    boundary = np.array(edge)
    return [
        wrong.mean(),
        np.mean(row["width_ok"]),
        np.mean(np.array(row["length"]) == 0),
        wrong[boundary].mean(),
        wrong[~boundary].mean(),
        int(wrong[~boundary].any()),
        int(wrong[boundary].any()),
        int(wrong.all()),
    ]


def behaviour(rows):
    controls = {k: r for k, r in rows.items() if r["split"] == "control"}
    require(len(controls) == 54 and len({r["source"] for r in controls.values()}) == 54, "Bad controls")
    families = Counter(r["parent"] for r in controls.values())
    require(len(families) == 9 and set(families.values()) == {6}, "Unpaired parent")
    y = [r["label"] for r in controls.values()]
    pred = {}
    results = {}
    for mode in ("basic", "boundary", "shuffle"):
        scores = {}
        for kind in KINDS_SINGLE:
            train = [r for r in controls.values() if r["kind"] != kind]
            te = {k: r for k, r in rows.items() if r["kind"] == kind and r["valid"]}
            require(
                len(train) == 36
                and not {r["parent"] for r in train}.intersection(r["parent"] for r in te.values()),
                "Parent overlap",
            )
            x = np.array([profile(r) for r in train])
            labels = [r["label"] for r in train]
            if mode == "shuffle":
                labels = np.random.default_rng(42).permutation(labels)
            n = 3 if mode == "basic" else x.shape[1]
            clf = DecisionTreeClassifier(max_depth=4, min_samples_leaf=2, random_state=42)
            clf.fit(x[:, :n], labels)
            scores.update(
                zip(
                    te,
                    clf.predict(np.array([profile(r) for r in te.values()])[:, :n]).tolist(),
                    strict=True,
                )
            )
        guess = [scores[k] for k in controls]
        results[mode] = dict(
            macro=round(float(f1_score(y, guess, average="macro")), 6),
            correct=sum(a == b for a, b in zip(y, guess)),
            by_class={
                c: dict(
                    tp=sum(a == c and b == c for a, b in zip(y, guess)),
                    fp=sum(a != c and b == c for a, b in zip(y, guess)),
                    fn=sum(a == c and b != c for a, b in zip(y, guess)),
                )
                for c in sorted(set(y))
            },
        )
        results[mode]["name_algorithm"] = Counter(
            scores[k] for k, r in controls.items() if r["kind"] == "name" and r["label"] == "algorithm"
        )
        if mode == "boundary":
            pred = scores
    return pred, results


def pass_state(row):
    """Agreement at the same initial count on both builds, original bytes only."""
    flags = row["runs"]
    require(set(flags) == {"-O0", "-O2"}, "Need both builds")
    options = ["original_zero"] if row["kind"] == "tree" else ["original_zero", "original_size"]
    if not all(all(opt in r for opt in options) for r in flags.values()):
        return "unknown"
    if any(all(r[opt] == [True, "ok"] for r in flags.values()) for opt in options):
        return "complete"
    if any(all(r[opt][0] for r in flags.values()) for opt in options):
        return "names"
    if any(r[opt][0] for opt in options for r in flags.values()):
        return "unstable"
    return "blocked"


def reader_score(prior, state):
    if state in ("complete", "unknown"):
        return prior
    rubric = {
        key: int(key == "compilable" or (key == "io_format" and state == "names"))
        for key in prior["rubric"]
    }
    return dict(rubric=rubric, total_score=sum(rubric.values()))


def task1(records):
    old = outputs(BEST)
    base = read(ARCHIVE)["Task1_Claude_V4"]
    require(digest(BEST) == base["sha256"], "Different V4 archive")
    control = {k: pass_state(x) for k, x in records.items() if x["group"] == "control"}
    fixed = read(REPAIRED)
    require(
        len(control) == 6 and control["listB"] == "names" and pass_state(fixed["control"]) == "complete",
        "Incorrect control comparison",
    )
    sample = outputs(RUNS / "experiments/task1_v15/sample.json")
    gold = {
        r["sample_id"]: r["output"]["total_score"] for r in read(SAMPLE / "task1_grading.json")["samples"]
    }
    groups = Counter()
    changed = Counter()
    after = dict(old)
    local = {}
    for root in (SAMPLE, RELEASE):
        for k, exam, src in grading_inputs(root):
            if root == SAMPLE:
                ref = v4(exam["exam_type"] == "multi_problem", src, checks(k)[0], sample[k])[0]
                local[k] = ref["total_score"]
            if k not in records:
                continue
            record = records[k]
            require(
                record["source"] == sha256(src.encode()).hexdigest()
                and record["csv"] == digest(csv_for(exam)),
                "Stale reader",
            )
            state = pass_state(record)
            if root == SAMPLE:
                local[k] = reader_score(ref, state)["total_score"]
            else:
                groups[state] += 1
                after[k] = reader_score(old[k], state)
                if old[k] != after[k]:
                    changed[state] += 1
    require(sum(groups.values()) == 61, "Unexpected number of repeated public readers")
    before = [r["total_score"] for r in old.values()]
    trial = [after[k]["total_score"] for k in old]
    return after, dict(
        control=control,
        fixed_listB=pass_state(fixed["control"]),
        groups=groups,
        changes=changed,
        sample=grading(list(gold.values()), [local[k] for k in gold]),
        qwk_ceiling=ceiling(before, trial, base["public_score"], base["mae_total"]),
    )


def check_ties(rows):
    proofs = read(TIES)
    valid = set()
    for k, proof in proofs.items():
        r = rows[k]
        require(proof["source"] == r["source"] and proof["split"] == r["split"], "Stale comparison")
        if (
            r["valid"]
            and proof["verified"]
            and proof["n"] >= 468
            and proof["wrong"] > 0
            and proof["edits"] == 1
        ):
            valid.add(k)
    require(sum(rows[k]["split"] == "control" for k in valid) == 3, "Failed controls")
    return valid


def tags(row):
    return {NAMES.index(label) + 1 for label in row["taxonomy_error"]}


def task2(rows, ties):
    pred, study = behaviour(rows)
    controls = [k for k in ties if rows[k]["split"] == "control"]
    stats = study["boundary"]["by_class"]["algorithm"]
    eligible = stats["fp"] == 0 and all(pred.get(k) == "algorithm" for k in controls)
    order_info = read(ROOT / "03_DA_NOP/2026-12-24_Order24/manifest.json")["Task2_Order24"]
    require(
        digest(ORDER) == order_info["sha256"]
        and digest(FOCUS) == read(FOCUS.parent / "manifest.json")["sha256"],
        "Changed Task 2 baseline",
    )
    prior = outputs(ORDER)
    focus = outputs(FOCUS)
    after = dict(focus)
    counter = Counter()
    for k, item in prior.items():
        if not eligible or k not in ties or pred.get(k) != "algorithm" or tags(item) != {LOGIC}:
            continue
        require(tags(focus[k]) == tags(item), "Tied hypothesis already edited")
        after[k] = dict(taxonomy_error=[NAMES[LOGIC - 1], NAMES[ALGO - 1]])
        counter["new_algorithm"] += 1
    old = Counter(label for row in prior.values() for label in row["taxonomy_error"])
    additions = Counter()
    for k, item in after.items():
        require(tags(prior[k]) <= tags(item), "Unexpected label removal")
        additions.update(set(item["taxonomy_error"]) - set(prior[k]["taxonomy_error"]))
    summary = dict(
        study=study,
        changed_by_ties=counter["new_algorithm"],
        candidate_gate=eligible,
        additions=additions,
        before={t: old[t] for t in additions},
        paired_coverage=Counter(r["split"] for r in rows.values() if r["valid"]),
        conditional_max_gain=sum(2 * m / (10 * (old[t] + 2 * m)) for t, m in additions.items()),
        conditional_max_loss=sum(float(loss_bound(old[t], m)) for t, m in additions.items()),
    )
    return after, summary


def revise(level, item, src, trace, reader, tie):
    """Describe observed behaviour, without importing labels from the other task."""
    if level != 2:
        return item, None
    current = tags(item)
    if not src.strip() and current == {1, 10}:
        return (
            dict(
                item,
                feedback="Tệp được nộp đang trống nên chưa có chương trình để biên dịch. Không có nội dung để đánh giá cách trình bày.",
            ),
            "empty",
        )
    if trace and trace["stable"] and trace["kind"] == "name" and current == {LOGIC}:
        require(trace["source"] == sha256(src.encode()).hexdigest(), "Stale name probe")
        first = trace["result"]
        panels = (first, first.get("extra") or {})
        texts = {
            "take_equal": "Ở bước chọn tiền tố, khi gặp ký tự bằng chữ đầu của tên sau, chương trình vẫn lấy thêm ký tự đó. Tên ghép có thể dài hơn và sai thứ tự từ điển.",
            "initials": "Ở bước ghép tên, chương trình chỉ lấy chữ đầu của mỗi tên trong các ca đã thử. Kết quả sai khi một tiền tố dài hơn của tên đầu cho tên đăng nhập nhỏ hơn theo thứ tự từ điển.",
            "concat": "Ở bước ghép tên, chương trình nối nguyên hai tên trong các ca đã thử. Kết quả sai khi ghép các tiền tố ngắn hơn cho tên đăng nhập nhỏ hơn theo thứ tự từ điển.",
        }
        for key, text in texts.items():
            if key == "take_equal" and not tie:
                continue
            if all(
                p.get("n") == 120 and p["hits"].get(key) == 120 and p["hits"].get("ok", 0) < 120
                for p in panels
            ):
                return dict(item, feedback=text), key
    if reader:
        require(reader["source"] == sha256(src.encode()).hexdigest(), "Stale P1 probe")
        state = pass_state(reader)
        if (
            state == "complete"
            and current == {6}
            and "chưa kiểm tra được các trường" in item["feedback"]
            and all(
                len(build) == 12 and all(result == [True, "ok"] for result in build.values())
                for build in reader["runs"].values()
            )
        ):
            return (
                dict(
                    item,
                    feedback="Ở P1, hàm đọc trả về đúng các trường đã đối chiếu trên cả sáu tệp thử. Các phép thử này chưa đủ để xác định lỗi ở những hàm còn lại.",
                ),
                "verified_reader",
            )
        error = "P1 sai. Ở P1 khi đọc tệp, chương trình dừng bất thường trước khi trả đủ kết quả."
        if state == "unstable" and current == {3} and item["feedback"].startswith(error):
            text = "Ở P1, danh sách tên trên cùng tệp gốc khớp ở một chế độ biên dịch nhưng sai ở chế độ còn lại. P1 là điều kiện để tính điểm P2–P4."
            end = item["feedback"].partition("P2–P4 không được chấm.")
            if end[1]:
                return dict(item, feedback=text + end[2]), "unstable_reader"
    return item, None


def task3(records, ties):
    data, levels, names = inputs(RELEASE)
    require(names == NAMES, "Wrong label space")
    info = scored_result(3, CONTRAST)
    old = validate(read(CONTRAST), set(levels), 3, {}, NAMES)
    traces = read(STRATEGY / "traces.json")
    order = validate(read(ORDER), set(levels), 2, {}, NAMES)
    by_kind = Counter()
    by_reason = Counter()
    matched = 0
    result = []
    for k, item in old.items():
        kind = checks(k)[0]["kind"]
        mismatch = levels[k] == 2 and tags(order[k]) != tags(item)
        if mismatch:
            by_kind[kind] += 1
        src = (RELEASE / data[k]["code_file"]).read_text(encoding="utf-8-sig")
        row, reason = revise(levels[k], item, src, traces.get(k), records.get(k), k in ties)
        require(
            not audit(row["feedback"], levels[k], sorted(tags(row)))
            and not leakage(row["feedback"], levels[k]),
            "Feedback audit failed",
        )
        if item != row:
            require(
                levels[k] == 2 and item["taxonomy_error"] == row["taxonomy_error"] and reason,
                "Unexpected edit",
            )
            by_reason[reason] += 1
            matched += int(mismatch)
        result.append(dict(sample_id=k, output=row))
    validate(result, set(levels), 3, {}, NAMES)
    require(sum(by_kind.values()) == 28 and by_reason, "Unexpected review set")
    out = TRIALS / "Task3_Evidence24/predictions.json"
    require(not out.exists() or read(out) == result, "Existing trial differs")
    write(out, result, prediction=True)
    summary = dict(
        base="Task3_Contrast",
        base_sha256=info["sha256"],
        base_score=info["public_score"],
        sha256=digest(out),
        public_score=None,
        rows=len(old),
        changed=sum(by_reason.values()),
        by_reason=by_reason,
        level=2,
        changed_labels=0,
        automatic_flags=0,
        level2_disagreements=by_kind,
        changed_among_disagreements=matched,
    )
    write(out.parent / "manifest.json", summary)
    return summary


def run():
    require(not PRIVATE, "Public development only")
    records = read(READERS)
    pairs = read(PAIRED)
    ties = check_ties(pairs)
    public = [v for k, v in read(TIES).items() if k in ties and v["split"] == "public"]
    limits = {
        r["name"]: r["range"][1] for r in read(RELEASE / "label_space.json")["rubric"]["dimensions"]
    }
    ids = {k for k, _, _ in grading_inputs(RELEASE)}
    require(
        len(ids) == 328
        and ids == {r["sample_id"] for r in read(RELEASE / "task2_error_taxonomy.json")["samples"]},
        "Release mismatch",
    )
    first, one = task1(records)
    second, two = task2(pairs, ties)

    def pack(data, task):
        rows = [dict(sample_id=k, output=row) for k, row in data.items()]
        validate(rows, ids, task, limits, NAMES)
        return rows

    write(EXPERIMENT / "Task1_Reader24_KHONG_NOP/predictions.json", pack(first, 1), prediction=True)
    pack(second, 2)
    require(
        second == outputs(FOCUS) and not two["candidate_gate"], "New label changes require a fresh review"
    )
    two["prefix_test"] = dict(
        programs=len(public),
        distinct=len({v["source"] for v in public}),
        wrong=[v["wrong"] for v in public],
        cases=[v["n"] for v in public],
    )
    two["focus_sha256"] = digest(FOCUS)
    two["order_sha256"] = digest(ORDER)
    three = task3(records, ties)
    report = dict(task1=one, task2=two, task3=three)
    write(PORTABLE / "checks.json", report)
    print(report)


if __name__ == "__main__":
    run()
