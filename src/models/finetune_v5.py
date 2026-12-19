"""GPU fine-tune for Task 2 v5 (run with .venv-gpu/Scripts/python.exe).

Qwen2.5-Coder-0.5B (local weights, SHA-256 checked by finetune_task2.verify_weights) with LoRA
on every attention and MLP projection of all 24 layers, mean-pooled hidden state, 10-way
sigmoid head. fp16 autocast + gradient checkpointing + gradient accumulation on an RTX 2060.

Training data: verified synthetic programs (results/runs/v5/synthetic) and, inside each fold only,
the real labelled samples of the training folds (weight 3). Nothing from public is used.
Loss: weighted BCE or Asymmetric Loss (ASL, Ridnik et al. 2021). Fixed epochs, no early
stopping on real data, so the real test folds never influence training choices.

Protocols written to results/runs/v5/finetune/<loss>_<protocol>.json:
  syn  : synthetic only -> all 32 real samples (clean, no real label used)
  oof  : synthetic + real training folds -> held-out fold (same folds as results/runs/task2_joint)
  loeo : synthetic + one labelled exam -> the other labelled exam
"""
import argparse
import json
import math
import random
import time

import numpy as np
import torch
import torch.nn as nn

from src.paths import RUNS, SYNTHETIC
from src.models.finetune_task2 import BASE, verify_weights
from src.models.llm_multilabel import summary
from src.models.joint_llm import clean

OUT = RUNS / "v5/finetune"
MODEL_ID = "Qwen/Qwen2.5-Coder-0.5B@8123ea2e9354afb7ffcc6c8641d1b2f5ecf18301"


