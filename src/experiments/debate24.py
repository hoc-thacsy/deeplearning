"""Offline checks for the Codex / Gemini review. Does not send requests or write submissions."""

from collections import Counter
from itertools import product
import json
from unittest.mock import patch

import numpy as np
from sklearn.model_selection import LeaveOneGroupOut

from claude.task1_v4 import score as v4
from claude.task1_v6 import score as v6
from src.experiments.evaluate_v5 import as_sets, metrics
from src.experiments.grade24 import ARCHIVE, BEST, gate
from src.experiments.review24 import exhaustive
from src.experiments.task3_v18 import inputs
from src.grading.evidence import features
from src.grading.refined import write
from src.grading.task2_v5 import LABELS, Model, matrix, real_rows, synthetic_rows, targets
from src.models.joint_llm import PRIVATE
from src.paths import RELEASE, RESULTS_DIR, RUNS, SAMPLE
from src.probes.task1_recheck import grading_inputs
from src.quickcheck import grading, read, require
from src.submission_archive import digest

FILES = RESULTS_DIR / "NOP_BAI"
PORTABLE = RESULTS_DIR / "portable/diagnosis24"
STATIC = (
    "blank",
    "commented",
    "loops",
    "nested_loop",
    "functions",
    "lines",
    "pow_call",
    "file_literal",
    "size_literal20",
    "magic_values",
    "static_array",
    "stoi_use",
)
CONTROL = {"A2": "A", "A3": "B", "A4": "A", "A6": "A"}


def outputs(path):
    data = read(path)
    result = {r["sample_id"]: r["output"] for r in data}
    require(len(result) == len(data), "Duplicate record")
    return result


def checks(k):
    return [read(folder / "rl/tests" / (k + ".json")) for folder in (RUNS, RUNS / "experiments/gcc11")]


def task1():
    gold = {r["sample_id"]: r["output"] for r in read(SAMPLE / "task1_grading.json")["samples"]}
    old = outputs(RUNS / "experiments/task1_v15/sample.json")
    predictions = {"v4": [], "v6": [], "gate24": []}
    y, blocked_scores = [], []
    for k, exam, src in grading_inputs(SAMPLE):
        pair = checks(k)
        multi = exam["exam_type"] == "multi_problem"
        a = v4(multi, src, pair[0], old[k])[0]
        b = v6(multi, src, pair[0], old[k])[0]
        g, state = gate(exam, src, pair, a)
        y.append(gold[k]["total_score"])
        if state == "blocked":
            blocked_scores.append(y[-1])
        for key, row in zip(predictions, (a, b, g), strict=True):
            predictions[key].append(row["total_score"])
    require(len(y) == len(gold) == 32, "Unexpected sample size")
    prior = outputs(FILES / "01_TOT_NHAT/Task1_V15_0.9180/predictions.json")
    archive = read(ARCHIVE)
    versions = {"v4": (v4, "claude.hieu_chuan.done"), "v6": (v6, "claude.task1_v6.done")}
    actual = {}
    for key in versions:
        item = archive["Task1_Claude_" + key.upper()]
        path = RESULTS_DIR / item["file"]
        require(item["sha256"] == digest(path), "Changed archive")
        actual[key] = outputs(path)
    require(outputs(BEST) == actual["v4"], "Base mismatch")
    groups, fields = Counter(), Counter()
    effects = {key: Counter() for key in versions}
    for k, exam, src in grading_inputs(RELEASE):
        multi = exam["exam_type"] == "multi_problem"
        pair = checks(k)
        _, state = gate(exam, src, pair, actual["v4"][k])
        groups[state] += 1
        if state == "agree":
            f = [features(src, run, None)["data"][2] == 1 for run in pair]
            fields["both" if all(f) else "neither" if not any(f) else "one"] += 1
        for key, (predict, signal) in versions.items():
            base = predict(multi, src, pair[0], prior[k])[0]
            require(base == actual[key][k], "Could not reproduce " + key)
            if state != "blocked":
                continue
            # Keep V15, P1 and all raw traces fixed. Mask just the later-function feature.
            with patch(signal, return_value=[]):
                masked = predict(multi, src, pair[0], prior[k])[0]
            if base != masked:
                effects[key][f"{base['total_score']}->{masked['total_score']}"] += 1
    require(sum(groups.values()) == 328, "Unexpected Task 1 count")
    return dict(
        sample={k: grading(y, p) for k, p in predictions.items()},
        blocked_sample_scores=sorted(blocked_scores),
        public=groups,
        fields_among_agree=fields,
        masking_later_functions_on_blocked=effects,
    )


def upper(p, m, k, previous_tp=0):
    """Max possible macro delta for one label, conditional on at least previous_tp old hits.

    For fixed D=p+gold_count, gain falls with old hits. With old hits a, the
    derivative in D can change sign if k<m. Enumerate feasible counts instead.
    """
    require(0 < p and 0 < m and p + m <= 328 and 0 <= k <= m and 0 <= previous_tp <= p, "Invalid counts")
    return max(
        (2 * (a + k) / (p + m + t) - 2 * a / (p + t)) / 10
        for a in range(previous_tp, p + 1)
        for t in range(a + k, a + k + 328 - p - m + 1)
    )


def focus_limits():
    additions = read(FILES / "02_THU_NGHIEM/Task2_Focus24/manifest.json")["additions"]
    require(
        additions == {LABELS[3]: dict(before=20, added=3), LABELS[8]: dict(before=11, added=2)},
        "Changed Focus24",
    )
    grid = {
        f"{i}+{j}": round(upper(20, 3, i) + upper(11, 2, j), 7) for i, j in product(range(4), range(3))
    }
    return dict(macro_upper_delta_by_correct_loop_and_hard=grid)


