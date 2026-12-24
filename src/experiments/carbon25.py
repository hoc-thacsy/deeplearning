"""Offline checks after the Carbon discussion. No API calls or submission files."""

from collections import Counter
import re
from unittest.mock import patch

from src.experiments import task2_v12 as v13
from src.experiments.critique25 import cohort
from src.experiments.blind24 import CONTROLS
from src.experiments.paired_review25 import ADDITIONAL
from src.experiments.focus24 import function, masked
from src.experiments.order24 import scored_order24
from src.experiments.precision25 import bounds
from src.experiments.debate24 import checks, outputs
from src.experiments.grade24 import BEST
from src.experiments.precision25 import report_score
from src.experiments.research24 import ORDER, READERS, TRIALS, CONTRAST, tags, pass_state
from src.experiments.task1_v6 import GCC11
from src.experiments.task3_v18 import inputs
from src.grading.feedback_audit import audit
from src.grading.guided_feedback import leakage
from src.grading.refined import refine, write
from src.models.joint_llm import PRIVATE, KINDS
from src.paths import RELEASE, RUNS, SAMPLE, RESULTS_DIR
from src.probes import carbon25
from src.probes.synthetic_data_generator import ARRAY, COMPILE, NAMES
from src.probes.detail_probes import signature
from src.probes.task1_recheck import grading_inputs
from src.probes.task2_warnings import digest as warning_key
from src.quickcheck import read, require
from src.submission_archive import digest
from src.verify_submissions import current_files, CURRENT

OUT = RESULTS_DIR / "portable/next25/carbon_checks.json"


def no_bounds_vote(src, x, warnings, detail, previous):
    # Remove only an array tag introduced by the bounds rule in refine().
    # Do not hide an independent warning or rewrite the diagnostic as a pass.
    result = refine(src, x, warnings, detail, previous)
    if ARRAY in result - previous:
        symptoms = [v for v, _ in detail.get("checks", [])] + [
            v for v, _ in detail.get("issues", {}).values()
        ]
        require("bounds" in symptoms, "A new rule may now add array")
        result.remove(ARRAY)
    return result


def strong_mask(labels):
    return {COMPILE} if COMPILE in labels else labels


def evaluate_sample(root):
    def predict():
        rows = v13.sources(root, "sample", {})
        v13.proposals(rows)
        return rows

    base = predict()
    with patch.object(v13.baseline, "refine", no_bounds_vote):
        ablated = predict()
    require(len(base) == 32 and base.keys() == ablated.keys(), "Bad sample split")
    y = [r["gold"] for r in base.values()]
    pred = [r["V13"] for r in base.values()]
    alt = [ablated[k]["V13"] for k in base]
    return base, dict(
        gold_compile=sum(COMPILE in t for t in y),
        gold_compile_plus_other=sum(COMPILE in t and len(t) > 1 for t in y),
        base=report_score(y, pred),
        compile_only=report_score(y, [strong_mask(t) for t in pred]),
        bounds_off=report_score(y, alt),
        changed=sum(a != b for a, b in zip(pred, alt, strict=True)),
    )


