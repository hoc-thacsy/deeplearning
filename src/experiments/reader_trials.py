"""Local controls for Tasks 1 & 3. Never give credit for an alternative reader."""

from collections import Counter

from src.experiments.score_ceiling import ceiling
from src.experiments.task1_v15_bounds import LIMITS
from src.experiments.task3_v18 import GATE, TRIAL, check_rows, inputs
from src.grading.refined import write
from src.paths import RELEASE, RUNS, SAMPLE
from src.probes import paired_boundary, reader_contract
from src.quickcheck import grading, read, require, validate
from src.submission_archive import digest
from src.verify_submissions import CURRENT, current_files

OUT = RUNS / "experiments/reader_trials"
NOTES = {
    "declaration": "Ở P1, hàm đọc tệp chỉ có phần khai báo. Khi liên kết chương trình, bộ chấm không tìm thấy phần định nghĩa của hàm.",
    "spelling": "Ở P1, bài có định nghĩa hàm đọc tệp nhưng tên hàm khác tên quy định trong đề. Vì vậy bộ chấm không gọi được hàm qua giao diện yêu cầu.",
    "linked_list": "Ở P1, hàm đọc tệp nhận một danh sách liên kết và không trả về giá trị. Kiểu tham số và kiểu kết quả đều khác giao diện đề yêu cầu.",
}


def save(task, version, records, report):
    from src.experiments.package_trials import publish

    path = OUT / version / "predictions.json"
    write(path, records, prediction=True)
    report.update(
        public_score=None, base=CURRENT[task - 1][0], base_sha256=CURRENT[task - 1][-1], sha256=digest(path)
    )
    manifest = path.with_name("manifest.json")
    write(manifest, report)
    publish(TRIAL / version, {"predictions.json": path.read_bytes(), "manifest.json": manifest.read_bytes()})
    print(version, report)


def gate_state(record):
    runs = record["runs"]
    require(set(runs) == {"-O0", "-O2"}, "Missing optimization flag")
    if not any(runs.values()):
        return "unavailable"
    if not all(runs.values()):
        return "mixed"
    ok = [state == "ok" for run in runs.values() for _, state in run.values()]
    if all(ok):
        return "full"
    if not any(ok):
        return "no_full_match"
    return (
        "depends_on_count"
        if all((s == "ok") == key.endswith("_size") for run in runs.values() for key, (_, s) in run.items())
        else "mixed"
    )


def note(record, level, tags, old):
    if level != 2 or tags not in ({6}, {6, 10}) or GATE not in old:
        return
    if record["group"] != "public_blocked" or gate_state(record) != "unavailable":
        return
    reason = record.get("issue")
    if reason not in NOTES or (reason == "spelling" and not record.get("counterfactual")):
        return
    suffix = ""
    if 10 in tags:
        # Preserve the existing style observation and omit the unrelated return claim.
        suffix = " Mã còn phần dư thừa hoặc trình bày khó theo dõi."
        if not old.endswith(suffix):
            return
    return NOTES[reason] + " " + GATE + suffix


def task3(probes):
    path = current_files()[2]
    require(digest(path) == CURRENT[2][-1], "Wrong Task 3 baseline")
    samples, levels, names = inputs(RELEASE)
    base = validate(read(path), set(samples), 3, {}, names)
    records = []
    reasons = Counter()
    for k, row in base.items():
        tags = {names.index(t) + 1 for t in row["taxonomy_error"]}
        new = note(probes[k], levels[k], tags, row["feedback"]) if k in probes else None
        if new:
            reasons[probes[k]["issue"]] += 1
        records.append(dict(sample_id=k, output=dict(row, feedback=new) if new else row))
    after = validate(records, set(samples), 3, {}, names)
    changed = check_rows(base, after, levels, names)
    require(changed and len(changed) == sum(reasons.values()), "Unexpected wording changes")
    save(
        3,
        "Task3_V19",
        records,
        dict(
            rows=len(after),
            changed_level2=len(changed),
            issues=reasons,
            changed_taxonomy=0,
            controls=sum(r["group"] == "mutant" for r in probes.values()),
        ),
    )


def task1(probes, boundary, zero):
    path = current_files()[0]
    require(digest(path) == CURRENT[0][-1], "Wrong Task 1 baseline")
    public = {r["sample_id"] for r in read(RELEASE / "task1_grading.json")["samples"]}
    base = validate(read(path), public, 1, LIMITS, [])
    blocked = {k for k, p in probes.items() if p["group"] == "public_blocked"}
    require(all(base[k]["total_score"] <= 1 for k in blocked), "Review prerequisite policy")
    counts = Counter()
    dependent = set()
    for k, p in probes.items():
        if k in public:
            state = gate_state(p)
            counts[p["group"] + "_" + state] += 1
            if state == "depends_on_count":
                dependent.add(k)
    scores = [r["total_score"] for r in base.values()]

    def upper(changed, delta):
        new = [max(1, v - delta) if k in changed else v for k, v in zip(base, scores, strict=True)]
        return ceiling(scores, new, 0.9180, 0.8323)

    arm = {k for k, r in boundary.items() if k in public and r["kind"] == "arm"}
    summary = {kind: Counter() for kind in ("arm", "name", "uniq")}
    for k, r in boundary.items():
        if k in public:
            states = {v for tests in r["runs"].values() for vals in tests.values() for v in vals}
            summary[r["kind"]]["strict_match" if states == {"ok"} else "check"] += 1
    require(
        arm and zero.keys() == {k for k, r in boundary.items() if k in public and r["kind"] == "uniq"},
        "Incomplete public probes",
    )
    samples = read(SAMPLE / "task1_grading.json")["samples"]
    gold = {r["sample_id"]: r["output"]["total_score"] for r in samples}
    pred = {
        r["sample_id"]: r["output"]["total_score"] for r in read(RUNS / "experiments/task1_v15/sample.json")
    }
    errors = {k: (v - pred[k]) ** 2 for k, v in gold.items()}
    sample_blocked = {k for k, p in probes.items() if p["group"] == "sample_blocked"}
    sample = grading(list(gold.values()), [pred[k] for k in gold])
    sample.update(
        sse=sum(errors.values()),
        blocked_n=len(sample_blocked),
        blocked_sse=sum(errors[k] for k in sample_blocked),
    )
    # High-confidence zero omission is evidence of a corner case, not a measured grade.
    records = []
    changed = set()
    for k, row in base.items():
        if zero.get(k) == "zero_only" and row["rubric"]["edge_case"] == 2:
            changed.add(k)
            row = dict(rubric=dict(row["rubric"], edge_case=1), total_score=row["total_score"] - 1)
        records.append(dict(sample_id=k, output=row))
    require(changed and not changed.intersection(blocked), "Unexpected trial scope")
    validate(records, public, 1, LIMITS, [])
    report = dict(
        rows=len(base),
        changed=len(changed),
        sample=sample,
        public_p1=counts,
        public_boundary=summary,
        public_zero=Counter(zero.values()),
        qwk_upper_approx=upper(changed, 1),
        count_sensitivity_upper_approx={str(n): upper(dependent, n) for n in (1, 2, 3)},
        recommendation="hold",
    )
    save(1, "Task1_V18", records, report)


if __name__ == "__main__":
    data = reader_contract.collect()
    task1(data, paired_boundary.collect(), paired_boundary.confirm_zero())
    task3(data)
