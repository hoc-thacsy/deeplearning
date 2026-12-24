"""Task 2 only. Add an algorithm error after three independent execution settings agree."""

from collections import Counter
from hashlib import sha256

from sklearn.linear_model import LogisticRegression

from src.contrast_archive import MANIFEST, scored_result
from src.experiments.task2_v12 import loss_bound
from src.grading.refined import write
from src.models.joint_llm import PRIVATE
from src.paths import RESULTS_DIR, RELEASE
from src.probes.contrast23 import controls
from src.probes.order24 import signature, CLASS, OUT
from src.probes.synthetic_data_generator import NAMES, LOGIC, ALGO
from src.quickcheck import read, require, validate
from src.submission_archive import digest

DEST = RESULTS_DIR / "NOP_BAI/02_THU_NGHIEM/Task2_Order24"


def vector(record):
    r = record["result"]
    m, n = r["hits"], r["n"]
    trace = r["trace"]
    require(len(trace) == n and n > 1, "Incomplete trace")
    return [
        1 - m.get("ok", 0) / n,
        max((p for k, p in m.items() if k != "ok"), default=0) / n,
        sum(bool(y[3]) for y in trace) / n,
        sum(y[2] for y in trace) / n,
        sum(y[0] != z[0] for y, z in zip(trace, trace[1:])) / (n - 1),
    ]


def fit(traces):
    planted = {k: (kind, label, sha256(src.encode()).hexdigest()) for k, kind, src, label in controls()}
    require(
        {k: (r["kind"], r["control"], r["source"]) for k, r in traces.items() if r["control"]} == planted,
        "Control drift",
    )
    scores = {}
    summary = {}
    for kind in sorted({t[0] for t in planted.values()}):
        train = [r for r in traces.values() if r["control"] and r["kind"] != kind]
        require(len(train) == 24 and all(r["stable"] for r in train), "Invalid group split")
        clf = LogisticRegression(C=1, class_weight="balanced", random_state=42)
        clf.fit([vector(r) for r in train], [r["control"] == "algorithm" for r in train])
        cm = Counter()
        for k, r in traces.items():
            if r["kind"] != kind or not r["stable"]:
                continue
            scores[k] = float(clf.predict_proba([vector(r)])[0, 1])
            if k in planted:
                actual = r["control"] == "algorithm"
                cm[("t" if actual == (scores[k] >= 0.5) else "f") + ("p" if scores[k] >= 0.5 else "n")] += 1
        summary[kind] = dict(confusion=cm, coef=clf.coef_[0].tolist(), bias=float(clf.intercept_[0]))
    return scores, summary


def accept(row, primary, independent, score):
    tags = row["taxonomy_error"]
    if (
        NAMES[LOGIC - 1] not in tags
        or NAMES[ALGO - 1] in tags
        or score < 0.5
        or not signature(primary)
        or not independent
    ):
        return False
    require(
        independent["kind"] == primary["kind"] and independent["source"] == primary["source"],
        "Mismatched validation program",
    )
    counts = independent["counts"]
    return (
        independent["expected"] is None
        and independent["verified"]
        and counts["match"] == counts["cases"] == 120
        and not counts["runtime"]
        and counts["wrong"] >= 10
        and (primary["kind"] != "name" or counts["non_prefix"] >= 10)
    )


def scored_order24():
    """Verify the archived run before attaching its reported scores."""
    path = RESULTS_DIR / "NOP_BAI/03_DA_NOP/2026-12-24_Order24/manifest.json"
    entry = read(path)["Task2_Order24"]
    require(digest(RESULTS_DIR / entry["file"]) == entry["sha256"], "Unverified Order24 file")
    return entry


def run():
    require(not PRIVATE, "Public only")
    data = read(RELEASE / "task2_error_taxonomy.json")["samples"]
    codes = {r["sample_id"]: r["input"]["code_file"] for r in data}
    path = RESULTS_DIR / read(MANIFEST)["Task2_Contrast"]["file"]
    info = scored_result(2, path)
    base = validate(read(path), set(codes), 2, {}, NAMES)
    traces = read(OUT / "traces.json")
    independent = read(OUT / "confirmed.json")
    checks = [r for r in independent.values() if r["expected"] is not None]
    require(len(checks) == 14 and all(r["expected"] == r["verified"] for r in checks), "Control failed")
    scores, folds = fit(traces)
    result = []
    changes = []
    label = NAMES[ALGO - 1]
    for k, old in base.items():
        new = old
        if k in scores and accept(old, traces[k], independent.get(k), scores[k]):
            src = (RELEASE / codes[k]).read_text(encoding="utf-8-sig")
            require(sha256(src.encode()).hexdigest() == traces[k]["source"], "Changed program")
            changes.append(
                dict(
                    strategy=CLASS[traces[k]["kind"]],
                    classifier=round(scores[k], 5),
                    challenge=independent[k]["counts"],
                )
            )
            new = dict(taxonomy_error=sorted([*old["taxonomy_error"], label], key=NAMES.index))
        result.append(dict(sample_id=k, output=new))
    validate(result, set(base), 2, {}, NAMES)
    require(changes, "No confirmed changes")
    count = sum(label in r["taxonomy_error"] for r in base.values())
    out = DEST / "predictions.json"
    require(not out.exists() or read(out) == result, "Existing trial differs")
    write(out, result, prediction=True)
    entry = scored_order24()
    require(digest(out) == entry["sha256"], "Order24 reproduction mismatch")
    report = dict(
        base="Task2_Contrast",
        base_sha256=info["sha256"],
        base_score=info["public_score"],
        sha256=digest(out),
        public_score=entry["public_score"],
        micro_f1=entry["micro_f1"],
        submitted_at=entry["submitted_at"],
        version_source=entry["version_source"],
        rows=len(base),
        changed=len(changes),
        label=label,
        before=count,
        after=count + len(changes),
        changes=changes,
        conditional_max_loss=float(loss_bound(count, len(changes))),
        controls=len(checks),
        folds=folds,
        seed=42,
        model="balanced LogisticRegression C=1",
        public_labels_used=False,
        training="24 planted controls per held-out problem family",
    )
    write(DEST / "manifest.json", report)
    print(out, report["sha256"], changes)


if __name__ == "__main__":
    run()
