"""Evaluate fresh evidence separately from the files that earned public scores."""
from src.grading.refined import PUBLIC, SAMPLE, write
from src.models.joint_llm import PRIVATE
from src.paths import RUNS
from src.quickcheck import read, require, validate
from src.reproduce_best import preflight, score_third
from src.submission_archive import digest
from src.tasks import task1_v4, task2_v9
from src.verify_submissions import catalog, verify

OUT = RUNS / "experiments/rebuilt"


def save(task, items, tables, limits, names):
    """Record a trial. Only restore a missing release on a byte-exact match."""
    _, target, expected, _ = next(record for record in catalog() if record[0] == task)
    ids = set(tables[task-1])
    require(len(ids) == 328, "Expected the public release")
    validate(items, ids, task, limits, names)
    path = OUT / f"task{task}/predictions.json"
    write(path, items)
    actual = digest(path)
    match = actual == expected
    if match:
        verify(task, path)
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as stream:
                stream.write(path.read_bytes())
    available = target.is_file() and digest(target) == expected
    if available:
        verify(task, target)
    print(f"Task {task} • SHA256 {actual} • exact match {match} • original available {available}", flush=True)
    return dict(n=len(items), sha256=actual, expected=expected, match=match, available=available)


def main():
    require(not PRIVATE, "Public experiments only")
    limits, space, tables = preflight(True)
    names = space["taxonomy_error"]
    controls = read(task1_v4.OUT.parent / "controls.json")
    require(controls == {kind+p:n for kind in ("list","tree","battle") for p,n in task1_v4.CASES.items()},
            "Check independent harness controls first")
    sample1 = task1_v4.score(SAMPLE)
    first = task1_v4.compute(PUBLIC)[2]
    report = {"task1": save(1, first, tables, limits, names)}
    second, labels = task2_v9.collect(PUBLIC)
    require(labels == names, "Label order")
    items = [dict(sample_id=k, output=dict(taxonomy_error=[names[i-1] for i in sorted(r["v9"])]))
             for k,r in second.items()]
    report["task2"] = save(2, items, tables, limits, names)
    third = score_third(tables, space, names)
    report["task3"] = save(3, third, tables, limits, names)
    sample2 = task2_v9.report(*task2_v9.collect(SAMPLE))["scores"]["v9"]
    report["sample"] = dict(task1=sample1["v4"], task2=sample2)
    print("Sample", sample1["v4"], sample2["macro"], sample2["micro"])
    write(OUT / "report.json", report)


if __name__ == "__main__":
    main()
