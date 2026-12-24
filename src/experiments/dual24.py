"""Paired Task 2 transfer experiment on permitted training data only, no public inference."""

import numpy as np
import torch
from torch import nn
from torch.nn.functional import binary_cross_entropy_with_logits

from src.experiments.evaluate_v5 import as_sets, metrics
from src.grading.refined import write
from src.grading.task2_v5 import matrix, real_rows, synthetic_rows, targets
from src.paths import RESULTS_DIR, SAMPLE
from src.quickcheck import require

SEEDS = (7, 17, 27, 37, 47)
STEPS = 80
MODES = ("real", "pooled", "dual", "dual_shuffled")
OUT = RESULTS_DIR / "portable/diagnosis24/dual24.json"


def objective(labels):
    pos = labels.sum(0)
    weight = ((len(labels) - pos) / pos.clamp_min(1)).clamp_min(1)

    def loss(logits):
        return binary_cross_entropy_with_logits(logits, labels, pos_weight=weight)

    return loss


def fit(x, y, tr, aux, test, seed, mode):
    require(mode in MODES, "Invalid experiment")
    require(not (set(tr) & set(test) or set(aux) & set(test) or set(tr) & set(aux)), "Split overlap")
    # Same input scaling, primary head and training budget across all four arms.
    torch.manual_seed(seed)
    z = ((x - x[tr].mean(0)) / x[tr].std(0, unbiased=False).clamp_min(0.05)).clamp(-5, 5)
    hidden = nn.Sequential(nn.Linear(z.shape[1], 24), nn.ReLU())
    primary = nn.Linear(24, 10)
    secondary = nn.Linear(24, 10)
    params = nn.ModuleList([hidden, primary, secondary])
    opt = torch.optim.AdamW(params.parameters(), lr=0.01, weight_decay=0.01)
    supervised = objective(y[tr])
    # Shuffle entire multi-label vectors, preserving label frequencies and co-occurrence.
    shuffled = np.random.default_rng(seed).permutation(aux) if mode == "dual_shuffled" else aux
    side = objective(y[shuffled])
    for _ in range(STEPS):
        opt.zero_grad()
        loss = supervised(primary(hidden(z[tr])))
        if mode != "real":
            head = primary if mode == "pooled" else secondary
            loss = loss + 0.5 * side(head(hidden(z[aux])))
        loss.backward()
        opt.step()
    with torch.no_grad():
        # Common policy across arms. Never activate a label absent from the real training fold.
        return ((primary(hidden(z[test])) >= 0) & (y[tr].sum(0) > 0)).numpy()


def run():
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    sample = real_rows(SAMPLE, True)
    syn = synthetic_rows()
    rows = sample + syn
    require((len(sample), len(syn)) == (32, 439), "Unexpected split")
    x = torch.tensor(matrix(rows)[1], dtype=torch.float32)
    y = torch.tensor(targets(rows), dtype=torch.float32)
    out = dict(
        torch=str(torch.__version__), steps=STEPS, seeds=SEEDS, features=x.shape[1], folds={}, metrics={}
    )
    folds = []
    for kind in sorted({r["kind"] for r in sample}):
        train = [i for i, r in enumerate(sample) if r["kind"] != kind]
        test = [i for i, r in enumerate(sample) if r["kind"] == kind]
        aux = [i for i, r in enumerate(rows) if r["synthetic"] and r["kind"] != kind]
        folds.append((train, aux, test))
        out["folds"][kind] = dict(
            train=len(train), aux=len(aux), test=len(test), real_positive=y[train].sum(0).int().tolist()
        )
    require(sorted(i for _, _, te in folds for i in te) == list(range(len(sample))), "Invalid folds")
    for mode in MODES:
        runs = []
        for seed in SEEDS:
            pred = np.zeros((len(sample), 10), dtype=bool)
            for tr, aux, test in folds:
                pred[test] = fit(x, y, tr, aux, test, seed, mode)
            m = metrics([r["y"] for r in sample], as_sets(pred))
            runs.append({k: m[k] for k in ("macro", "micro", "fp", "fn")})
        out["metrics"][mode] = dict(
            mean={k: round(float(np.mean([r[k] for r in runs])), 5) for k in ("macro", "micro")},
            runs=runs,
        )
        print(mode, out["metrics"][mode]["mean"], flush=True)
    write(OUT, out)


if __name__ == "__main__":
    run()
