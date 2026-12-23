"""Offline replay of the original V9 GPU experiment from its separate local cache."""
import os
import sys
from hashlib import sha256

from src import paths

ADAPTER = "a14b95c215a2d64ced85448a4b3cfe81c9ca03525ed3664461dc2afabcd984fc"
DATASET = "5325202aa53875e2006929f60a934eb22dccd51261b77ca19413ca64fc972dda"


def main():
    # Configure paths before model imports in this dedicated process only.
    if "src.models.joint_llm" in sys.modules or os.environ.get("COURSE_PRIVATE") == "1":
        raise RuntimeError("Run python -m src.replay_lora in a separate public process")
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    destination = paths.RUNS / "lora_recheck/inference.json"
    paths.RUNS = paths.PROJECT_ROOT / "runs"
    paths.SYNTHETIC = paths.RUNS / "v5/synthetic"
    old = paths.RUNS / "v9/controlled"
    for path, expected in ((old / "adapter_head.safetensors", ADAPTER),
                           (paths.SYNTHETIC / "dataset.json", DATASET)):
        if sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError("Incorrect original archive: " + path.name)

    from src.models import finetune_v9 as ft
    from src.quickcheck import read, require

    ft.run(inference_path=destination)
    previous = read(old / "inference.json")
    new = read(destination)
    require(new["weights"] == previous["weights"] == ADAPTER, "Unexpected checkpoint")
    before, after = (r["probabilities"] for r in (previous, new))
    require(len(before) == 360 and before.keys() == after.keys(), "IDs changed")
    require(all(len(v) == 10 for p in (before, after) for v in p.values()), "Expected ten labels")
    first, second = (ft.torch.tensor([p[k] for k in sorted(before)]) for p in (before, after))
    ft.torch.testing.assert_close(first, second, atol=1e-5, rtol=1e-5)
    require(new["sample"] == previous["sample"], "Sample metrics changed")
    print("Max abs probability change", (first-second).abs().max().item(), "across", first.numel())
    print("Prediction flips", int(((first >= 0.5) != (second >= 0.5)).sum()))


if __name__ == "__main__":
    main()
