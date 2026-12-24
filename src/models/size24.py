"""Exploratory matched-size controls after the first six-arm LoRA experiment."""

from src.models import partial24 as study
from src.models.partial24 import base, SEEDS, fit, split, supervision, metrics, as_sets
from src.grading.task2_v5 import synthetic_rows, real_rows, targets
from src.paths import RUNS, SAMPLE
from src.quickcheck import read, require
from src.grading.refined import write
from src.submission_archive import digest
from safetensors.torch import save_file, load_file
import torch
import numpy as np
from pathlib import Path
import argparse


def training(rows, kind, scope, draw):
    tr, te = split(rows, "original", kind)
    if kind == "list":
        require(all(rows[i]["group"] != "syn:listB" for i in tr), "Unexpected listB")
        return tr, te
    pool = [
        i
        for i in tr
        if rows[i]["synthetic"]
        and rows[i]["group"] != "syn:listB"
        and (scope == "random" or rows[i]["group"] == "syn:listA")
    ]
    removed = set(np.random.default_rng(draw).choice(pool, 40, replace=False))
    keep = [i for i in tr if i not in removed]
    require(
        len(keep) == len(split(rows, "exclude_listB", kind)[0])
        and sum(rows[i]["group"] == "syn:listB" for i in keep) == 40,
        "Unmatched control",
    )
    return keep, te


def run(out):
    require(not base.PRIVATE and torch.cuda.is_available(), "GPU development only")
    torch.use_deterministic_algorithms(True)
    torch.backends.cuda.matmul.allow_tf32 = False
    base.verify_weights()
    rows = real_rows(SAMPLE, True) + synthetic_rows()
    tok = base.AutoTokenizer.from_pretrained(base.BASE, local_files_only=True)
    net = (
        base.AutoModel.from_pretrained(base.BASE, local_files_only=True, torch_dtype=torch.bfloat16)
        .cuda()
        .eval()
    )
    net.requires_grad_(False)
    a, r = base.extract(net, list(base.sequences(tok, rows, (SAMPLE,))), True)
    norm = net.norm.float()
    del net
    y = torch.tensor(targets(rows), dtype=torch.float32, device="cuda")
    mask = torch.as_tensor(supervision(rows, "original"), device="cuda")
    gold = [r["y"] for r in rows[:32]]
    ref = read(study.DEST / "partial24.json")["results"]

    def predict(tr, te, seed):
        m, valid = fit(norm, a, r, y, tr, mask, "original", seed)
        with torch.no_grad():
            return ((m(a[te], r[te]) >= 0) & valid).cpu().numpy()

    tr, te = split(rows, "original", "list")
    fixed = {s: predict(tr, te, s) for s in SEEDS}
    report = {}
    for scope in ("original", "exclude_listB", "listA", "random"):
        draws = range(100, 110) if scope in ("random", "listA") else [0]
        results = []
        for draw in draws:
            arm, ids = training(rows, "arm", scope, draw) if draw else split(rows, scope, "arm")
            scores = []
            for j, s in enumerate(SEEDS):
                pred = np.zeros((32, 10), dtype=bool)
                pred[te] = fixed[s]
                pred[ids] = predict(arm, ids, s)
                measured = metrics(gold, as_sets(pred))["macro"]
                if not draw:
                    require(abs(measured - ref[scope]["runs"][j]["macro"]) < 1e-6, "Changed reference")
                scores.append(measured)
            results.append(dict(draw=draw, mean=round(float(np.mean(scores)), 6), runs=scores))
        means = [r["mean"] for r in results]
        report[scope] = dict(
            mean=round(float(np.mean(means)), 6), min=min(means), max=max(means), draws=results
        )
        print(scope, min(means), max(means), report[scope]["mean"], flush=True)
    tr, _ = split(rows, "exclude_listB", None)
    model, _ = fit(norm, a, r, y, tr, mask, "original", SEEDS[0])
    path = out / "exclude_listB.safetensors"
    save_file({k: v.detach().cpu().contiguous() for k, v in model.state_dict().items()}, str(path))
    check = base.Task2Adapter(norm, a.shape[-1], r.shape[-1], True).cuda()
    check.load_state_dict(load_file(str(path)))
    with torch.no_grad():
        torch.testing.assert_close(model(a[:32], r[:32]), check.eval()(a[:32], r[:32]), atol=1e-6, rtol=0)
    write(
        out / "size24.json",
        dict(
            results=report,
            seed=SEEDS[0],
            sha256=digest(path),
            rows=len(tr),
            counts=y[tr].sum(0).int().tolist(),
            public_score=None,
        ),
    )
    write(
        out / "metrics.json",
        dict(
            metrics={m: v["mean"] for m, v in report.items()},
            split="kind",
            seed=SEEDS[0],
            metric_definition="Ten-label Macro-F1, 5 seeds",
        ),
    )
    write(out / "environment.json", dict(torch=str(torch.__version__), gpu=torch.cuda.get_device_name()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=RUNS / "experiments/research24/size")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    run(args.out)
