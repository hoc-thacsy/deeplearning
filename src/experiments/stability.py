"""Keep only edits which agree in two independently generated public runs."""
from argparse import ArgumentParser
from pathlib import Path

from src.grading.feedback_audit import audit
from src.grading.guided_feedback import leakage
from src.grading.refined import write
from src.paths import LEVELS_FILE, RELEASE, RUNS
from src.quickcheck import audit_levels, load, read, require, validate
from src.reproduce_best import feedback_level
from src.submission_archive import digest


OUT = RUNS / "experiments/stability"
TRIALS = ("task1_v5/public", "task2_v10/rebuilt", "task3_v8/rebuilt/ABC")


def compare(base, trial, second_base, second_trial):
    keys = base.keys()
    require(keys == trial.keys() == second_base.keys() == second_trial.keys(), "Different ID sets")
    changed = {k for k in keys if base[k] != trial[k]}
    other = {k for k in keys if second_base[k] != second_trial[k]}
    agreed = {k for k in changed & other if base[k] == second_base[k] and trial[k] == second_trial[k]}
    metrics = dict(n=len(keys), baseline_differences=sum(base[k] != second_base[k] for k in keys),
                   primary_edits=len(changed), secondary_edits=len(other), common_ids=len(changed & other),
                   stable_edits=len(agreed))
    return {k:trial[k] if k in agreed else base[k] for k in keys}, metrics


def check_feedback(before, after, levels, names):
    for k, out in after.items():
        level = levels[k]
        tags = [names.index(tag) + 1 for tag in out["taxonomy_error"]]
        text = out["feedback"]
        require(before[k]["taxonomy_error"] == out["taxonomy_error"], "Unexpected label edit")
        require(level == 2 or before[k] == out, "Only Level 2 may change")
        require(not audit(text, level, tags) and not leakage(text, level), "Unsafe feedback")


def run(primary, secondary):
    require(primary.resolve() != secondary.resolve(), "Supply two distinct runs")
    stamp = (RUNS / "evidence_inputs.sha256").read_text().strip()
    for root in primary, secondary:
        require((root / "evidence_inputs.sha256").read_text().strip() == stamp, "Input mismatch")
    _, limits, space, tables, files = load(RELEASE)
    names = space["taxonomy_error"]
    require(len(files) == 328, "Unexpected public release")
    audit_levels(read(LEVELS_FILE), tables[2], space["feedback_level"])
    levels = {k:feedback_level(row["input"]["target_feedback_level"], space) for k,row in tables[2].items()}
    report = {}
    for task, trial in enumerate(TRIALS, 1):
        inputs = []
        hashes = []
        for root in primary, secondary:
            folder = root / "experiments"
            base = folder / f"rebuilt/task{task}/predictions.json"
            path = folder / trial / "predictions.json"
            base_sha = digest(base)
            require(base_sha == read(folder / "rebuilt/report.json")[f"task{task}"]["sha256"], "Stale baseline")
            if task == 1:
                record = read(folder / "task1_v5/report.json")["public"]
                expected = record["v4"]["sha256"], record["v5"]["sha256"]
            elif task == 2:
                record = read(folder / "task2_v10/metrics.json")["public"]
                expected = record["baseline"]["rebuilt"]["sha256"], record["candidate_sha256"]
            else:
                record = read(folder / "task3_v8/rebuilt/report.json")["public"]["variants"]
                expected = record["baseline"]["sha256"], record["ABC"]["sha256"]
            require(expected == (base_sha,digest(path)), "Stale experiment")
            hashes.append(expected)
            before, after = [validate(read(p), set(files), task, limits, names) for p in (base,path)]
            if task == 3:
                check_feedback(before, after, levels, names)
            inputs.extend((before, after))
        selected, stats = compare(*inputs)
        if task == 3:
            check_feedback(inputs[0], selected, levels, names)
            for field in ("taxonomy_error", "feedback"):
                stats[field+"_differences"] = sum(inputs[0][k][field] != inputs[2][k][field] for k in files)
        print(task, stats)
        result = [dict(sample_id=k, output=out) for k,out in selected.items()]
        dest = OUT / f"task{task}/predictions.json"
        write(dest, result)
        require(validate(read(dest), set(files), task, limits, names) == selected, "Output changed")
        report[f"task{task}"] = dict(stats, sha256=digest(dest), source_sha256=hashes, public_score=None)
    write(OUT / "report.json", report)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--primary", type=Path, default=RUNS / "experiments/gcc11")
    parser.add_argument("--secondary", type=Path, default=RUNS)
    options = parser.parse_args()
    run(options.primary, options.secondary)
