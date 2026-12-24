"""Grouped Qwen LoRA ablations on training data. No leaderboard data in training."""

import os
from hashlib import sha256
from pathlib import Path
import time

os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
import numpy as np
import torch
from torch.nn import functional as F
from safetensors.torch import save_file, load_file

from src.models import diagnosis24 as base
from src.experiments.evaluate_v5 import metrics, as_sets
from src.grading.refined import write
from src.grading.task2_v5 import evidence_vector, real_rows, synthetic_rows, targets
from src.paths import RESULTS_DIR, RUNS, SAMPLE, SYNTHETIC
from src.probes.paired24 import jobs
from src.probes.reader24 import complete_dates, REPAIRED
from src.probes.training24 import OUT as EXTRA
from src.probes.synthetic_data_generator import ALGO, EDGE, IO
from src.quickcheck import read, require
from src.submission_archive import digest

DEST = RESULTS_DIR / "portable/research24"
SEEDS = (7, 17, 27, 37, 47)
MODES = ("original", "exclude_listB", "fixed", "dense", "masked", "asymmetric")
KINDS = ("list", "arm")


def vector(source, record):
    ev = record["evidence"]
    return evidence_vector(source, ev["probe"], ev["detail"], ev["warnings"])


def prepare():
    real = real_rows(SAMPLE, True)
    syn = synthetic_rows()
    fixed = read(REPAIRED)["rows"]
    extra = read(EXTRA)
    new = []
    overrides = {}
    for r in syn:
        if r["group"] != "syn:listB":
            continue
        key = r["id"]
        src = complete_dates((SYNTHETIC / "programs" / (key + ".cpp")).read_text(encoding="utf8"))
        require(sha256(src.encode()).hexdigest() == fixed[key]["fixed"], "Invalid training source")
        overrides[key] = src
        new.append(dict(r, f=vector(src, fixed[key])))
    for key, kind, src, parent, label, split in jobs():
        if split != "control" or label == "clean":
            continue
        entry = extra[key]
        require(
            entry["source"] == sha256(src.encode()).hexdigest()
            and entry["parent"] == parent
            and label == entry["label"]
            and kind == entry["kind"],
            "Invalid mutation",
        )
        overrides[key] = src
        tag = {"algorithm": ALGO, "boundary": EDGE, "other": IO}[label]
        new.append(
            dict(id=key, kind=kind, group="syn:" + parent, synthetic=True, y={tag}, f=vector(src, entry))
        )
    require((len(real), len(syn), len(new)) == (32, 439, 85), "Changed cohorts")
    return real + syn + new, overrides


def split(rows, mode, kind):
    require(mode in MODES and kind in (*KINDS, None), "Invalid arm")
    train = []
    for i, r in enumerate(rows):
        if r["kind"] == kind:
            continue
        if i < 471:
            if r["group"] != "syn:listB" or mode == "original":
                train.append(i)
        elif i < 511:
            if mode not in ("original", "exclude_listB"):
                train.append(i)
        elif mode in ("dense", "masked", "asymmetric"):
            train.append(i)
    test = [i for i in range(32) if rows[i]["kind"] == kind]
    require(
        len({rows[i]["id"] for i in train}) == len(train)
        and not {rows[i]["group"] for i in train}.intersection(rows[i]["group"] for i in test),
        "Overlap",
    )
    require(all(rows[i]["kind"] != kind for i in train), "Held-out kind in training")
    return train, test


def supervision(rows, mode):
    known = np.ones((len(rows), 10), dtype=bool)
    if mode in ("masked", "asymmetric"):
        for i, r in enumerate(rows):
            if not r["synthetic"]:
                continue
            if i >= 511:
                # Only the planted mechanism is annotated. Its unmodified parent is negative.
                known[i] = False
            elif r["f"]["compile_fail"] or (r["f"]["multi"] and not r["f"]["p1_pass"]):
                # Unobservable downstream behaviours cannot be trusted negatives.
                known[i, [2, 3, 4, 5, 6, 7]] = False
            for tag in r["y"]:
                known[i, tag - 1] = True
    return known


