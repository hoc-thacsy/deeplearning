"""GPU LoRA for Task 2. A linear probe is the paired baseline.

Freeze all but a low-rank delta on Qwen's last MLP down projection. Cache
the two inputs to the residual update, not a dataset-dependent normalisation.
The same frozen features can be reused in disjoint training folds.
"""

import argparse
import hashlib
import json
import os
import time
from importlib.metadata import version

os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
import torch
from safetensors.torch import load_file, save_file
from torch.nn import functional as F
from transformers import AutoModel, AutoTokenizer

from src.experiments.evaluate_v5 import metrics
from src.grading.refined import write
from src.grading.task2_v5 import real_rows, synthetic_rows, targets
from src.models.finetune_task2 import (
    BASE,
    MODEL,
    REVISION,
    SHA,
    POOL,
    Task2Adapter,
    verify_weights,
)
from src.models.joint_llm import PRIVATE, SPEC, clean
from src.models.llm_multilabel import summary
from src.paths import RELEASE, RESULTS_DIR, RUNS, SAMPLE, SYNTHETIC
from src.probes.synthetic_data_generator import NAMES
from src.quickcheck import read, require
from src.submission_archive import digest

OUT = RUNS / "experiments/diagnosis24"
SAVED = RESULTS_DIR / "portable/diagnosis24"
SEED = 42
LENGTH = 640
STEPS = 60


def sequences(tok, rows, roots, *, overrides=None):
    src = {}
    for root in roots:
        for r in read(root / "task2_error_taxonomy.json")["samples"]:
            src[r["sample_id"]] = (root / r["input"]["code_file"]).read_text(encoding="utf-8-sig")
    for r in rows:
        code = overrides[r["id"]] if overrides and r["id"] in overrides else (
            (SYNTHETIC / "programs" / (r["id"] + ".cpp")).read_text(encoding="utf8")
            if r["synthetic"]
            else src[r["id"]]
        )
        prompt = "C++11. " + SPEC[r["kind"]] + "\n"
        tail = (
            "\n"
            + summary(r)
            + "\nWhich compilation, input, logic, loop, array, function, edge, algorithm, hard-coding or style errors are present?"
        )
        a, b, c = [tok.encode(txt, add_special_tokens=False) for txt in (prompt, clean(code), tail)]
        limit = LENGTH - len(a) - len(c)
        require(limit > 32 and len(c) >= POOL, "Invalid token budget")
        if len(b) > limit:
            marker = tok.encode("\n...\n", add_special_tokens=False)
            half = (limit - len(marker)) // 2
            b = b[:half] + marker + b[-half:]
        yield a + b + c


@torch.no_grad()
def extract(net, seq, cache, filename="activations.safetensors"):
    key = hashlib.sha256(
        json.dumps(
            ["relative_positions_v1", SHA, POOL, seq, torch.__version__, version("transformers")]
        ).encode()
    ).hexdigest()
    file = OUT / filename
    if cache and file.exists():
        data = load_file(str(file))
        if bytes(data["key"].tolist()).decode() == key:
            return data["act"].cuda(), data["res"].cuda()
    order = sorted(range(len(seq)), key=lambda j: len(seq[j]))
    buckets = {"act": [], "res": []}

    def save(name):
        def hook(module, args):
            buckets[name].append(args[0][:, -POOL:].detach().float().clone())

        return hook

    handles = [
        net.layers[-1].mlp.down_proj.register_forward_pre_hook(save("act")),
        net.norm.register_forward_pre_hook(save("res")),
    ]
    try:
        for i in range(0, len(order), 12):
            batch = [seq[j] for j in order[i : i + 12]]
            n = max(map(len, batch))
            tokens = torch.tensor([[0] * (n - len(x)) + x for x in batch], device="cuda")
            mask = torch.tensor([[0] * (n - len(x)) + [1] * len(x) for x in batch], device="cuda")
            # The first real token must have position 0, regardless of left padding.
            positions = (mask.cumsum(dim=1) - 1).clamp_min(0)
            net(input_ids=tokens, attention_mask=mask, position_ids=positions, use_cache=False)
            if i % 120 == 0:
                print("Frozen pass", i, len(order), flush=True)
    finally:
        for h in handles:
            h.remove()
    inv = torch.argsort(torch.tensor(order, device="cuda"))
    data = {k: torch.cat(v)[inv] for k, v in buckets.items()}
    save_file(dict(data, key=torch.tensor(list(key.encode()), dtype=torch.uint8)), str(file))
    return data["act"], data["res"]


