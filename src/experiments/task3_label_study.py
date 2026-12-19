"""Test pruning secondary labels with cross-compiler agreement and grouped splits."""
from collections import Counter
import argparse
from pathlib import Path
from unittest.mock import patch

from src.experiments.evaluate_v5 import fit_predict, metrics
from src.grading import refined, task2_v5
from src.grading.refined import write
from src.paths import RUNS, SAMPLE
from src.quickcheck import read, require

POLICIES = {"v9b": .8, "strict": .95, "primary": None}


def labels(rule, probabilities, threshold):
    out = set(rule)
    if threshold is not None:
        out.update(i for i, p in enumerate(probabilities, 1) if p >= threshold)
    return out - {7}


def keep(primary, secondary, threshold):
    # Always keep a diagnosis if neither compiler can identify a primary cause by rule.
    baseline = labels(*primary, .8)
    if not labels(*primary, None) or labels(*secondary, .8) != baseline:
        return baseline
    result = labels(*primary, threshold)
    return result if labels(*secondary, threshold) == result else baseline


def focused(primary, secondary, threshold):
    before = labels(*primary, .8)
    return (before - {4, 8}) | keep(primary, secondary, threshold)


def split_scores(data, groups, synthetic, policy=keep):
    keys = sorted({g for g, r in zip(groups, data[0], strict=True) if r["synthetic"] == synthetic})
    require(len(keys) == (15 if synthetic else 2), "Wrong number of groups")
    truth, preds, by_group = [], {k: [] for k in POLICIES}, {}
    for group in keys:
        test = [i for i, g in enumerate(groups) if g == group]
        train = [i for i, g in enumerate(groups) if g != group]
        require(all(data[0][i]["synthetic"] == synthetic for i in test), "Mixed groups")
        probs = [fit_predict([r[i] for i in train], [r[i] for i in test]) for r in data]
        gold = [set(data[0][i]["y"]) for i in test]
        truth.extend(gold)
        by_group[group] = {}
        for name, threshold in POLICIES.items():
            pred = [policy(*[(rows[i]["rule"], p[j]) for rows, p in zip(data, probs)], threshold)
                    for j, i in enumerate(test)]
            preds[name].extend(pred)
            by_group[group][name] = metrics(gold, pred)["sample_f1"]
    summary = {}
    for name, pred in preds.items():
        scores = metrics(truth, pred)
        removed = Counter(tag for old, new in zip(preds["v9b"], pred) for tag in old - new)
        changed = sum(old != new for old, new in zip(preds["v9b"], pred))
        summary[name] = dict(scores=scores, changed=changed, removed=removed)
    return dict(n=len(truth), by_group=by_group, summary=summary)


def export(study):
    """Recompute paired feature data in a fresh output directory for replication."""
    groups, order = [], []
    for compiler, root in (("gcc11", RUNS/"experiments/gcc11"), ("gcc15", RUNS)):
        with patch.multiple(refined, WORK=root/"rl", OUT=root/"refined", ROOT=root/"task2_v2"), \
                patch.object(task2_v5, "SYN", root/"v5/synthetic"):
            real = task2_v5.real_rows(SAMPLE, True)
            synthetic = task2_v5.synthetic_rows()
        rows = real + synthetic
        order.append([r["id"] for r in rows])
        groups.append(["exam:"+r["kind"] for r in real] + [r["group"] for r in synthetic])
        write(study/f"data/{compiler}.json",
              [dict(f=r["f"], rule=sorted(r["rule"]), y=sorted(r["y"]), kind=r["kind"],
                    synthetic=r["synthetic"]) for r in rows])
    require(order[0] == order[1] and groups[0] == groups[1], "Paired observations differ")
    write(study/"data/v10_groups.json", groups[0])


def run(study, out, policy=keep):
    data = [read(study / f"data/{c}.json") for c in ("gcc11", "gcc15")]
    groups = read(study / "data/v10_groups.json")
    require(len(data[0]) == len(data[1]) == len(groups) == 471, "Missing groups")
    require(all(a[k] == b[k] for a, b in zip(*data) for k in ("kind", "y", "synthetic")),
            "Sample or label order differs")
    results = {part: split_scores(data, groups, part == "synthetic", policy) for part in ("real", "synthetic")}
    scores = {part+"_"+name: v["scores"]["sample_f1"] for part in results
              for name, v in results[part]["summary"].items()}
    write(out/"scores.json", results)
    write(out/"metrics.json", dict(metrics=scores, seed=42, split="by real exam or synthetic seed",
                                   metric_definition="Per-sample mean label F1, empty/empty=1"))
    print(scores)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=RUNS/"experiments/task3_v10/evaluation")
    folder = ap.parse_args().out
    export(folder)
    run(folder, folder/"all", keep)
    run(folder, folder/"focused", focused)
