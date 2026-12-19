"""Read-only, aggregate audit of Level 2 opportunities against the pinned V6 artifact."""
from collections import Counter, defaultdict

from src.paths import RESULTS_DIR
from src.grading.guided_feedback import RESULTS
from src.grading.improve_task13 import load_rows
from src.probes.probe_task1_v4 import OUT, jobs
from src.quickcheck import read, require, validate
from src.grading.refined import PUBLIC
from src.submission_archive import EXPECTED, V6_PATH, digest
from src.tasks.task3_v6 import render
from src.grading.v4 import LABEL_SENTENCE


def prefix_candidates(checks, text):
    """Count missing explicit phrases, not semantic mistakes or independent examples."""
    counts = Counter(bug for bug, _ in checks)
    return {bug for bug in ("invalid_prefix", "nonminimal", "excess_prefix")
            if counts[bug] >= 2 and RESULTS[bug][0] not in text}


def main():
    require(digest(RESULTS_DIR / V6_PATH) == EXPECTED[2], "Expected Task 3 V6")
    rows, names, _ = load_rows(PUBLIC)
    items = read(PUBLIC / "task3_feedback.json")["samples"]
    levels = {r["sample_id"]: int(r["input"]["target_feedback_level"][6]) for r in items}
    require(len(items) == len(levels) == 328 and levels.keys() == rows.keys(), "Public IDs")
    saved = validate(read(RESULTS_DIR / V6_PATH), set(rows), 3, {}, names)
    groups = Counter()
    generic = Counter()
    repeated = Counter()
    missed = 0
    for key, r in rows.items():
        if levels[key] != 2:
            continue
        x = r["x"]
        tags = {names.index(t) + 1 for t in saved[key]["taxonomy_error"]}
        text = saved[key]["feedback"]
        require(render(r, tags, 2)[1] == text, "V6 replay mismatch")
        kind = x["kind"] if x["compiled"] else "compiler"
        groups[kind] += 1
        if any(sentence in text for sentence, _ in LABEL_SENTENCE.values()):
            generic[kind] += 1
        if kind == "name":
            missing = prefix_candidates(r["detail"].get("checks", []), text)
            repeated.update(sorted(missing))
            missed += bool(missing)
    print("Level 2:", sum(groups.values()), dict(sorted(groups.items())))
    print("Contains LABEL_SENTENCE:", dict(sorted(generic.items())))
    print("Repeated prefix observations without exact phrase:", missed, dict(repeated))

    parts = defaultdict(Counter)
    for key, part, _, expected, cache in jobs(PUBLIC, rows):
        if levels[key] != 2 or rows[key]["x"]["parts"].get(part) is not None:
            continue
        rec = read(OUT / (cache + ".json"))
        require(rec["key"] == cache and rec["part"] == part, "Stale probe")
        checks = rec["checks"]
        if checks == ["unsupported"]:
            status = "unsupported"
        else:
            require(len(checks) == len(expected) and set(checks) <= {"ok", "wrong", "crash", "timeout"},
                    "Invalid checks")
            status = "passed_all" if set(checks) == {"ok"} else "failed_some"
        parts[status][key] += 1
    measured = parts["passed_all"] + parts["failed_some"]
    print("Newly measured functions:", sum(measured.values()), "in programs:", len(measured))
    print("By function:", {s: sum(c.values()) for s, c in sorted(parts.items())})


if __name__ == "__main__":
    main()