def train(norm, act, res, y, ids, use_lora, weights):
    torch.manual_seed(SEED)
    model = Task2Adapter(norm, act.shape[-1], res.shape[-1], use_lora).cuda()
    a, r, t = act[ids], res[ids], y[ids]
    w = weights[ids, None]
    pos = (t * w).sum(0)
    neg = w.sum() - pos
    with torch.no_grad():
        x = norm(r).mean(1)
        model.center.copy_(x.mean(0))
        model.scale.copy_(x.std(0).clamp_min(0.05))
        model.head.bias.copy_(((pos + 1) / (neg + 1)).log())
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=0.002)
    losses = []
    for step in range(STEPS):
        opt.zero_grad(set_to_none=True)
        loss = F.binary_cross_entropy_with_logits(
            model(a, r), t, weight=w, pos_weight=(neg / (pos + 1)).clamp(1, 8)
        )
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        if step in (0, STEPS - 1):
            losses.append(round(loss.item(), 6))
    require(not use_lora or model.b.weight.norm().item() > 0, "No LoRA update")
    return model.eval(), losses


@torch.no_grad()
def infer_saved(reuse):
    """Reapply the portable adapter with public inputs and execution caches only."""
    path = SAVED / "adapter.safetensors"
    report = read(SAVED / "report.json")
    require(
        report["checkpoint_sha256"] == digest(path)
        and report["revision"] == REVISION
        and report["sha256"] == SHA
        and report["labels"] == NAMES
        and report["length"] == LENGTH
        and report["positions"] == "relative_positions_v1",
        "Unexpected saved adapter or base model",
    )
    rows = real_rows(RELEASE, False)
    require(len({r["id"] for r in rows}) == len(rows) == report["verified_rows"], "Unexpected public split")
    tok = AutoTokenizer.from_pretrained(BASE, local_files_only=True)
    net = AutoModel.from_pretrained(BASE, local_files_only=True, torch_dtype=torch.bfloat16).cuda().eval()
    seq = list(sequences(tok, rows, (RELEASE,)))
    act, res = extract(net, seq, reuse, "public.safetensors")
    adapter = Task2Adapter(net.norm.float(), act.shape[-1], res.shape[-1], True).cuda().eval()
    adapter.load_state_dict(load_file(str(path)))
    probs = adapter(act, res).sigmoid()
    probs[:, torch.tensor(report["positive_counts"], device="cuda") == 0] = 0.0
    out = OUT / "public_probabilities.json"
    write(out, {r["id"]: p for r, p in zip(rows, probs.cpu().tolist(), strict=True)})
    print("Saved adapter", len(rows), out)


