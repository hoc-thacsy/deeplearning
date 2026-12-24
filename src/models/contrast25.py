"""Cross-family study of contrastive projections. No public inputs, levels or feedback."""

import os

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
import torch
from torch.nn import functional as F
import numpy as np

from src.experiments.evaluate_v5 import as_sets, metrics
from src.grading.task2_v5 import matrix, Model, targets, real_rows, synthetic_rows
from src.models import diagnosis24 as base
from src.paths import SAMPLE, RESULTS_DIR
from src.grading.refined import write
from src.quickcheck import require

DEST = RESULTS_DIR / "portable/next25"
SEEDS = (7, 17, 27, 37, 47)


def project(x, train, seed, mode):
    if mode == "raw":
        return x
    torch.manual_seed(seed)
    x = torch.tensor(x, dtype=torch.float32)
    z = ((x - x[train].mean(0)) / x[train].std(0).clamp_min(0.05)).clamp(-5, 5)
    model = torch.nn.Linear(z.shape[1], 64)
    if mode != "random":
        opt = torch.optim.AdamW(model.parameters(), lr=0.002)
        for _ in range(5):
            order = torch.tensor(train)[torch.randperm(len(train))]
            for batch in order.split(64):
                v = z[batch]
                left = F.normalize(model(F.dropout(v, p=0.15)), dim=1)
                right = F.normalize(model(F.dropout(v, p=0.15)), dim=1)
                indices = torch.arange(len(v))
                if mode == "shuffled":
                    right = right.roll(1, 0)
                sim = left @ right.T / 0.1
                loss = (F.cross_entropy(sim, indices) + F.cross_entropy(sim.T, indices)) / 2
                opt.zero_grad()
                loss.backward()
                opt.step()
    return F.normalize(model(z).detach(), dim=1).numpy()


def run():
    require(not base.PRIVATE and torch.cuda.is_available(), "GPU development only")
    torch.use_deterministic_algorithms(True)
    torch.set_num_threads(1)
    torch.backends.cuda.matmul.allow_tf32 = False
    base.verify_weights()
    rows = real_rows(SAMPLE, True) + synthetic_rows()
    require(len(rows) == 471, "Unexpected training set")
    tok = base.AutoTokenizer.from_pretrained(base.BASE, local_files_only=True)
    net = (
        base.AutoModel.from_pretrained(base.BASE, local_files_only=True, torch_dtype=torch.bfloat16)
        .cuda()
        .eval()
    )
    _, r = base.extract(net, list(base.sequences(tok, rows, (SAMPLE,))), True)
    with torch.no_grad():
        x = net.norm.float()(r).mean(1).cpu().numpy()
    ev = matrix(rows)[1]
    y = targets(rows)
    report = dict(seeds=SEEDS, projection_epochs=5, features=x.shape[1], results={})
    for mode in ("gcc", "raw", "random", "paired", "shuffled", "paired_gcc"):
        scores = []
        for seed in SEEDS if mode not in ("gcc", "raw") else [SEEDS[0]]:
            pred = np.zeros((32, 10), dtype=bool)
            for kind in ("arm", "list"):
                train = [i for i, row in enumerate(rows) if row["kind"] != kind]
                test = [i for i, row in enumerate(rows[:32]) if row["kind"] == kind]
                require(
                    not {rows[i]["group"] for i in train}.intersection(rows[i]["group"] for i in test),
                    "Overlap",
                )
                feat = ev if mode == "gcc" else project(x, train, seed, mode)
                if mode == "paired_gcc":
                    feat = np.column_stack((ev, feat))
                m = Model().fit(feat[train], y[train], real_mask=np.array(train) < 32)
                pred[test] = m.proba(feat[test]) >= 0.5
            stats = metrics([r["y"] for r in rows[:32]], as_sets(pred))
            scores.append({key: stats[key] for key in ("macro", "micro", "fp", "fn")})
        summary = {k: round(float(np.mean([s[k] for s in scores])), 6) for k in ("macro", "micro")}
        report["results"][mode] = dict(mean=summary, scores=scores)
        print(mode, summary, flush=True)
    write(DEST / "contrast.json", report)


if __name__ == "__main__":
    run()
