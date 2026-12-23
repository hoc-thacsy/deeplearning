"""Train on synthetic Task 2 only, persist adapter + head and replay locally on GPU."""
import argparse
import importlib.metadata as meta
import os
import time

os.environ["CUBLAS_WORKSPACE_CONFIG"] = ":4096:8"
import torch
from safetensors.torch import load_file

from src.paths import RUNS
from src.models.finetune_v5 import MODEL_ID, build, encode, seed_all, text_of, train_eval, verify_weights
from src.quickcheck import read, require
from src.grading.refined import PUBLIC, SAMPLE, write
from src.submission_archive import digest
from src.grading.task2_v5 import SYN, LABELS, real_rows, synthetic_rows
from src.experiments.evaluate_v5 import metrics

OUT = RUNS / "v9/controlled"
WEIGHTS = OUT / "adapter_head.safetensors"
CONFIG = argparse.Namespace(seed=42, rank=8, epochs=3, loss="bce", length=768,
                            lr=0.0002, batch=8, micro=2)


def codes_of(root):
    return {r["sample_id"]:(root / r["input"]["code_file"]).read_text(encoding="utf-8-sig")
            for r in read(root / "task2_error_taxonomy.json")["samples"]}


@torch.no_grad()
def predict(model, tok, rows, codes):
    output = []
    for i in range(0, len(rows), 4):
        batch = rows[i:i+4]
        ids, mask = encode(tok, [text_of(r, codes) for r in batch], CONFIG.length)
        with torch.autocast("cuda", dtype=torch.float16):
            output.extend(torch.sigmoid(model(ids, mask).float()).cpu().tolist())
    return output


def run(train=False, *, inference_path=None):
    OUT.mkdir(exist_ok=True, parents=True)
    verify_weights()
    require(torch.cuda.is_available(), "CUDA required")
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.use_deterministic_algorithms(True)
    sample = real_rows(SAMPLE, True)
    codes = codes_of(SAMPLE)
    config = dict(model=MODEL_ID, config=vars(CONFIG), labels=LABELS,
                  dataset_sha256=digest(SYN / "dataset.json"))
    manifest = OUT / "training.json"
    if train:
        syn = synthetic_rows()
        codes.update({r["id"]:(SYN / "programs" / (r["id"]+".cpp")).read_text(encoding="utf8")
                      for r in syn})
        print("Training LoRA on",len(syn),"synthetic programs", flush=True)
        temp = OUT / "new.safetensors"
        original, info = train_eval(syn, sample, codes, CONFIG, "syn", checkpoint=temp)
        temp.replace(WEIGHTS)
        packages = {p:meta.version(p) for p in ("torch","transformers","peft","accelerate","safetensors","numpy")}
        write(manifest, dict(**config, weights=digest(WEIGHTS), info=info, packages=packages,
                             gpu=torch.cuda.get_device_name(0), reference=original))
    saved = read(manifest)
    require(all(saved[k] == v for k,v in config.items()) and digest(WEIGHTS)==saved["weights"],
            "Checkpoint mismatch")
    seed_all(CONFIG.seed)
    tok, model = build(CONFIG)
    tensors = load_file(str(WEIGHTS))
    names = {k for k,p in model.named_parameters() if p.requires_grad}
    require(names == set(tensors) and {"head.weight","head.bias"} <= names, "Incomplete adapter")
    model.load_state_dict(tensors, strict=False)
    model.eval()
    start = time.monotonic()
    probs = predict(model, tok, sample, codes)
    torch.testing.assert_close(torch.tensor(probs), torch.tensor(saved["reference"]), atol=1e-5, rtol=1e-5)
    pred = [{j+1 for j,x in enumerate(row) if x>=0.5} for row in probs]
    scores = metrics([r["y"] for r in sample],pred)
    print("Reload OK", scores["macro"],scores["micro"], flush=True)
    public = real_rows(PUBLIC, False)
    pub = predict(model, tok, public, codes_of(PUBLIC))
    report = dict(weights=saved["weights"], trainable=sum(p.numel() for p in tensors.values()),
                  seconds=round(time.monotonic()-start,2), sample=scores,
                  probabilities={r["id"]:p for r,p in zip(sample+public,probs+pub)})
    write(inference_path or OUT / "inference.json",report)
    print("Completed",len(report["probabilities"]),"programs", report["seconds"],flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--train", action="store_true")
    run(parser.parse_args().train)