def prefix_control():
    """Test the proposed reference solution against every legal nonempty prefix pair."""
    total = wrong = 0
    for text, (gold,) in exhaustive():
        a, b = text.split()
        proposed = min(a + b, b + a)
        require(gold == min(a[:i] + b[0] for i in range(1, len(a) + 1)), "Prefix inconsistency")
        wrong += int(proposed != gold)
        total += 1
    return dict(total=total, proposed_wrong=wrong)


def task2():
    syn = synthetic_rows()
    real = real_rows(SAMPLE, True)
    require((len(syn), len(real)) == (439, 32), "Unexpected splits")
    rows = syn + real
    keys, x = matrix(rows)
    y = targets(rows)
    n = len(syn)
    groups = np.array([r["group"] for r in syn])
    require(len(set(groups)) == 15, "Unexpected parent count")
    kinds = np.array([r["kind"] for r in rows])
    folds = {
        "parent_oof": list(LeaveOneGroupOut().split(x[:n], groups=groups)),
        "synthetic_to_real": [(np.arange(n), np.arange(n, len(rows)))],
        "leave_kind_out": [
            (np.flatnonzero(kinds != kind), np.flatnonzero(kinds[n:] == kind) + n)
            for kind in sorted(set(kinds[n:]))
        ],
    }
    results = {}
    for protocol, splits in folds.items():
        test = np.arange(n) if protocol == "parent_oof" else np.arange(n, len(rows))
        require(np.array_equal(np.sort(np.concatenate([b for _, b in splits])), test), "Bad partition")
        gold = [rows[i]["y"] for i in test]
        summary = {}
        for key, features_ in (("syntax", x[:, [keys.index(k) for k in STATIC]]), ("full", x)):
            probs = np.zeros_like(y, dtype=float)
            for tr, te in splits:
                require(not set(tr).intersection(te), "Split overlap")
                model = Model().fit(features_[tr], y[tr], real_mask=tr >= n)
                probs[te] = model.proba(features_[te])
            summary[key] = metrics(gold, as_sets(probs[test] >= 0.5))
        summary["rules_v5_dev"] = metrics(gold, [rows[i]["rule"] for i in test])
        results[protocol] = {
            key: {k: r[k] for k in ("macro", "micro", "fp", "fn")} for key, r in summary.items()
        }
    support = {
        name: dict(
            synthetic=int(y[:n, j].sum()),
            real=int(y[n:, j].sum()),
            parents=len(set(groups[y[:n, j] == 1])),
        )
        for j, name in enumerate(LABELS)
    }
    return dict(support=support, metrics=results, focus=focus_limits(), prefix_control=prefix_control())


def decode(text, reverse):
    body = text.strip().removeprefix("```json").removesuffix("```").strip()
    data = json.loads(body)
    require(
        set(data) == {f"A{i}" for i in range(1, 7)} and set(data.values()) <= {"A", "B", "T"},
        "Unexpected comparison",
    )
    return {k: {"A": "B", "B": "A", "T": "T"}[v] if reverse else v for k, v in data.items()}


def blind_pairs(calls):
    results = {}
    for i in range(2):
        pair = [calls[f"blind{i}{j}"] for j in (0, 1)]
        require(
            all(r["finish"] == "STOP" and r["version"] == pair[0]["version"] for r in pair),
            "Inconsistent review",
        )
        a, b = [json.loads(r["prompt"].splitlines()[-1]) for r in pair]
        require(a == [dict(row, A=row["B"], B=row["A"]) for row in b], "Not matched A/B pairs")
        first, swapped = [decode(r["text"], j) for j, r in enumerate(pair)]
        results[pair[0]["version"]] = dict(
            first=first,
            reverse_normalized=swapped,
            consistent=sum(first[k] == swapped[k] for k in first),
            controls_correct_both=sum(first[k] == swapped[k] == v for k, v in CONTROL.items()),
        )
    return results


def task3(calls):
    _, levels, _ = inputs(RELEASE)
    contrast = outputs(FILES / "01_TOT_NHAT/Task3_Contrast_0.5305/predictions.json")
    brief = outputs(FILES / "02_THU_NGHIEM/Task3_Brief24/predictions.json")
    require(len(contrast) == 328 and contrast.keys() == brief.keys() == levels.keys(), "Task 3 IDs")
    changed = [k for k in contrast if contrast[k] != brief[k]]
    require(
        all(
            levels[k] == 1 and contrast[k]["taxonomy_error"] == brief[k]["taxonomy_error"] == []
            for k in changed
        ),
        "Unexpected Brief24 change",
    )
    counts = {}
    for name in ("01_TOT_NHAT/Task2_Order24_0.3820", "02_THU_NGHIEM/Task2_Focus24"):
        diagnostic = outputs(FILES / name / "predictions.json")
        require(diagnostic.keys() == contrast.keys(), "Task 2 and 3 IDs")
        counts[name.split("/")[-1]] = Counter(
            levels[k]
            for k in contrast
            if set(contrast[k]["taxonomy_error"]) != set(diagnostic[k]["taxonomy_error"])
        )
    return dict(
        brief_text_changes=len(changed),
        label_disagreements_by_level=counts,
        synthetic_pairs=blind_pairs(calls),
    )


def run():
    require(not PRIVATE, "This review is limited to the sample and public releases")
    calls = read(PORTABLE / "debate.json")["calls"]
    result = dict(
        task1=task1(),
        task2=task2(),
        task3=task3(calls),
        calls=len(calls),
        reported_tokens=sum(c["tokens"]["totalTokenCount"] for c in calls.values()),
    )
    write(PORTABLE / "debate_checks.json", result)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    run()