def loss_terms(logits, y, weights, mode):
    pos = (weights * y).sum(0)
    neg = (weights * (1 - y)).sum(0)
    if mode == "asymmetric":
        p = logits.sigmoid()
        q = (p - 0.05).clamp_min(0)
        terms = -y * (1 - p) * F.logsigmoid(logits) - (1 - y) * q.pow(4) * torch.log1p(-q)
    else:
        terms = F.binary_cross_entropy_with_logits(
            logits, y, reduction="none", pos_weight=(neg / (pos + 1)).clamp(1, 8)
        )
    return (terms * weights).mean()


def fit(norm, act, res, targets_, train, known, mode, seed):
    torch.manual_seed(seed)
    model = base.Task2Adapter(norm, act.shape[-1], res.shape[-1], True).cuda()
    a, r, y = act[train], res[train], targets_[train]
    weights = known[train].float()
    weights = weights * 10 / weights.sum(1, keepdim=True).clamp_min(1)
    weights *= torch.tensor([3.0 if i < 32 else 1.0 for i in train], device="cuda")[:, None]
    pos = (weights * y).sum(0)
    neg = (weights * (1 - y)).sum(0)
    with torch.no_grad():
        x = norm(r).mean(1)
        model.center.copy_(x.mean(0))
        model.scale.copy_(x.std(0).clamp_min(0.05))
        model.head.bias.copy_(((pos + 1) / (neg + 1)).log())
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=0.002)
    for _ in range(base.STEPS):
        opt.zero_grad(set_to_none=True)
        loss = loss_terms(model(a, r), y, weights, mode)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
    require(torch.isfinite(loss).item(), "Non-finite loss")
    return model.eval(), pos > 0


def features():
    require(torch.cuda.is_available() and not base.PRIVATE, "Need GPU on public development setup")
    torch.use_deterministic_algorithms(True)
    torch.backends.cuda.matmul.allow_tf32 = False
    base.verify_weights()
    rows, overrides = prepare()
    tok = base.AutoTokenizer.from_pretrained(base.BASE, local_files_only=True)
    net = (
        base.AutoModel.from_pretrained(base.BASE, local_files_only=True, torch_dtype=torch.bfloat16)
        .cuda()
        .eval()
    )
    net.requires_grad_(False)
    a, r = base.extract(net, list(base.sequences(tok, rows[:471], (SAMPLE,))), True)
    c, d = base.extract(
        net,
        list(base.sequences(tok, rows[471:], (), overrides=overrides)),
        True,
        "../research24/augment.safetensors",
    )
    norm = net.norm.float()
    del net
    act, res = torch.cat([a, c]), torch.cat([r, d])
    y = torch.tensor(targets(rows), dtype=torch.float32, device="cuda")
    gold = [r["y"] for r in rows[:32]]
    return rows, norm, act, res, y, gold


def run(out):
    start = time.monotonic()
    rows, norm, act, res, y, gold = features()
    report = dict(
        seed=list(SEEDS),
        steps=base.STEPS,
        model=base.MODEL,
        revision=base.REVISION,
        labels=base.NAMES,
        split="hold one entire assignment family out, real and simulated",
        results={},
    )
    for mode in MODES:
        mask = torch.as_tensor(supervision(rows, mode), device="cuda")
        scores = []
        for seed in SEEDS:
            pred = np.zeros((32, 10), dtype=bool)
            for kind in KINDS:
                train, test = split(rows, mode, kind)
                model, valid = fit(norm, act, res, y, train, mask, mode, seed)
                with torch.no_grad():
                    pred[test] = ((model(act[test], res[test]) >= 0) & valid).cpu().numpy()
            score = metrics(gold, as_sets(pred))
            scores.append(
                {k: score[k] for k in ("macro", "micro", "fp", "fn")}
                | dict(
                    edge_fp=int(pred[:, EDGE - 1].sum()), algo=score["per_label"][base.NAMES[ALGO - 1]]
                )
            )
        means = {
            k: round(float(np.mean([m[k] for m in scores])), 6) for k in ("macro", "micro", "edge_fp")
        }
        report["results"][mode] = dict(mean=means, runs=scores)
        print(mode, means, flush=True)
    # Archive the prespecified candidate, regardless of whether its evaluation improved.
    train, _ = split(rows, "masked", None)
    mask = torch.as_tensor(supervision(rows, "masked"), device="cuda")
    model, valid = fit(norm, act, res, y, train, mask, "masked", SEEDS[0])
    path = out / "partial24.safetensors"
    save_file({k: v.detach().cpu().contiguous() for k, v in model.state_dict().items()}, str(path))
    check = base.Task2Adapter(norm, act.shape[-1], res.shape[-1], True).cuda()
    check.load_state_dict(load_file(str(path)))
    with torch.no_grad():
        torch.testing.assert_close(
            model(act[:32], res[:32]), check.eval()(act[:32], res[:32]), atol=1e-6, rtol=0
        )
    report.update(
        rows=len(train),
        counts=y[train].sum(0).int().tolist(),
        checkpoint_seed=SEEDS[0],
        checkpoint_mode="masked",
        sha256=digest(path),
        public_score=None,
    )
    write(out / "partial24.json", report)
    write(
        out / "environment.json",
        dict(
            torch=str(torch.__version__),
            gpu=torch.cuda.get_device_name(),
            seconds=round(time.monotonic() - start, 2),
            peak_mib=round(torch.cuda.max_memory_allocated() / 2**20, 1),
        ),
    )
    write(
        out / "metrics.json",
        dict(
            metrics={m: s["mean"]["macro"] for m, s in report["results"].items()},
            split=report["split"],
            seed=SEEDS[0],
            metric_definition="mean Macro-F1 across five seeds, ten labels",
        ),
    )