def replay_public(root, flagged):
    # Rebuild V13 from each evidence cache instead of reusing the same V11 export.
    saved = current_files()[1]
    require(digest(saved) == CURRENT[1][-1], "Bad V13 file")
    reference = outputs(saved)
    data = {}
    for k, exam, src in grading_inputs(RELEASE):
        f = k + ".json"
        warn = read(root / "task2_v2/warnings" / f)
        require(warn["key"] == warning_key(src), "Stale warning")
        ev = dict(
            probe=read(root / "rl/tests" / f),
            detail=read(root / "refined/probes" / f),
            warnings=warn["warnings"],
        )
        require(ev["detail"]["key"] == signature(src, KINDS[exam["exam_id"]]), "Stale detail")
        review = root / "rl/review" / f
        data[k] = (src, ev, read(review)["index"] if review.exists() else None)

    def predict(keys):
        rows = {}
        for k in keys:
            src, ev, review = data[k]
            base = v13.baseline.baseline(root, src, ev, review)
            row = v13.baseline.record(src, ev, base)
            rows[k] = dict(row, src=src, probe=ev["probe"])
        v13.proposals(rows)
        return {k: r["V13"] for k, r in rows.items()}

    public = predict(data)
    require(public.keys() == reference.keys() and len(public) == 328, "Missing public data")
    base = {k: public[k] for k in flagged}
    require(all(base[k] == tags(reference[k]) for k in flagged), "V13 subset replay mismatch")
    with patch.object(v13.baseline, "refine", no_bounds_vote):
        alt = predict(flagged)
    require(all(alt[k] in (t, t - {ARRAY}) for k, t in base.items()), "Nonlocal effect")
    return public, dict(
        n=len(base),
        array_before=sum(ARRAY in t for t in base.values()),
        removed=sum(base[k] != alt[k] for k in base),
        became_empty=sum(bool(base[k]) and not alt[k] for k in base),
    )


def check_p1():
    reader = read(READERS)
    result = {}
    for label, folder in (("sample", SAMPLE), ("public", RELEASE)):
        group = Counter()
        evidence = {"gt_one": Counter(), "le_one": Counter()}
        score = (
            outputs(BEST)
            if folder == RELEASE
            else {r["sample_id"]: r["output"] for r in read(SAMPLE / "task1_grading.json")["samples"]}
        )
        for k, exam, src in grading_inputs(folder):
            if exam["exam_type"] != "multi_problem":
                continue
            if not all(c["compile"] for c in checks(k)):
                group["not_compiled"] += 1
                continue
            state = pass_state(reader[k])
            group[state] += 1
            if state == "blocked" and score[k]["total_score"] > 1:
                group["blocked_total_gt_one"] += 1
            if state == "blocked":
                target = evidence["gt_one" if score[k]["total_score"] > 1 else "le_one"]
                _, body = function(src, "prob1")
                tokens = set(
                    re.findall(
                        r"\b(?:cin|stdin|scanf|ifstream|fstream|freopen|fopen|getline)\b", masked(body)
                    )
                )
                target.update(sorted(tokens))
                target["file_stream_and_getline"] += int(
                    bool(tokens & {"ifstream", "fstream"}) and "getline" in tokens
                )
        result[label] = dict(counts=group, blocked_io=evidence)
    return result


def check_text():
    ground = TRIALS / "Task3_Ground25/predictions.json"
    require(read(ground.parent / "manifest.json")["sha256"] == digest(ground), "Ground25 changed")
    a, b, order = outputs(CONTRAST), outputs(ground), outputs(ORDER)
    _, levels, _ = inputs(RELEASE)
    require(a.keys() == b.keys() == order.keys() == levels.keys(), "Task 3 keys")
    same = [k for k in a if a[k] != b[k] and tags(a[k]) == tags(b[k])]
    require(all(levels[k] == 2 for k in same), "Other levels changed")

    def flags(pred):
        return sum(
            bool(
                audit(pred[k]["feedback"], levels[k], sorted(tags(pred[k])))
                or leakage(pred[k]["feedback"], levels[k])
            )
            for k in same
        )

    controls = CONTROLS + [v for k, v in ADDITIONAL.items() if k.startswith("control")]
    shorter = sum(len(good.split()) < len(bad.split()) for _, good, bad in controls)
    longer = sum(len(good.split()) > len(bad.split()) for _, good, bad in controls)
    return dict(
        control_shorter_correct=shorter,
        control_shorter_wrong=longer,
        control_ties=len(controls) - shorter - longer,
        text_only=len(same),
        order_agreement=sum(tags(order[k]) == tags(a[k]) for k in same),
        flags_contrast=flags(a),
        flags_ground=flags(b),
        distinct_text_pairs=len({(a[k]["feedback"], b[k]["feedback"]) for k in same}),
    )


