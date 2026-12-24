"""Exploratory checks on two held-out assignment families, without tuning on dev scores."""

import numpy as np
import torch

from src.grading.refined import write
from src.grading.task2_v5 import Model, matrix, rules_matrix
from src.models.partial24 import DEST, SEEDS, KINDS, features, fit, split, supervision, metrics, as_sets
from src.probes.synthetic_data_generator import ALGO
from src.probes.ties24 import OUT as TIES
from src.quickcheck import require, read


def run():
    rows, norm, a, r, y, gold = features()
    controls = {
        k for k, v in read(TIES).items() if v["split"] == "control" and v["verified"] and v["edits"] == 1
    }
    skip = {
        j
        for j, row in enumerate(rows)
        if row["synthetic"] and row["kind"] == "name" and row["id"] in controls and row["y"] == {ALGO}
    }
    require(len(skip) == 3 and all(j >= 511 for j in skip), "Wrong simulation set")
    _, x = matrix(rows)
    target = y.cpu().numpy()
    references = read(DEST / "partial24.json")["results"]
    rules = rules_matrix(rows[:32]).astype(bool)
    report = {}

    def score(pred):
        values = metrics(gold, as_sets(pred))
        return {k: values[k] for k in ("macro", "micro", "fp", "fn")}

    def lora(mode, remove=False):
        known = supervision(rows, mode)
        if remove:
            require(known[list(skip)].sum() == len(skip), "Confident labels would be lost")
            known[list(skip), ALGO - 1] = False
        mask = torch.as_tensor(known, device="cuda")
        probs = np.zeros((len(SEEDS), 32, 10))
        results = []
        for j, seed in enumerate(SEEDS):
            for kind in KINDS:
                tr, te = split(rows, mode, kind)
                train = [i for i in tr if known[i].any()]
                require(len(train) == len(tr) - (len(skip) if remove else 0), "Invalid ablation")
                m, v = fit(norm, a, r, y, train, mask, mode, seed)
                with torch.no_grad():
                    probs[j, te] = (m(a[te], r[te]).sigmoid() * v).cpu().numpy()
            results.append(score(probs[j] >= 0.5))
            if not remove:
                require(results[-1]["macro"] == references[mode]["runs"][j]["macro"], "Reference drift")
        report[mode + ("_skip_ties" if remove else "")] = dict(
            runs=results,
            mean={k: round(float(np.mean([p[k] for p in results])), 6) for k in ("macro", "micro")},
        )
        return probs

    for mode in ("original", "fixed", "exclude_listB"):
        lr = np.zeros((32, 10))
        for kind in KINDS:
            tr, te = split(rows, mode, kind)
            fitted = Model().fit(x[tr], target[tr], real_mask=np.array(tr) < 32)
            lr[te] = fitted.proba(x[te])
        report["lr_" + mode] = score(lr >= 0.5)
    lora("masked")
    lora("masked", True)
    q = lora("exclude_listB")
    report["probability_mean"] = score((lr + q.mean(0)) >= 1)
    agree = np.all((q >= 0.5) == (lr >= 0.5), axis=0)
    result = np.where(agree, lr >= 0.5, rules)
    report["rules_v5"] = score(rules)
    report["rules_unanimous"] = dict(**score(result), edits=int((result != rules).sum()))
    write(DEST / "transfer24.json", dict(results=report, seed=list(SEEDS), public_score=None))
    print(report)


if __name__ == "__main__":
    run()