@torch.no_grad()
def infer_saved(out):
    """Report disagreement, never infer a public score from unlabelled submissions."""
    require(not base.PRIVATE and torch.cuda.is_available(), "Public development GPU only")
    torch.use_deterministic_algorithms(True)
    torch.backends.cuda.matmul.allow_tf32 = False
    base.verify_weights()
    base.OUT.mkdir(parents=True, exist_ok=True)
    main = read(DEST / "partial24.json")
    require(main["revision"] == base.REVISION and main["labels"] == base.NAMES, "Unknown model")
    rows = real_rows(base.RELEASE, False)
    order = RESULTS_DIR / "NOP_BAI/01_TOT_NHAT/Task2_Order24_0.3820/predictions.json"
    require(digest(order) == read(DEST / "checks.json")["task2"]["order_sha256"], "Changed Order24")
    prior = {x["sample_id"]: set(x["output"]["taxonomy_error"]) for x in read(order)}
    require(len(rows) == len(prior) == 328 and set(prior) == {r["id"] for r in rows}, "Wrong split")
    tok = base.AutoTokenizer.from_pretrained(base.BASE, local_files_only=True)
    net = (
        base.AutoModel.from_pretrained(base.BASE, local_files_only=True, torch_dtype=torch.bfloat16)
        .cuda()
        .eval()
    )
    seq = list(base.sequences(tok, rows, (base.RELEASE,)))
    a, r = base.extract(net, seq, True, "public.safetensors")
    result = {}
    for name, meta in [("partial24", main), ("exclude_listB", read(DEST / "size24.json"))]:
        path = DEST / (name + ".safetensors")
        require(digest(path) == meta["sha256"], "Changed adapter")
        adapter = base.Task2Adapter(net.norm.float(), a.shape[-1], r.shape[-1], True).cuda()
        adapter.load_state_dict(load_file(str(path)))
        p = adapter.eval()(a, r).sigmoid()
        p[:, torch.tensor(meta["counts"], device="cuda") == 0] = 0.0
        require(torch.isfinite(p).all().item(), "Invalid probabilities")
        values = {row["id"]: v for row, v in zip(rows, p.cpu().tolist(), strict=True)}
        write(out / (name + "_probabilities.json"), values)
        predicted = {
            k: {label for label, x in zip(base.NAMES, v, strict=True) if x >= 0.5}
            for k, v in values.items()
        }
        result[name] = dict(
            rows=len(rows),
            public_score=None,
            changed_rows=sum(prior[k] != v for k, v in predicted.items()),
            added=sum(len(v - prior[k]) for k, v in predicted.items()),
            removed=sum(len(prior[k] - v) for k, v in predicted.items()),
            positives=(p >= 0.5).sum(0).int().tolist(),
        )
    write(out / "inference.json", result)
    print(result)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=RUNS / "experiments/research24/partial")
    parser.add_argument(
        "--infer-only",
        action="store_true",
        help="Check both saved adapters on public data without training",
    )
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    if args.infer_only:
        infer_saved(args.out)
    else:
        run(args.out)