def run(reuse=False, infer_only=False):
    start = time.monotonic()
    require(not PRIVATE and torch.cuda.is_available(), "Public development, NVIDIA GPU required")
    torch.use_deterministic_algorithms(True)
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.manual_seed(SEED)
    verify_weights()
    OUT.mkdir(parents=True, exist_ok=True)
    if infer_only:
        return infer_saved(reuse)
    real = real_rows(SAMPLE, True)
    syn = synthetic_rows()
    public = real_rows(RELEASE, False)
    labelled = real + syn
    all_rows = labelled + public
    require(
        (len(real), len(syn), len(public)) == (32, 439, 328) and len({r["id"] for r in all_rows}) == 799,
        "Unexpected splits",
    )
    tok = AutoTokenizer.from_pretrained(BASE, local_files_only=True)
    net = AutoModel.from_pretrained(BASE, local_files_only=True, torch_dtype=torch.bfloat16).cuda().eval()
    net.requires_grad_(False)
    # Keep public batches identical when inference runs without the labelled set.
    labelled_features = extract(net, list(sequences(tok, labelled, (SAMPLE,))), reuse)
    public_features = extract(net, list(sequences(tok, public, (RELEASE,))), reuse, "public.safetensors")
    act, res = [torch.cat(pair) for pair in zip(labelled_features, public_features, strict=True)]
    del labelled_features, public_features
    norm = net.norm.float()
    y = torch.tensor(targets(labelled), device="cuda", dtype=torch.float32)
    weights = torch.tensor([3.0] * len(real) + [1.0] * len(syn), device="cuda")

    def predict(train_ids, test_ids, lora):
        require(max(train_ids) < len(labelled) and set(train_ids).isdisjoint(test_ids), "Split overlap")
        model, loss = train(norm, act, res, y, train_ids, lora, weights)
        with torch.no_grad():
            pred = model(act[test_ids], res[test_ids]).sigmoid()
            pred[:, y[train_ids].sum(0) == 0] = 0.0
        return pred.cpu(), model, loss

    report = dict(
        model=MODEL,
        revision=REVISION,
        sha256=SHA,
        seed=SEED,
        length=LENGTH,
        steps=STEPS,
        packages={k: version(k) for k in ["torch", "transformers", "safetensors", "numpy"]},
        gpu=torch.cuda.get_device_name(),
        labels=NAMES,
        positive_counts=y.sum(0).int().tolist(),
        positions="relative_positions_v1",
        metrics={},
    )
    scores = {}
    folds = [("synthetic_only", list(range(len(real), len(labelled))), list(range(len(real))))]
    for kind in sorted({r["kind"] for r in real}):
        # Hold out synthetic programs of the target assignment family too.
        folds.append(
            (
                kind,
                [i for i, r in enumerate(labelled) if r["kind"] != kind],
                [i for i, r in enumerate(real) if r["kind"] == kind],
            )
        )
    for lora in (False, True):
        name = "lora" if lora else "linear"
        held = torch.zeros((len(real), 10))
        for label, tr, te in folds:
            p, model, loss = predict(tr, te, lora)
            if label == "synthetic_only":
                syn_real = p
            else:
                held[te] = p
        for label, prob in [("synthetic_only", syn_real), ("leave_kind_out", held)]:
            pred = [{j + 1 for j, v in enumerate(row) if v >= 0.5} for row in prob.tolist()]
            m = metrics([r["y"] for r in real], pred)
            report["metrics"][name + "_" + label] = m
            print(name, label, m["macro"], m["micro"], flush=True)
        public_ids = list(range(len(labelled), len(all_rows)))
        pp, model, loss = predict(list(range(len(labelled))), public_ids, lora)
        scores[name] = {
            r["id"]: p for r, p in zip(real + public, torch.cat((held, pp)).tolist(), strict=True)
        }
        if lora:
            checkpoint = OUT / "adapter.safetensors"
            save_file(
                {k: v.detach().cpu().contiguous() for k, v in model.state_dict().items()}, str(checkpoint)
            )
            fresh = Task2Adapter(norm, act.shape[-1], res.shape[-1], True).cuda()
            fresh.load_state_dict(load_file(str(checkpoint)))
            with torch.no_grad():
                check = fresh(act[public_ids], res[public_ids]).sigmoid()
                check[:, y.sum(0) == 0] = 0.0
                torch.testing.assert_close(check.cpu(), pp, atol=1e-6, rtol=0.0)
            report.update(
                trainable=sum(p.numel() for p in model.parameters() if p.requires_grad),
                train_loss=loss,
                checkpoint_sha256=digest(checkpoint),
                verified_rows=len(pp),
            )
    report.update(
        seconds=round(time.monotonic() - start, 2), peak_mib=int(torch.cuda.max_memory_allocated() / 2**20)
    )
    write(OUT / "pred.json", scores)
    write(OUT / "report.json", report)
    print("Reload verified", len(pp), report["seconds"], "seconds")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--reuse", action="store_true", help="Use matching frozen Qwen activations if present"
    )
    parser.add_argument(
        "--infer-only", action="store_true", help="Run saved LoRA without training examples"
    )
    args = parser.parse_args()
    run(args.reuse, args.infer_only)