def seed_all(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def text_of(row, codes):
    return "Bằng chứng: " + summary(row) + "\nMã:\n" + clean(codes[row["id"]])


class Classifier(nn.Module):
    def __init__(self, base, hidden):
        super().__init__()
        self.base = base
        self.head = nn.Linear(hidden, 10)

    def forward(self, ids, mask):
        h = self.base(input_ids=ids, attention_mask=mask).last_hidden_state
        m = mask.unsqueeze(-1).to(h.dtype)
        pooled = (h * m).sum(1) / m.sum(1).clamp(min=1)
        return self.head(pooled.float())


def asl_loss(logits, y, gamma_neg=4.0, gamma_pos=0.0, clip=0.05):
    p = torch.sigmoid(logits)
    p_neg = (p - clip).clamp(min=0)
    loss_pos = y * torch.log(p.clamp(min=1e-8)) * (1 - p) ** gamma_pos
    loss_neg = (1 - y) * torch.log((1 - p_neg).clamp(min=1e-8)) * p_neg ** gamma_neg
    return -(loss_pos + loss_neg).sum(1).mean()


def build(args):
    from transformers import AutoModel, AutoTokenizer
    from peft import LoraConfig, get_peft_model
    tok = AutoTokenizer.from_pretrained(BASE, local_files_only=True)
    base = AutoModel.from_pretrained(BASE, local_files_only=True, torch_dtype=torch.float32)
    base.gradient_checkpointing_enable()
    base.config.use_cache = False
    cfg = LoraConfig(r=args.rank, lora_alpha=2 * args.rank, lora_dropout=0.05,
                     target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"])
    base = get_peft_model(base, cfg)
    base.enable_input_require_grads()
    return tok, Classifier(base, base.config.hidden_size).cuda()


def encode(tok, texts, length):
    enc = tok(texts, truncation=True, max_length=length, padding=True, return_tensors="pt")
    return enc["input_ids"].cuda(), enc["attention_mask"].cuda()


def train_eval(train, test, codes, args, tag, checkpoint=None):
    seed_all(args.seed)
    tok, model = build(args)
    Y = torch.tensor([[float(i in r["y"]) for i in range(1, 11)] for r in train])
    w = torch.tensor([1.0 if r["synthetic"] else 3.0 for r in train])
    pos = (Y * w[:, None]).sum(0)
    neg = ((1 - Y) * w[:, None]).sum(0)
    pos_weight = (neg / pos.clamp(min=1)).clamp(max=8).cuda()
    params = [p for p in model.parameters() if p.requires_grad]
    opt = torch.optim.AdamW(params, lr=args.lr, weight_decay=0.01)
    scaler = torch.amp.GradScaler("cuda")
    steps = math.ceil(len(train) / args.batch) * args.epochs
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: min(1.0, (s + 1) / 20) * max(0.0, 1 - s / steps))
    order = list(range(len(train)))
    start = time.monotonic()
    skipped = 0
    model.train()
    for epoch in range(args.epochs):
        random.Random(args.seed + epoch).shuffle(order)
        for b in range(0, len(order), args.batch):
            idx = order[b:b + args.batch]
            opt.zero_grad(set_to_none=True)
            for m in range(0, len(idx), args.micro):
                sub = idx[m:m + args.micro]
                ids, mask = encode(tok, [text_of(train[i], codes) for i in sub], args.length)
                with torch.autocast("cuda", dtype=torch.float16):
                    logits = model(ids, mask)
                y = Y[sub].cuda()
                if args.loss == "asl":
                    loss = asl_loss(logits.float(), y)
                else:
                    loss = nn.functional.binary_cross_entropy_with_logits(logits.float(), y, pos_weight=pos_weight,
                                                                          reduction="none").sum(1)
                    loss = (loss * w[sub].cuda()).mean()
                scaler.scale(loss * len(sub) / len(idx)).backward()
            scaler.unscale_(opt)
            torch.nn.utils.clip_grad_norm_(params, 1.0)
            scale = scaler.get_scale()
            scaler.step(opt)
            scaler.update()
            if scaler.get_scale() < scale:
                skipped += 1
            else:
                sched.step()
    train_seconds = time.monotonic() - start
    model.eval()
    if checkpoint is not None:
        from safetensors.torch import save_file
        weights = {k:p.detach().cpu().contiguous() for k,p in model.named_parameters() if p.requires_grad}
        save_file(weights, str(checkpoint), metadata={"base": MODEL_ID, "args": json.dumps(vars(args))})
    probs = []
    with torch.no_grad():
        for b in range(0, len(test), 4):
            ids, mask = encode(tok, [text_of(r, codes) for r in test[b:b + 4]], args.length)
            with torch.autocast("cuda", dtype=torch.float16):
                probs += torch.sigmoid(model(ids, mask).float()).cpu().tolist()
    info = {"tag": tag, "train_rows": len(train), "train_seconds": round(train_seconds, 1),
            "skipped_steps": skipped, "optimizer_steps": steps-skipped,
            "peak_vram_mb": round(torch.cuda.max_memory_allocated() / 2**20)}
    del model
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()
    print(json.dumps(info), flush=True)
    return probs, info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--loss", choices=["bce", "asl"], default="bce")
    ap.add_argument("--protocols", default="syn,oof,loeo")
    ap.add_argument("--epochs", type=int, default=3)
    ap.add_argument("--rank", type=int, default=8)
    ap.add_argument("--lr", type=float, default=2e-4)
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--micro", type=int, default=2)
    ap.add_argument("--length", type=int, default=768)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()
    assert torch.cuda.is_available(), "CUDA GPU required"
    torch.backends.cuda.matmul.allow_tf32 = False
    verify_weights()
    from src.experiments.evaluate_v5 import load_all, llm_inputs
    data = load_all()
    _, codes = llm_inputs()
    for r in data["synthetic"]:
        codes[r["id"]] = (SYNTHETIC / "programs" / (r["id"] + ".cpp")).read_text(encoding="utf-8")
    real, syn = data["sample"], data["synthetic"]
    OUT.mkdir(parents=True, exist_ok=True)
    for proto in args.protocols.split(","):
        probs = [None] * len(real)
        infos = []
        if proto == "syn":
            p, info = train_eval(syn, real, codes, args, "syn")
            probs, infos = p, [info]
        else:
            folds = data["grouped_folds"] if proto == "oof" else data["exam_folds"]
            for k, fold in enumerate(folds):
                train = [real[j] for j in range(len(real)) if j not in fold] + syn
                p, info = train_eval(train, [real[i] for i in fold], codes, args, f"{proto}{k}")
                for i, v in zip(fold, p):
                    probs[i] = v
                infos.append(info)
        result = {"model": MODEL_ID, "torch": torch.__version__, "gpu": torch.cuda.get_device_name(0),
                  "args": vars(args), "protocol": proto, "ids": [r["id"] for r in real], "proba": probs, "runs": infos}
        (OUT / f"{args.loss}_{proto}.json").write_text(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