def groups():
    subset, (a, b) = cohort()
    require(a == b and len(a) == 20, "Different historical diagnostic cohorts")
    result = dict(flagged={}, predicted_only={}, other_compiled={})
    for k, (labels, src) in subset.items():
        if not all(c["compile"] for c in checks(k)):
            continue
        name = "flagged" if k in a else "predicted_only" if ARRAY in labels else "other_compiled"
        result[name][k] = src
    require(result["flagged"].keys() == a, "Missing flagged programs")
    return result


def compare_samples(left, right):
    require(
        left.keys() == right.keys() and all(left[k]["gold"] == right[k]["gold"] for k in left),
        "Bad pairing",
    )
    truth = [r["gold"] for r in left.values()]
    pairs = [(r["V13"], right[k]["V13"]) for k, r in left.items()]
    return dict(
        differing_rows=sum(a != b for a, b in pairs),
        intersection=report_score(truth, [a & b for a, b in pairs]),
        union=report_score(truth, [a | b for a, b in pairs]),
    )


def compare_public(left, right):
    base = outputs(current_files()[1])
    order = outputs(ORDER)
    require(scored_order24()["sha256"] == digest(ORDER), "Order24 mismatch")
    require(order.keys() == base.keys() == left.keys() == right.keys(), "Bad pairing")
    # Isolate the compiler sensitivity of the common rules. Later interventions
    # are frozen, not independently trained or compiled again here.
    delta = {k for k in left if left[k] != right[k]}
    require(all(tags(row) == left[k] for k, row in base.items()), "Historical V13 drift")
    require(all(tags(order[k]) == left[k] for k in delta), "Downstream edits confound comparison")
    kinds = {k: KINDS[exam["exam_id"]] for k, exam, _ in grading_inputs(RELEASE)}
    edits = {kind: Counter() for kind in sorted(set(kinds.values()))}
    support = Counter(j for y in order.values() for j in tags(y))
    removed = Counter()
    for k in sorted(delta):
        for j in sorted(left[k] ^ right[k]):
            edits[kinds[k]][("+" if j in right[k] else "-") + NAMES[j - 1]] += 1
            if j in left[k]:
                removed[j] += 1
    ranges = [bounds(support[j], m) for j, m in removed.items()]
    by_kind = {}
    for kind in edits:
        ids = [k for k in kinds if kinds[k] == kind]
        ys = [tags(order[k]) for k in ids]
        by_kind[kind] = dict(
            n=len(ids),
            multi_label=sum(len(t) > 1 for t in ys),
            empty=sum(not t for t in ys),
            differences=len(set(ids) & delta),
            predicted={name: sum(j in t for t in ys) for j, name in enumerate(NAMES, 1)},
        )
    return dict(
        n=len(base),
        v13_to_order_changes=sum(tags(order[k]) != left[k] for k in left),
        different_rows=len(delta),
        gcc15_relative_to_gcc11=edits,
        order24_support={name: support[i] for i, name in enumerate(NAMES, 1)},
        order24_by_kind=by_kind,
        intersection_removed={NAMES[i - 1]: removed[i] for i in sorted(removed)},
        conditional_gain_cap=sum(r["max_gain"] for r in ranges),
        conditional_loss_cap=sum(r["max_loss"] for r in ranges),
    )


def run():
    require(not PRIVATE, "Development only")
    sets = groups()
    result = dict(task1=check_p1(), task3=check_text(), task2={})
    samples, public = [], []
    for compiler, root in (("gcc11", GCC11), ("gcc15", RUNS)):
        rows, sample = evaluate_sample(root)
        pred, summary = replay_public(root, sets["flagged"])
        samples.append(rows)
        public.append(pred)
        result["task2"][compiler] = dict(sample=sample, public_flagged=summary)
    result["task2"]["sample_comparison"] = compare_samples(*samples)
    result["task2"]["public_comparison"] = compare_public(*public)
    result["task2"]["panel"] = carbon25.run(sets)
    result["task2"]["value_study"] = carbon25.value_study(sets)
    write(OUT, result)
    print(OUT)


if __name__ == "__main__":
    run()
