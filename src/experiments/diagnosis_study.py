"""Measure the effect of Task 3 label fusion on two held-out exam types."""
import argparse
import platform
from pathlib import Path
from unittest.mock import patch

import numpy as np
import sklearn

from src.experiments.evaluate_v5 import as_sets, fit_predict, metrics
from src.grading import refined, task2_v5
from src.paths import RUNS, SAMPLE
from src.quickcheck import read, require

STUDY = RUNS / "experiments/rank_study"


def export_features():
    """Save only the feature matrices, rule decisions and known training labels."""
    for compiler, root in (("gcc11", RUNS/"experiments/gcc11"), ("gcc15", RUNS)):
        with patch.multiple(refined, WORK=root/"rl", OUT=root/"refined", ROOT=root/"task2_v2"), \
                patch.object(task2_v5, "SYN", root/"v5/synthetic"):
            sample = task2_v5.real_rows(SAMPLE, True)
            synth = task2_v5.synthetic_rows()
        require(len(sample) == 32 and len(synth) == 439, "Unexpected sample or synthetic data")
        data = [dict(f=r["f"], rule=sorted(r["rule"]), y=sorted(r["y"]), kind=r["kind"],
                     synthetic=r["synthetic"]) for r in sample + synth]
        refined.write(STUDY / f"data/{compiler}.json", data)


def label_sets(probs, rules, threshold):
    additions = as_sets(probs >= threshold) if threshold is not None else [set() for _ in rules]
    return [(set(rule) | extra) - {7} for rule,extra in zip(rules, additions, strict=True)]


def evaluate(rows):
    real = [r for r in rows if not r["synthetic"]]
    synth = [r for r in rows if r["synthetic"]]
    kinds = sorted({r["kind"] for r in real})
    require(kinds == ["arm", "list"], "Wrong exam groups")
    variants = {"baseline": .8, "strict": .95, "rules": None}
    groups, gold, out = {}, [], {key:[] for key in variants}
    for kind in kinds:
        test = [r for r in real if r["kind"] == kind]
        train = synth + [r for r in real if r["kind"] != kind]
        prob = fit_predict(train, test)
        target = [r["y"] for r in test]
        gold.extend(target)
        groups[kind] = {"n":len(test)}
        for name,t in variants.items():
            predictions = label_sets(prob, [r["rule"] for r in test], t)
            out[name].extend(predictions)
            groups[kind][name] = metrics(target, predictions)["sample_f1"]
    groups["all"] = {name:metrics(gold, p) for name,p in out.items()}
    return groups


def run(folder, compiler, dest):
    result = evaluate(read(folder/f"data/{compiler}.json"))
    summary = {f"{key}_{metric}":v[metric] for key,v in result["all"].items()
               for metric in ("sample_f1", "exact", "fp", "fn")}
    refined.write(dest/"scores.json", result)
    refined.write(dest/"metrics.json", dict(metrics=summary, split="leave_one_real_exam_out",
                  seed=42, metric_definition="Mean label F1 over 32 programs, both empty = 1"))
    refined.write(dest/"environment.json", dict(python=platform.python_version(),
                  sklearn=sklearn.__version__, numpy=np.__version__, compiler_cache=compiler))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export", action="store_true")
    parser.add_argument("--compiler", choices=["gcc11", "gcc15"])
    parser.add_argument("--study", type=Path, default=STUDY)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.export:
        export_features()
    elif args.compiler:
        run(args.study, args.compiler, args.out or args.study/"results"/args.compiler)
    else:
        parser.error("Choose --export or --compiler")
