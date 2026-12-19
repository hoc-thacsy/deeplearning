"""Compare two archived Task 3 files offline. No predictions or uploads are produced."""
from collections import Counter
from hashlib import sha256
from unicodedata import normalize

from src.paths import LEVELS_FILE, RUNS
from src.grading.feedback_audit import audit
from src.grading.guided_feedback import leakage
from src.models.joint_llm import PUBLIC
from src.quickcheck import audit_levels, read, require, validate
from src.submission_archive import historical
from src.grading.refined import write


def changes(old, new):
    labels = set(old["taxonomy_error"]) != set(new["taxonomy_error"])
    text = old["feedback"] != new["feedback"]
    return {(False, False): "unchanged", (True, False): "labels_only",
            (False, True): "text_only", (True, True): "both"}[labels, text]


def f1_drop_bound(before, after, label_count):
    """Upper bound only for a hypothetical mean per-sample label F1.

    Count possible overlaps with retained, removed and outside labels. This
    needs no reference labels and makes no claim about the official metric.
    """
    require(0 <= after <= before <= label_count, "Expected nested label sets")

    def f1(predicted, actual, hits):
        return 2 * hits / (predicted + actual) if predicted + actual else 1.0

    return max(f1(before, i+j+k, i+j) - f1(after, i+j+k, i)
               for i in range(after+1) for j in range(before-after+1)
               for k in range(label_count-before+1))


def inspect_file(path, expected, levels, names):
    path = historical(path)
    digest = sha256(path.read_bytes()).hexdigest()
    require(digest == expected, f"Archived SHA-256 mismatch: {path}")
    rows = validate(read(path), set(levels), 3, {}, names)
    require(list(rows) == list(levels), "Order differs from public input")
    counts, flags = Counter(), Counter()
    for k, row in rows.items():
        text = row["feedback"]
        labels = [names.index(n)+1 for n in row["taxonomy_error"]]
        flags.update(h for h, _ in audit(text, levels[k], labels))
        if leakage(text, levels[k]):
            flags["leakage"] += 1
        if normalize("NFC", text) != text or "\ufffd" in text:
            flags["encoding"] += 1
        counts["labels"] += len(labels)
        counts["empty_labels"] += not labels
        counts["under_50_chars"] += len(text) < 50
        counts["under_50_empty_labels"] += len(text) < 50 and not labels
    return rows, dict(sha256=digest, n=len(rows), counts=counts, flags=flags)


def main():
    data = read(PUBLIC / "task3_feedback.json")
    inputs = {r["sample_id"]: r for r in data["samples"]}
    require(len(inputs) == data["n_samples"] == len(data["samples"]), "Input IDs mismatch")
    space = read(PUBLIC / "label_space.json")
    names = space["taxonomy_error"]
    requests = read(LEVELS_FILE)
    audit_levels(requests, inputs, space["feedback_level"])
    requested = {r["sample_id"]: r["requested_level"] for r in requests}
    levels = {k: requested[k] for k in inputs}
    old, v4 = inspect_file(RUNS / "v5/task3/predictions.json",
                           read(RUNS / "v5/public_summary.json")["stats"]["sha256_task3"], levels, names)
    new, v5 = inspect_file(RUNS / "task13/task3/predictions.json",
                           read(RUNS / "task13/report.json")["sha256"]["task3"], levels, names)
    by_level = {level: Counter() for level in sorted(set(levels.values()))}
    removed, sizes, transitions = Counter(), Counter(), Counter()
    for k, level in levels.items():
        before, after = old[k], new[k]
        by_level[level][changes(before, after)] += 1
        a, b = set(before["taxonomy_error"]), set(after["taxonomy_error"])
        require(b <= a, "V5 has unexpected new labels")
        removed.update(sorted(a-b))
        sizes[len(a), len(b)] += 1
        if level == 1 and not a and not b:
            transitions[before["feedback"], after["feedback"]] += 1
    bound = sum(count * f1_drop_bound(a, b, len(names)) for (a, b), count in sizes.items())
    report = dict(v4=v4, v5=v5, by_level=by_level, removed=removed,
                  level1_both_empty=sum(transitions.values()),
                  level1_largest_empty_template_change=max(
                      (n for (u, v), n in transitions.items() if u != v), default=0),
                  hypothetical_mean_label_f1_max_drop=round(bound/len(levels), 6))
    write(RUNS / "task13/task3_drop.json", report)
    print(report)


if __name__ == "__main__":
    main()
