"""Compare Task 1 and Task 3 locally. Never estimate the hidden feedback score."""
from collections import Counter
from hashlib import sha256

from src.paths import RUNS
from src.experiments.evaluate_v5 import as_sets, load_all, metrics, oof_proba
from src.grading.evidence import DIMS, score
from src.grading.feedback_audit import audit
from src.grading.improve_task13 import OUT, PUBLIC, SAMPLE, grade, run, tags_for
from src.quickcheck import grading, read, require, validate
from src.submission_archive import historical
from src.grading.refined import write
from src.models.run_bandit import lexical
from src.grading.task2_v5 import LABELS, fuse, rules_matrix
from src.grading.task3_v4 import feedback_v4


def measure_grades(ids, gold, pred):
    actual, estimated = [sum(gold[k]) for k in ids], [sum(pred[k]) for k in ids]
    return dict(n=len(ids), **grading(actual, estimated),
                exact=sum(a == b for a, b in zip(actual, estimated)),
                exact_dimensions={d: sum(gold[k][i] == pred[k][i] for k in ids) for i, d in enumerate(DIMS)})


def task1(sample, public):
    rows, retries, _, _, _ = sample
    gold = {r["sample_id"]: list(r["output"]["rubric"][d] for d in DIMS)
            for r in read(SAMPLE / "task1_grading.json")["samples"]}
    pred = {"v1": {k: score(r["x"], 1) for k, r in rows.items()}}
    for label, enabled in [("v2_without_comment_credit", False), ("v2", True)]:
        pred[label] = {k: grade(r, retries.get(k, {}), comment_credit=enabled)[0] for k, r in rows.items()}
    subsets = {"all": list(rows), "without_commented": [k for k, r in rows.items() if not r["x"]["commented"]]}
    for kind in ("arm", "list"):
        subsets[kind] = [k for k, r in rows.items() if r["x"]["kind"] == kind]
    result = {key: {v: measure_grades(ids, gold, y) for v, y in pred.items()} for key, ids in subsets.items()}

    rows, retries, new, _, _ = public
    old = validate(read(RUNS / "rl/public/task1/predictions.json"), set(rows), 1,
                   dict(zip(DIMS, (1, 1, 4, 2, 1, 1))), [])
    changes = []
    for r in new:
        k = r["sample_id"]
        x = rows[k]["x"]
        require(dict(zip(DIMS, score(x, 1))) == old[k]["rubric"], "Task 1 V1 mismatch")
        if old[k] != r["output"]:
            changes.append(dict(kind=x["kind"], before=old[k]["total_score"], after=r["output"]["total_score"],
                                reason=grade(rows[k], retries.get(k, {}))[1]))
    result["public"] = dict(changes=changes, blocked=sum(r["x"]["blocked"] for r in rows.values()),
                            csv_retries=sum("tested" in t for t in retries.values()),
                            passed_retry=sum(any(a["passed"] for a in t.get("attempts", {}).values())
                                             for t in retries.values()))
    return result


def summary(rows, levels):
    counts = Counter()
    for k, row in rows.items():
        tags = [LABELS.index(t)+1 for t in row["taxonomy_error"]]
        counts.update(h for h, _ in audit(row["feedback"], levels[k], tags))
    l3 = [r["feedback"] for k, r in rows.items() if levels[k] == 3]
    return dict(n=len(rows), labels=sum(len(r["taxonomy_error"]) for r in rows.values()),
                hits=counts, level3=len(l3), repeated_hint=sum(t.count("Em thử") > 1 for t in l3),
                level3_words=round(sum(len(t.split()) for t in l3)/len(l3), 2))


def task3(sample, public):
    levels = {r["sample_id"]: int(r["input"]["target_feedback_level"][6])
              for root in (SAMPLE, PUBLIC) for r in read(root / "task3_feedback.json")["samples"]}
    hist = {}
    for v, folder in enumerate(("rl/public", "refined", "v4", "v5", "task13"), 1):
        path = RUNS / folder / "task3/predictions.json"
        hist[v] = validate(read(path), set(public[0]), 3, {}, LABELS)
    a, b = hist[4], hist[5]
    report = {"public": {f"v{i}": summary(rs, levels) for i, rs in hist.items()},
              "changed_text": sum(a[k]["feedback"] != b[k]["feedback"] for k in a),
              "changed_labels": sum(a[k]["taxonomy_error"] != b[k]["taxonomy_error"] for k in a)}
    for k, r in public[0].items():
        tags = {LABELS.index(t)+1 for t in a[k]["taxonomy_error"]}
        require(feedback_v4(r["x"], tags, r["detail"], levels[k]) == a[k]["feedback"], "Task 3 V4 mismatch")
        require(set(b[k]["taxonomy_error"]) <= set(a[k]["taxonomy_error"]), "Unexpected label addition")

    data = load_all()
    real = data["sample"]
    gold = [r["y"] for r in real]
    fixed = [tags_for(sample[0][r["id"]]) for r in real]
    require(fixed == [r["rule"] - {7} for r in real], "Rules changed")
    report["sample_labels"] = {"v5_rules": metrics(gold, fixed)}
    for split in ("grouped_folds", "exam_folds"):
        p = oof_proba(real, data["synthetic"], data[split], True, True)
        pred = [tags - {7} for tags in as_sets(fuse(p, rules_matrix(real), 0.5, 0.4))]
        report["sample_labels"]["v4_" + split] = metrics(gold, pred)

    # Same tags on both sides to isolate writing. Teacher comments are used only here.
    teachers = {r["sample_id"]: r["output"]["feedback"]
                for r in read(SAMPLE / "task3_feedback.json")["samples"]}
    texts = {r["sample_id"]: r["output"]["feedback"] for r in sample[3]}
    old_texts = {k: feedback_v4(r["x"], tags_for(r), r["detail"], levels[k]) for k, r in sample[0].items()}
    report["sample_text_word_overlap"] = {
        v: round(sum(lexical(teachers[k], text) for k, text in ts.items()) / len(ts), 5)
        for v, ts in [("v4_same_tags", old_texts), ("v5", texts)]}
    return report


if __name__ == "__main__":
    sample, public = run(SAMPLE), run(PUBLIC)
    report = dict(task1=task1(sample, public), task3=task3(sample, public),
                  sha256={t: sha256(historical(OUT / t / "predictions.json").read_bytes()).hexdigest()
                          for t in ("task1", "task3")})
    write(OUT / "report.json", report)
    print(report["task1"]["all"], report["task1"]["public"])
    print(report["task3"]["public"], report["task3"]["sample_text_word_overlap"])
    for v, values in report["task3"]["sample_labels"].items():
        print(v, values["sample_f1"], values["exact"], values["fp"], values["fn"])
