"""Study excess diagnoses on the two labelled families. Order24 is immutable."""

from collections import Counter, defaultdict
from hashlib import sha256

import numpy as np

from src.experiments import task2_v12 as v13
from src.experiments.debate24 import checks, outputs
from src.experiments.evaluate_v5 import metrics
from src.experiments.jury25 import CACHE, MODELS, NAMED_GRAMMAR, key_for, named_prompt, rows
from src.experiments.order24 import scored_order24
from src.experiments.research24 import ORDER, TRIALS, READERS, pass_state, tags
from src.experiments.task1_v6 import GCC11
from src.grading.refined import write
from src.models.joint_llm import KINDS, PRIVATE, csv_for
from src.paths import RELEASE, RUNS, RESULTS_DIR
from src.probes.behaviour25 import OUT as BEHAVIOUR
from src.probes.prefix25 import valid
from src.probes.synthetic_data_generator import NAMES, LOGIC, ALGO
from src.probes.task1_recheck import grading_inputs
from src.quickcheck import read, require, validate
from src.submission_archive import digest

REPORT = RESULTS_DIR / "portable/next25/precision.json"
TRIAL = TRIALS / "Task2_Pair25"


def learn(samples):
    """Which two-tag predictions systematically overstate the generic logic tag?"""
    support = defaultdict(list)
    for row in samples:
        require(row["gold"] is not None, "Cannot calibrate on unlabelled inputs")
        if len(row["V13"]) == 2 and LOGIC in row["V13"]:
            (other,) = row["V13"] - {LOGIC}
            support[other].append(set(row["gold"]) == {other})
    return {other for other, outcomes in support.items() if all(outcomes)}


def decision(labels, learned, supported):
    if supported and len(labels) == 2 and LOGIC in labels and labels - {LOGIC} <= learned:
        return labels - {LOGIC}
    return labels


def sufficient(kind, history, probe, reader, prefix):
    """Require reproducible wrong outputs or an isolated wrong-answer part after P1."""
    if len(history) != 2 or not all(h["kind"] == kind and h["compile"] for h in history):
        return False
    if kind in ("list", "battle", "tree"):
        if not reader or pass_state(reader) != "complete":
            return False
        failures = [
            {k for k, v in h["parts"].items() if k in ("2", "3", "4") and v == "wrong"} for h in history
        ]
        return failures[0] == failures[1] and len(failures[0]) == 1
    if kind not in ("name", "arm") or not probe or not probe["stable"]:
        return False
    if not all(set(r.get("tests", [])) == {"ok", "wrong"} for r in history):
        return False
    if len(probe["panels"]) != 2 or any(panel["interior"] < 3 for panel in probe["panels"]):
        return False
    return valid(prefix) if kind == "name" else True


def report_score(gold, pred):
    m = metrics(gold, pred)
    return {k: m[k] for k in ("macro", "micro", "fp", "fn", "exact")}


def compare_model(data):
    """Evaluate direct tagging only on labelled rows. Do not use votes for release."""
    work = list(rows())
    report = {}
    for name, explicit in (("numbers", False), ("names", True)):
        v = []
        stats = {}
        for model in MODELS:
            file = CACHE / (model + ("-named" if explicit else "") + ".json")
            if not file.exists():
                return None
            saved = read(file)
            table = saved["rows"]
            relevant = [(k, p) for k, split, _, p in work if split == "sample" or not explicit]
            require(set(table) == {k for k, p in relevant}, "Incomplete reviews")
            for k, p in relevant:
                key = (
                    sha256((NAMED_GRAMMAR + named_prompt(p)).encode()).hexdigest()
                    if explicit
                    else key_for(p)
                )
                require(table[k]["question"] == key, "Changed prompt")
            guesses = [set(table[k]["votes"]) for k in data]
            gold = [r["gold"] for r in data.values()]
            stats[model] = dict(report_score(gold, guesses), weights=saved["sha256"], reviews=len(table))
            v.append(guesses)
        base = [r["V13"] for r in data.values()]
        stats["majority"] = report_score(
            gold, [(a & b) | (c & (a | b)) for a, b, c in zip(*v, base, strict=True)]
        )
        stats["add_agreed"] = report_score(gold, [c | (a & b) for a, b, c in zip(*v, base, strict=True)])
        report[name] = stats
    return report


def bounds(before, removed):
    require(0 < removed < before, "No deletion or empty label")
    # Worst when the removed guesses were the only actual positives.
    # Best when just the remaining guesses were actual positives.
    return dict(
        max_gain=removed / (10 * (2 * before - removed)), max_loss=2 * removed / (10 * (before + removed))
    )


def paired_bootstrap(gold, old, new, groups):
    # Fixed predictions, not a refit or an estimate of leaderboard probability.
    rng = np.random.default_rng(25)
    draws = np.column_stack([rng.choice(g, (10000, len(g))) for g in groups])

    def f1(pred):
        y = np.array([LOGIC in v for v in gold])[draws]
        p = np.array([LOGIC in v for v in pred])[draws]
        return (2 * (y & p).sum(axis=1)) / np.maximum(1, y.sum(axis=1) + p.sum(axis=1))

    require(
        all(a - {LOGIC} == b - {LOGIC} for a, b in zip(old, new, strict=True)), "Unexpected bootstrap"
    )
    delta = (f1(new) - f1(old)) / 10
    return dict(
        seed=25,
        draws=len(draws),
        percentile95=np.quantile(delta, [0.025, 0.975]).tolist(),
        no_change=int((delta == 0).sum()),
    )


