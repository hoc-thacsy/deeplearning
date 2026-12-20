"""A single-label ablation against V13. No external submission or Task 3 inputs."""

from collections import Counter
from fractions import Fraction

from src.experiments import task2_v12 as v13
from src.experiments.task1_v6 import GCC11
from src.grading.refined import write
from src.paths import RUNS
from src.probes.synthetic_data_generator import LOGIC, NAMES
from src.probes.task2_warnings import digest as warning_key
from src.quickcheck import read, require, validate
from src.submission_archive import digest
from src.verify_submissions import CURRENT, current_files

OUT = RUNS / "experiments/task2_v16"


def evidence(root):
    from src.grading.task2_v5 import evidence_vector

    rows = []
    before = v13.base_rows()
    synthetic = {r["id"]: r["evidence"] for r in read(root / "v5/synthetic/dataset.json")["rows"]}
    for split in ("sample", "synthetic", "public"):
        inputs = v13.sources(root, split, before)
        v13.proposals(inputs)
        for key, row in inputs.items():
            src, probe = row["src"], row["probe"]
            if split == "synthetic":
                detail = synthetic[key]["detail"]
                warnings = synthetic[key]["warnings"]
            else:
                detail = read(root / "refined/probes" / (key + ".json"))
                warn = read(root / "task2_v2/warnings" / (key + ".json"))
                require(warn["key"] == warning_key(src), "Stale compiler warnings")
                warnings = warn["warnings"]
            rows.append(
                dict(
                    key=key,
                    split=split,
                    kind=probe["kind"],
                    group=(split, row.get("seed", probe["kind"])),
                    synthetic=split == "synthetic",
                    f=evidence_vector(src, probe, detail, warnings),
                    rule=row["V13"],
                    y=row.get("gold"),
                )
            )
    require(
        Counter(r["split"] for r in rows) == {"public": 328, "sample": 32, "synthetic": 439}, "Wrong dataset"
    )
    return rows


def predict(rows):
    from src.experiments.evaluate_v5 import fit_predict

    # Two views. Also exclude every instance of the same assignment family,
    # including its synthetic variants, in the second view.
    labelled = [r for r in rows if r["split"] != "public"]
    require(all(r["y"] is None for r in rows if r["split"] == "public"), "Expected unlabelled public inputs")
    for field in ("group", "kind"):
        for value in sorted({r[field] for r in rows}):
            train = [r for r in labelled if r[field] != value]
            test = [r for r in rows if r[field] == value]
            for r, p in zip(test, fit_predict(train, test), strict=True):
                r["score_" + field] = p
    return rows


def remove_logic(pair, threshold=0.15):
    tags = pair[0]["rule"]
    if LOGIC not in tags or len(tags) < 2 or pair[1]["rule"] != tags:
        return False
    scores = [r[f] for r in pair for f in ("score_group", "score_kind")]
    return all(p[LOGIC - 1] < threshold for p in scores) and any(
        all(p[i - 1] > 1 - threshold for p in scores) for i in tags - {LOGIC}
    )


def loss_bound(p, m):
    """T actual positives, losing <= m true positives costs <= 2 min(m,T)/(p+T) in F1."""
    require(0 <= m < p and len(NAMES) == 10, "Invalid logic removal counts")
    return Fraction(2 * m, 10 * (p + m))


def evaluate(pairs):
    from src.experiments.evaluate_v5 import metrics

    report = {}
    for split in ("sample", "synthetic", "public"):
        sub = [pair for pair in pairs if pair[0]["split"] == split]
        changes = [pair[0] for pair in sub if remove_logic(pair)]
        stats = report[split] = dict(
            rows=len(sub),
            changed=len(changes),
            by_kind=Counter(r["kind"] for r in changes),
            sensitivity={str(t): sum(remove_logic(pair, t) for pair in sub) for t in (0.1, 0.15, 0.2)},
        )
        if split == "public":
            continue
        stats["removed_true"] = sum(LOGIC in r["y"] for r in changes)
        for index in (0, 1):
            rows = [pair[index] for pair in sub]
            stats["gcc" + str((11, 15)[index])] = {}
            for version in ("V13", "V16"):
                pred = [
                    r["rule"] - {LOGIC} if version == "V16" and remove_logic(pair) else r["rule"]
                    for pair, r in zip(sub, rows, strict=True)
                ]
                values = metrics([r["y"] for r in rows], pred)
                stats["gcc" + str((11, 15)[index])][version] = {
                    k: values[k] for k in ("macro", "micro", "exact")
                }
    return report


def build():
    from src.experiments.package_trials import publish

    base = current_files()[1]
    require(digest(base) == CURRENT[1][-1], "Wrong Task 2 release")
    a, b = [predict(evidence(root)) for root in (GCC11, RUNS)]
    pairs = list(zip(a, b, strict=True))
    for x, y in pairs:
        require(all(x[k] == y[k] for k in ("key", "kind", "group", "y")), "Mismatched evidence")
    report = evaluate(pairs)
    public = {x["key"]: (x, y) for x, y in pairs if x["split"] == "public"}
    before = validate(read(base), set(public), 2, {}, NAMES)
    records = []
    label = NAMES[LOGIC - 1]
    for key, row in before.items():
        tags = row["taxonomy_error"]
        pair = public[key]
        require(all(r["rule"] == {NAMES.index(t) + 1 for t in tags} for r in pair), "Could not reproduce V13")
        after = dict(taxonomy_error=[t for t in tags if t != label]) if remove_logic(pair) else row
        records.append(dict(sample_id=key, output=after))
    out = validate(records, set(public), 2, {}, NAMES)
    changed = [k for k in before if before[k] != out[k]]
    require(changed and len(changed) == report["public"]["changed"], "No confirmed change")
    penalty = loss_bound(sum(label in r["taxonomy_error"] for r in before.values()), len(changed))
    report.update(loss_bound=str(penalty), base_sha256=digest(base), public_score=None)
    path = OUT / "predictions.json"
    write(path, records, prediction=True)
    report["sha256"] = digest(path)
    write(OUT / "report.json", report)
    print(report)
    publish(
        v13.TRIALS / "Task2_V16",
        {"predictions.json": path.read_bytes(), "manifest.json": (OUT / "report.json").read_bytes()},
    )


if __name__ == "__main__":
    build()
