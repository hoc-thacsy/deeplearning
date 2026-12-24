"""Isolated Task 3 wording trial for verified positive Level 1 responses."""

from collections import Counter
from hashlib import sha256

from src.contrast_archive import MANIFEST, scored_result
from src.experiments.task3_v18 import inputs
from src.grading.feedback_audit import audit
from src.grading.guided_feedback import leakage
from src.grading.refined import write
from src.models.joint_llm import PRIVATE
from src.paths import RELEASE, RESULTS_DIR, RUNS, SAMPLE
from src.probes.strategy24 import OUT
from src.probes.synthetic_data_generator import NAMES
from src.quickcheck import read, require, validate
from src.submission_archive import digest

DEST = RESULTS_DIR / "NOP_BAI/02_THU_NGHIEM/Task3_Brief24"
OLD = "Bài làm của em đạt các ca đã thử. Em tiếp tục phát huy nhé!"
NEW = "Tốt. Bài làm đạt các ca đã thử."


def passes(level, trace, checks):
    if level != 1 or not trace or not trace["stable"] or len(checks) != 2:
        return False
    r = trace["result"]
    return (
        r["n"] > 0
        and r["hits"].get("ok") == r["n"]
        and all(
            run["kind"] == trace["kind"] and run["compile"] and set(run["tests"]) == {"ok"}
            for run in checks
        )
    )


def eligible(root, traces):
    rows, levels, _ = inputs(root)
    for k, row in rows.items():
        if levels[k] != 1 or k not in traces:
            continue
        checks = [read(cache / "rl/tests" / (k + ".json")) for cache in (RUNS, RUNS / "experiments/gcc11")]
        if passes(levels[k], traces[k], checks):
            code = (root / row["code_file"]).read_text(encoding="utf-8-sig")
            require(sha256(code.encode()).hexdigest() == traces[k]["source"], "Stale tests")
            yield k


def revise(current, verified):
    if verified and current["feedback"] == OLD and not current["taxonomy_error"]:
        return dict(current, feedback=NEW)
    return current


def run():
    require(not PRIVATE, "Public only")
    path = RESULTS_DIR / read(MANIFEST)["Task3_Contrast"]["file"]
    info = scored_result(3, path)
    traces = read(OUT / "traces.json")
    _, levels, names = inputs(RELEASE)
    require(names == NAMES, "Wrong label space")
    old = validate(read(path), set(levels), 3, {}, NAMES)
    sample = list(eligible(SAMPLE, traces))
    teacher = {
        r["sample_id"]: r["output"]["feedback"] for r in read(SAMPLE / "task3_feedback.json")["samples"]
    }
    supported = sum(teacher[k].strip().casefold() == "tốt." for k in sample)
    allowed = set(eligible(RELEASE, traces))
    result = []
    changes = Counter()
    for k, prior in old.items():
        row = revise(prior, k in allowed)
        tags = [NAMES.index(t) + 1 for t in row["taxonomy_error"]]
        require(
            not audit(row["feedback"], levels[k], tags) and not leakage(row["feedback"], levels[k]),
            "Feedback audit failed",
        )
        if prior != row:
            require(
                levels[k] == 1 and prior["taxonomy_error"] == row["taxonomy_error"] == [],
                "Unexpected change",
            )
            changes[traces[k]["kind"]] += 1
        result.append(dict(sample_id=k, output=row))
    validate(result, set(old), 3, {}, NAMES)
    require(changes, "No eligible texts")
    out = DEST / "predictions.json"
    require(not out.exists() or read(out) == result, "Existing trial differs")
    write(out, result, prediction=True)
    report = dict(
        base="Task3_Contrast",
        base_sha256=info["sha256"],
        base_score=info["public_score"],
        sha256=digest(out),
        public_score=None,
        rows=len(old),
        changed=sum(changes.values()),
        by_kind=changes,
        level=1,
        changed_labels=0,
        reference_cases=len(sample),
        short_praise=supported,
        old=OLD,
        new=NEW,
        automatic_flags=0,
    )
    write(DEST / "manifest.json", report)
    print(report)


if __name__ == "__main__":
    run()