def evaluate(data, eligible):
    result = {}
    y = [r["gold"] for r in data.values()]
    base = [r["V13"] for r in data.values()]
    test_pred = list(base)
    kinds = sorted({r["probe"]["kind"] for r in data.values()})
    groups = []
    for kind in kinds:
        train = [v for v in data.values() if v["probe"]["kind"] != kind]
        test = [i for i, row in enumerate(data.values()) if row["probe"]["kind"] == kind]
        require(len(train) + len(test) == len(y), "Sample split mismatch")
        groups.append(test)
        fit = learn(train)
        for i in test:
            test_pred[i] = decision(base[i], fit, eligible[list(data)[i]])

        def subset(pred):
            return report_score([y[i] for i in test], [pred[i] for i in test])

        result[kind] = dict(before=subset(base), after=subset(test_pred), learned=sorted(fit))
    result["baseline"] = report_score(y, base)
    result["cross_family"] = report_score(y, test_pred)
    result["drop_all_generic_with_algo"] = report_score(
        y, [v - {LOGIC} if ALGO in v else v for v in base]
    )
    result["drop_all_generic_with_other"] = report_score(
        y, [v - {LOGIC} if len(v) > 1 else v for v in base]
    )
    result["bootstrap"] = paired_bootstrap(y, base, test_pred, groups)
    return result


def run():
    require(not PRIVATE, "Public study only")
    baseline = scored_order24()
    require(baseline["sha256"] == digest(ORDER), "Wrong reference")
    old = outputs(ORDER)
    readers = read(READERS)
    prefix = read(CACHE / "prefix.json")
    behaviour = read(BEHAVIOUR / "behaviour.json")

    def gate(k, kind, src):
        record = readers.get(k)
        proof = prefix.get(k)
        observed = behaviour.get(k)
        for item in (record, proof, observed):
            if item:
                require(item["source"] == sha256(src.encode()).hexdigest(), "Stale program")
        return sufficient(kind, checks(k), observed, record, proof)

    reports, samples, edits = [], [], []
    for compiler in (RUNS, GCC11):
        sample = v13.sources(compiler, "sample", {})
        v13.proposals(sample)
        eligible = {k: gate(k, r["probe"]["kind"], r["src"]) for k, r in sample.items()}
        reports.append(evaluate(sample, eligible))
        samples.append(sample)
        learned = learn(sample.values())
        edits.append(
            {k for k, row in sample.items() if decision(row["V13"], learned, eligible[k]) != row["V13"]}
        )
    # Compilers can change the starting predictions. Require the same calibration
    # and the same edits, then report the complete comparisons separately.
    calibrated = learn(samples[0].values())
    require(calibrated == learn(samples[1].values()) == {ALGO}, "Review calibration")
    require(edits[0] == edits[1] and len(edits[0]) == 2, "Check changed sample rows")
    require(
        all(item["cross_family"]["macro"] > item["baseline"]["macro"] for item in reports),
        "No consistent gain",
    )
    require(
        all(samples[0][k]["gold"] == samples[1][k]["gold"] for k in samples[0]), "Sample labels differ"
    )
    reviewed = compare_model(samples[0])
    report = dict(
        sample=reports[0],
        sample_gcc11=reports[1],
        calibrated=sorted(calibrated),
        different_base_rows=sum(row["V13"] != samples[1][k]["V13"] for k, row in samples[0].items()),
    )
    if reviewed:
        write(REPORT.with_name("jury.json"), reviewed)
    ids = {r["sample_id"] for r in read(RELEASE / "task2_error_taxonomy.json")["samples"]}
    validate(read(ORDER), ids, 2, {}, NAMES)
    changed = Counter()
    total = Counter()
    result = dict(old)
    for k, e, source in grading_inputs(RELEASE):
        kind = KINDS[e["exam_id"]]
        labels = tags(old[k])
        if decision(labels, calibrated, True) == labels:
            continue
        if k in readers:
            require(readers[k]["csv"] == digest(csv_for(e)), "Stale CSV")
        total[kind] += 1
        if gate(k, kind, source):
            changed[kind] += 1
            result[k] = dict(taxonomy_error=[NAMES[ALGO - 1]])
    trial = [dict(sample_id=k, output=r) for k, r in result.items()]
    validate(trial, ids, 2, {}, NAMES)
    count = sum(changed.values())
    require(len(result) == 328 and set(result) == set(old), "ID drift")
    before = sum(LOGIC in tags(v) for v in old.values())
    require(
        all(
            tags(row) == tags(old[k]) or (tags(row) == {ALGO} and tags(old[k]) == {ALGO, LOGIC})
            for k, row in result.items()
        ),
        "Unexpected edit",
    )
    path = TRIAL / "predictions.json"
    require(not path.exists() or read(path) == trial, "Existing trial differs")
    write(path, trial, prediction=True)
    meta = dict(
        base="Task2_Order24",
        base_score=baseline["public_score"],
        base_sha256=digest(ORDER),
        sha256=digest(path),
        public_score=None,
        status="offline_only",
        rows=len(trial),
        pairs=total,
        changed_by_kind=changed,
        changed=count,
        logic_before=before,
        logic_after=before - count,
        added=0,
        limits=bounds(before, count),
        generator="src.experiments.precision25",
    )
    write(path.parent / "manifest.json", meta)
    report["candidate"] = meta
    report["controls"] = {
        s: Counter(str(valid(row)) for row in prefix.values() if row["kind"] == s)
        for s in ("correct", "algorithm", "io", "edge", "public")
    }
    write(REPORT, report)
    print(json_summary(report))


def json_summary(report):
    c = report["candidate"]
    return {k: report["sample"][k] for k in ("baseline", "cross_family", "bootstrap")} | {
        "changed": c["changed_by_kind"],
        "limits": c["limits"],
    }


if __name__ == "__main__":
    run()
