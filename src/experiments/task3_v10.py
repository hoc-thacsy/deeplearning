"""Change only weak secondary loop/algorithm predictions on the submitted V9b."""
from collections import Counter
from unittest.mock import patch

from src.experiments.evaluate_v5 import fit_predict
from src.experiments.package_trials import publish
from src.experiments.task3_label_study import focused, labels
from src.experiments.task3_v9 import ROOTS, STABLE
from src.grading import refined, task2_v5
from src.grading.feedback_audit import audit
from src.grading.guided_feedback import leakage
from src.grading.v4 import LABEL_SENTENCE
from src.models.joint_llm import PRIVATE
from src.paths import LEVELS_FILE, RELEASE, RESULTS_DIR, RUNS, SAMPLE
from src.quickcheck import audit_levels, load, read, require, validate
from src.reproduce_best import feedback_level
from src.submission_archive import digest
from src.verify_submissions import BASE_1105, files_1105

OUT = RUNS / "experiments/task3_v10"
DEST = RESULTS_DIR / "NOP_BAI/02_THU_NGHIEM/Task3_V10"
THRESHOLD = .95


def predictions(root):
    with patch.multiple(refined, WORK=root/"rl", OUT=root/"refined", ROOT=root/"task2_v2"), \
            patch.object(task2_v5, "SYN", root/"v5/synthetic"):
        train = task2_v5.synthetic_rows() + task2_v5.real_rows(SAMPLE, True)
        rows = task2_v5.real_rows(RELEASE, False)
    probs = fit_predict(train, rows)
    return {r["id"]: (r["rule"], p) for r, p in zip(rows, probs, strict=True)}


def revised_text(text, level, before, after):
    if level == 1 or before == after:
        return text
    new = text
    for tag in sorted(before - after):
        sentence, hint = LABEL_SENTENCE[tag]
        # Leave a specific diagnosis alone. Only remove the matching generic sentence.
        if sentence not in new or hint in new:
            return None
        new = new.replace(sentence, "", 1)
    new = " ".join(new.split())
    if not new or (level == 3 and "Em thử" not in new):
        return None
    return None if audit(new, level, sorted(after)) or leakage(new, level) else new


def main():
    require(not PRIVATE, "Use public release only")
    _, _, space, tables, sources = load(RELEASE)
    names = space["taxonomy_error"]
    require(names == task2_v5.LABELS and len(sources) == 328, "Unexpected public release")
    audit_levels(read(LEVELS_FILE), tables[2], space["feedback_level"])
    require(len({(root/"evidence_inputs.sha256").read_bytes() for root in ROOTS}) == 1,
            "Different cached input stamps")
    t2, t3 = files_1105()[1:]
    require([digest(p) for p in (t2, t3)] == [r[3] for r in BASE_1105[1:]], "Wrong 19 December files")
    other = validate(read(t2), set(sources), 2, {}, names)
    base = validate(read(t3), set(sources), 3, {}, names)
    primary, secondary = map(predictions, ROOTS)
    require(primary.keys() == secondary.keys() == base.keys(), "Mismatched caches")
    unstable = {k for cc in ("gcc11", "gcc15")
                for k, checks in read(STABLE/(cc+"_checks.json")).items() if not all(checks)}
    counts, removed, changed_levels, outputs = Counter(), Counter(), Counter(), []
    for key, row in base.items():
        level = feedback_level(tables[2][key]["input"]["target_feedback_level"], space)
        before = labels(*primary[key], .8)
        expected = [names[t-1] for t in sorted(before)]
        require(row["taxonomy_error"] == expected, "V9b labels did not reproduce")
        after = focused(primary[key], secondary[key], THRESHOLD)
        require(after <= before and bool(after) == bool(before), "Unsafe label change")
        out = row
        if before != after:
            counts["proposals"] += 1
            drop = before - after
            text = revised_text(row["feedback"], level, before, after)
            if key in unstable:
                counts["unstable"] += 1
            elif any(names[t-1] in other[key]["taxonomy_error"] for t in drop):
                counts["corroborated"] += 1
            elif text is None:
                counts["specific_or_unsafe"] += 1
            else:
                out = dict(feedback=text, taxonomy_error=[names[t-1] for t in sorted(after)])
                changed_levels[level] += 1
                removed.update(names[t-1] for t in drop)
                counts["text_changed"] += int(text != row["feedback"])
        tags = [names.index(t)+1 for t in out["taxonomy_error"]]
        require(level != 1 or out["feedback"] == row["feedback"], "Changed Level 1 text")
        require(not audit(out["feedback"], level, tags) and not leakage(out["feedback"], level),
                "Unsafe feedback")
        outputs.append(dict(sample_id=key, output=out))
    validate(outputs, set(sources), 3, {}, names)
    path = OUT/"predictions.json"
    require(not path.exists() or read(path) == outputs, "Different V10 already exists")
    refined.write(path, outputs)
    result = dict(n=len(outputs), baseline_sha256=digest(t3), changed=sum(changed_levels.values()),
                  threshold=THRESHOLD, removed=removed, changed_by_level=changed_levels,
                  counts=counts, sha256=digest(path), public_score=None)
    refined.write(OUT/"report.json", result)
    print(result)
    if result["changed"]:
        publish(DEST, {path.name:path.read_bytes()})


if __name__ == "__main__":
    main()
