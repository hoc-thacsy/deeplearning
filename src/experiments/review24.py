"""Run the Gemini suggestions locally. No test labels, API or submission side effects."""

from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from itertools import product
from src.grading.refined import write
from src.paths import RELEASE, RESULTS_DIR, RUNS
from src.probes.loop24 import OUT, mutations, test
from src.quickcheck import require, read
from src.submission_archive import digest

DEST = RESULTS_DIR / "portable/diagnosis24/review.json"


def exhaustive():
    def names(n):
        return ["".join(a) for length in range(1, n + 1) for a in product("abc", repeat=length)]

    for a, b in product(names(3), names(2)):
        answer = min(a[:i] + b[:j] for i in range(1, len(a) + 1) for j in range(1, len(b) + 1))
        yield f"{a} {b}\n", [answer]


def audit_loops():
    from src.experiments.loop_file24 import confirmed

    probes = read(OUT / "repairs.json")
    panel = list(exhaustive())
    gold = [v for _, v in panel]

    def verify(r):
        proof = probes[r["sample_id"]]
        src = (RELEASE / r["input"]["code_file"]).read_text(encoding="utf-8-sig")
        require(proof["sha256"] == sha256(src.encode()).hexdigest(), "Stale evidence")
        raw = test(src, "-O1", panel)
        require(raw and len(raw) == len(panel), "Missing output")
        winners = 0
        for reason, alternative in mutations(src):
            if [reason] == proof["edits"] and test(alternative, "-O1", panel, True) == gold:
                winners += 1
        return dict(
            change=proof["edits"][0],
            n=len(panel),
            before_errors=sum(u != v for u, v in zip(raw, gold, strict=True)),
            passing_edits=winners,
        )

    rows = [
        r
        for r in read(RELEASE / "task2_error_taxonomy.json")["samples"]
        if (p := probes.get(r["sample_id"])) and p["kind"] == "name" and confirmed(p)
    ]
    require(len(rows) == 3, "Unexpected name candidates")
    with ThreadPoolExecutor(3) as pool:
        return list(pool.map(verify, rows))


def thresholds(y, p):
    import numpy as np

    grid = np.array(sorted([i / 20 for i in range(2, 18)], key=lambda t: (abs(t - 0.5), -t)))
    predictions = p[None, :, :] >= grid[:, None, None]
    tp = (predictions * y).sum(1)
    scores = 2 * tp / np.maximum(1, predictions.sum(1) + y.sum(0))
    chosen = grid[scores.argmax(0)]
    chosen[y.sum(0) == 0] = 0.5
    return chosen


def metrics(y, pred):
    import numpy as np

    tp = (y * pred).sum(0)
    sizes = (y + pred).sum(0)
    return dict(
        macro=round(float((2 * tp / np.maximum(1, sizes)).mean()), 5),
        micro=round(float(2 * tp.sum() / max(1, sizes.sum())), 5),
    )


def calibrate():
    from src.models import diagnosis24 as q
    import torch
    import numpy as np
    from transformers import AutoModel, AutoTokenizer
    from src.grading.task2_v5 import real_rows, synthetic_rows, targets
    from src.paths import SAMPLE

    q.verify_weights()
    require(not q.PRIVATE and torch.cuda.is_available(), "Local development GPU required")
    torch.manual_seed(42)
    torch.use_deterministic_algorithms(True)
    torch.backends.cuda.matmul.allow_tf32 = False
    net = AutoModel.from_pretrained(q.BASE, local_files_only=True, torch_dtype=torch.bfloat16).cuda().eval()
    net.requires_grad_(False)
    tok = AutoTokenizer.from_pretrained(q.BASE, local_files_only=True)
    real = real_rows(SAMPLE, True)
    syn = synthetic_rows()
    groups = sorted({r["group"] for r in syn})
    require((len(real), len(syn), len(groups)) == (32, 439, 15), "Unexpected split")
    n = len(real)
    seq = list(q.sequences(tok, real + syn, (SAMPLE,)))
    q.OUT.mkdir(parents=True, exist_ok=True)
    act, res = q.extract(net, seq, True)
    norm = net.norm.float()
    y = targets(real + syn)
    t = torch.tensor(y, device="cuda", dtype=torch.float32)
    weights = torch.ones(len(y), device="cuda")

    def fit(train, valid):
        require(min(train) >= n and not set(train).intersection(valid), "Split leakage")
        model, _ = q.train(norm, act, res, t, train, True, weights)
        with torch.no_grad():
            prob = model(act[valid], res[valid]).sigmoid()
            prob[:, t[train].sum(0) == 0] = 0
        return prob.cpu().numpy()

    # The final head never sees any of the 32 real validation labels.
    p = fit(list(range(n, len(y))), list(range(n)))
    out = np.full((len(syn), 10), np.nan)
    for group in groups:
        train = [i + n for i, r in enumerate(syn) if r["group"] != group]
        test_idx = [i for i, r in enumerate(syn) if r["group"] == group]
        out[test_idx] = fit(train, [n + i for i in test_idx])
    require(np.isfinite(out).all(), "Missing held-out scores")
    best = thresholds(y[n:], out)
    yr = y[:n]
    results = {
        "fixed": metrics(yr, p >= 0.5),
        "synthetic_group_cv": metrics(yr, p >= best),
        "thresholds": best.tolist(),
    }
    for protocol in ["id", "kind"]:
        split = np.array([r[protocol] for r in real])
        pred = np.zeros_like(yr)
        for g in np.unique(split):
            a = split != g
            pred[~a] = p[~a] >= thresholds(yr[a], p[a])
        results["leave_" + protocol + "_out"] = metrics(yr, pred)
    rng = np.random.default_rng(42)
    shuffled = [metrics(yr[rng.permutation(n)], p >= best)["macro"] for _ in range(500)]
    results["shuffled_macro_mean"] = round(float(np.mean(shuffled)), 5)
    results["shuffled_macro_p95"] = round(float(np.quantile(shuffled, 0.95)), 5)
    results["label_counts"] = y[n:].sum(axis=0).tolist()
    results["seed_groups"] = len(groups)
    results["samples"] = n
    return results


if __name__ == "__main__":
    with ThreadPoolExecutor(1) as pool:
        checks = pool.submit(audit_loops)
        result = {
            "calibration": calibrate(),
            "name_checks": checks.result(),
            "candidate_sha256": digest(
                RESULTS_DIR / "NOP_BAI/02_THU_NGHIEM/Task2_LoopFile24/predictions.json"
            ),
        }
    write(DEST, result)
    print(result)
