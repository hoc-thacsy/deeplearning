"""Check all scored Claude attempts and evaluate a single-problem regression baseline."""

from collections import Counter
from hashlib import sha256
import numpy as np
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.model_selection import LeaveOneGroupOut

from claude.task1_v4 import score
from src.grading.refined import write
from src.grading.evidence import features as grade_evidence
from src.experiments.score_ceiling import ceiling
from src.models.joint_llm import PRIVATE, clean
from src.paths import RELEASE, RUNS, RESULTS_DIR, SAMPLE
from src.probes.task1_recheck import grading_inputs
from src.quickcheck import grading, read, require, validate
from src.submission_archive import digest

ARCHIVE = RESULTS_DIR / "NOP_BAI/03_DA_NOP/2026-12-23_Task1_Claude/manifest.json"
BEST = RESULTS_DIR / "NOP_BAI/01_TOT_NHAT/Task1_Claude_V4_0.9283/predictions.json"


def features(src, record):
    q = record.get("tests") or []
    code = clean(src)
    numeric = [
        int(record["compile"]),
        int(bool(code)),
        int(bool(src.strip())),
        len(code),
        len(src),
        len(code.splitlines()),
        int("cin" in code),
        int("cout" in code),
    ]
    numeric.extend(
        q.count(s) / max(len(q), 1) for s in ("ok", "wrong", "format", "case", "silent", "time", "crash")
    )
    return numeric


def evaluate(cache):
    gold = {r["sample_id"]: r["output"] for r in read(SAMPLE / "task1_grading.json")["samples"]}
    v15 = {r["sample_id"]: r["output"] for r in read(RUNS / "experiments/task1_v15/sample.json")}
    rows = []
    for k, exam, source in grading_inputs(SAMPLE):
        if exam["exam_type"] != "single_problem":
            continue
        run = read(cache / "rl/tests" / (k + ".json"))
        base = score(False, source, run, v15[k])[0]["total_score"]
        rows.append(
            (sha256(source.encode()).hexdigest(), features(source, run), base, gold[k]["total_score"])
        )
    groups, x, old, y = map(np.asarray, zip(*rows))
    require(len(y) == 17, "Unexpected single-problem count")
    p = np.zeros(len(y))
    for tr, te in LeaveOneGroupOut().split(x, y, groups):
        fit = ExtraTreesRegressor(n_estimators=128, random_state=42).fit(x[tr], y[tr])
        p[te] = fit.predict(x[te])
    return {
        k: grading(y.tolist(), np.rint(v).astype(int).tolist())
        for k, v in [("v4", old), ("trees", p), ("blend_half", (p + old) / 2)]
    }


DEST = RESULTS_DIR / "NOP_BAI/02_THU_NGHIEM/Task1_Gate24"


def gate(exam, source, checks, prior):
    """Do not let implementation of P2–P4 raise the score if both P1 checks fail."""
    if exam["exam_type"] != "multi_problem" or not all(t["compile"] for t in checks):
        return prior, "outside"
    passes = [grade_evidence(source, t, None)["pass1"] for t in checks]
    require(len(passes) == 2, "Need both compilers")
    if not any(passes):
        rubric = {k: int(k == "compilable") for k in prior["rubric"]}
        return dict(rubric=rubric, total_score=1), "blocked"
    return prior, ("agree" if all(passes) else "review")


def run():
    require(not PRIVATE, "Public only")
    data = read(ARCHIVE)
    space = read(RELEASE / "label_space.json")
    limits = {r["name"]: r["range"][1] for r in space["rubric"]["dimensions"]}
    ids = {k for k, _, _ in grading_inputs(RELEASE)}
    for name, m in data.items():
        path = RESULTS_DIR / m["file"]
        require(digest(path) == m["sha256"], name + " file changed")
        validate(read(path), ids, 1, limits, space["taxonomy_error"])
    require(digest(BEST) == data["Task1_Claude_V4"]["sha256"], "Best V4 mismatch")
    v4 = {r["sample_id"]: r["output"] for r in read(BEST)}
    v15 = {
        r["sample_id"]: r["output"]
        for r in read(RESULTS_DIR / "NOP_BAI/01_TOT_NHAT/Task1_V15_0.9180/predictions.json")
    }
    changes = Counter()
    groups = Counter()
    trial = {}
    for k, exam, src in grading_inputs(RELEASE):
        run = read(RUNS / "rl/tests" / (k + ".json"))
        new, reason = score(exam["exam_type"] == "multi_problem", src, run, v15[k])
        require(new == v4[k], "V4 not reproducible on this cache")
        other = read(RUNS / "experiments/gcc11/rl/tests" / (k + ".json"))
        trial[k], group = gate(exam, src, [run, other], new)
        groups[group] += 1
        if new != v15[k]:
            changes[reason] += 1
    report = dict(
        archive_files=len(data),
        matched=len(ids),
        changes_from_v15=changes,
        sample_single_n=17,
        gcc11=evaluate(RUNS / "experiments/gcc11"),
        gcc15=evaluate(RUNS),
    )
    before = [v4[k]["total_score"] for k in v4]
    after = [trial[k]["total_score"] for k in v4]
    rows = [dict(sample_id=k, output=trial[k]) for k in v4]
    validate(rows, ids, 1, limits, space["taxonomy_error"])
    path = DEST / "predictions.json"
    require(not path.exists() or read(path) == rows, "Existing trial differs")
    write(path, rows, prediction=True)
    base = data["Task1_Claude_V4"]
    report.update(
        rows=len(rows),
        changed=sum(trial[k] != v4[k] for k in v4),
        groups=groups,
        sha256=digest(path),
        base_sha256=digest(BEST),
        base="Task1_Claude_V4",
        base_score=base["public_score"],
        public_score=None,
        conditional_qwk_ceiling=ceiling(before, after, base["public_score"], base["mae_total"]),
        recommendation="audit_only",
    )
    write(DEST / "manifest.json", report)
    print(report)
    write(RUNS / "experiments/grade24/report.json", report)


if __name__ == "__main__":
    run()
