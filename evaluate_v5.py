"""Evaluation protocol for Task 2 v5. Same folds as the LoRA/RL experiment (runs/task2_joint).

Score types are kept apart:
  development  rules written after reading the 32 samples, scored on those samples (optimistic)
  oof          learned model, each sample predicted by a model that never saw it
  loeo         leave-one-exam-out: train on one labelled exam, test on the other
  syn->real    trained on synthetic programs only, tested on all 32 real samples (no real label used)
  rules->syn   rules tested on synthetic programs they were never designed on
Public leaderboard scores are only what the user reported; nothing here predicts them.
"""
import json
from pathlib import Path
import sys
import time
import tracemalloc

import numpy as np

from task2_v5 import (LABELS, OUT, SYN, Model, fuse, matrix, real_rows, rule_labels,
                      rules_matrix, synthetic_rows, targets)

BASE = Path("public-test-cham-diem-phan-hoi-2-files")
SAMPLE = BASE / "sample_dataset/sample_dataset"
PUBLIC = BASE / "public_test_release/public_test_release"
ALPHAS = [0.0, 0.25, 0.5, 0.75, 1.0]
THRESHOLDS = [0.3, 0.4, 0.5, 0.6, 0.7]


def metrics(gold, pred):
    gold, pred = [set(g) for g in gold], [set(p) for p in pred]
    if not gold or len(gold) != len(pred):
        raise ValueError("Expected one prediction per labelled sample")
    per, f1s = {}, []
    for i, name in enumerate(LABELS, 1):
        tp = sum(i in g and i in p for g, p in zip(gold, pred))
        fp = sum(i not in g and i in p for g, p in zip(gold, pred))
        fn = sum(i in g and i not in p for g, p in zip(gold, pred))
        f1 = 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else 0.0
        per[name] = dict(tp=tp, fp=fp, fn=fn, precision=round(tp / (tp + fp), 4) if tp + fp else 0.0,
                         recall=round(tp / (tp + fn), 4) if tp + fn else 0.0, f1=round(f1, 4),
                         support=tp + fn)
        f1s.append(f1)
    tp = sum(v["tp"] for v in per.values())
    fp = sum(v["fp"] for v in per.values())
    fn = sum(v["fn"] for v in per.values())
    present = [per[n]["f1"] for n in LABELS if per[n]["support"] or per[n]["tp"] + per[n]["fp"]]
    n = len(gold)
    return dict(macro=round(sum(f1s) / 10, 5), micro=round(2 * tp / (2 * tp + fp + fn), 5) if tp + fp + fn else 0.0,
                macro_present=round(sum(present) / max(1, len(present)), 5),
                exact=sum(g == p for g, p in zip(gold, pred)),
                hamming=round(sum(len(g ^ p) for g, p in zip(gold, pred)) / (10 * n), 5),
                sample_f1=round(sum(1.0 if not g and not p else 2 * len(g & p) / (len(g) + len(p))
                                    for g, p in zip(gold, pred)) / n, 5),
                fp=fp, fn=fn, per_label=per)


def as_sets(M):
    return [{j + 1 for j in range(M.shape[1]) if M[i, j]} for i in range(M.shape[0])]


def check_folds(folds, n):
    if (len(folds) < 2 or not all(folds)
            or sorted(i for fold in folds for i in fold) != list(range(n))):
        raise ValueError("Test folds must partition the labelled samples exactly once")


def load_all():
    data = dict(sample=real_rows(SAMPLE, True), public=real_rows(PUBLIC, False), synthetic=synthetic_rows())
    joint = json.loads(Path("runs/task2_joint/report.json").read_text(encoding="utf-8"))
    data["grouped_folds"] = joint["grouped_folds"]
    data["exam_folds"] = joint["exam_folds"]
    for key in ("grouped_folds", "exam_folds"):
        check_folds(data[key], len(data["sample"]))
    data["codex"] = {k: joint[k] for k in ("grouped", "exam")}
    order = [r["sample_id"] for r in json.loads((SAMPLE / "task2_error_taxonomy.json").read_text(encoding="utf-8"))["samples"]]
    assert [r["id"] for r in data["sample"]] == order, "fold indices assume file order"
    return data


def llm_inputs():
    statements, codes = {}, {}
    for root in (SAMPLE, PUBLIC):
        exams = json.loads((root / "exams.json").read_text(encoding="utf-8"))
        exams = exams["exams"] if isinstance(exams, dict) else exams
        stmt = {e["exam_id"]: e["statement"] for e in exams}
        for r in json.loads((root / "task2_error_taxonomy.json").read_text(encoding="utf-8"))["samples"]:
            statements[r["sample_id"]] = stmt[r["input"]["exam_id"]]
            codes[r["sample_id"]] = (root / r["input"]["code_file"]).read_text(encoding="utf-8-sig")
    return statements, codes


def fit_predict(train_rows, test_rows, C=0.5, weight_real=3.0):
    keys, X = matrix(train_rows)
    _, Xt = matrix(test_rows)
    mask = np.array([not r["synthetic"] for r in train_rows])
    m = Model(C, weight_real).fit(X, targets(train_rows), mask)
    return m.proba(Xt)


def oof_proba(real, syn, folds, use_syn, use_real, **kw):
    P = np.zeros((len(real), 10))
    for fold in folds:
        train = ([real[j] for j in range(len(real)) if j not in fold] if use_real else []) + (syn if use_syn else [])
        P[fold] = fit_predict(train, [real[i] for i in fold], **kw)
    return P


def inner_select(real, syn, outer_train, use_syn, seed=42):
    """Choose alpha and threshold on the outer-training rows only (3 inner folds)."""
    rng = np.random.RandomState(seed)
    idx = list(outer_train)
    rng.shuffle(idx)
    inner = [idx[k::3] for k in range(3)]
    sub = [real[i] for i in idx]
    pos = {i: n for n, i in enumerate(idx)}
    P = np.zeros((len(idx), 10))
    for fold in inner:
        train = [real[j] for j in idx if j not in fold] + (syn if use_syn else [])
        P[[pos[i] for i in fold]] = fit_predict(train, [real[i] for i in fold])
    R, Y = rules_matrix(sub), targets(sub)
    best = None
    for a in ALPHAS:
        for t in THRESHOLDS:
            m = metrics(as_sets(Y), as_sets(fuse(P, R, a, t)))
            score = (m["macro"], m["micro"], -abs(t - 0.5), -abs(a - 0.5))
            if best is None or score > best[0]:
                best = (score, a, t)
    return best[1], best[2]


def nested_fusion(real, syn, folds, use_syn):
    pred = np.zeros((len(real), 10), dtype=int)
    chosen = []
    for fold in folds:
        outer_train = [j for j in range(len(real)) if j not in fold]
        a, t = inner_select(real, syn, outer_train, use_syn)
        train = [real[j] for j in outer_train] + (syn if use_syn else [])
        P = fit_predict(train, [real[i] for i in fold])
        pred[fold] = fuse(P, rules_matrix([real[i] for i in fold]), a, t)
        chosen.append({"alpha": a, "threshold": t})
    return pred, chosen


def group_folds(rows, key="group"):
    groups = sorted({r[key] for r in rows})
    return [[i for i, r in enumerate(rows) if r[key] == g] for g in groups]


def mutation_audit(rows):
    """Count pairs where a single mutation already produces the same observations."""
    from synthetic_data_generator import fingerprint
    singles = {(r["seed"], r["mutations"][0]): r for r in rows if len(r["mutations"]) == 1}
    pairs = [r for r in rows if len(r["mutations"]) == 2]
    masked = 0
    for pair in pairs:
        for mutation in pair["mutations"]:
            single = singles.get((pair["seed"], mutation))
            if (single and set(pair["labels"]) - set(single["labels"])
                    and fingerprint(pair["evidence"]) == fingerprint(single["evidence"])):
                masked += 1
                break
    return {"pairs": len(pairs), "extra_labels_without_distinct_evidence": masked}


def without_cached_llm(rows, root):
    """Recompute rule decisions without the inherited model and review signals."""
    from quickcheck import read
    from refined import ROOT
    inputs = {r["sample_id"]: r["input"] for r in read(root / "task2_error_taxonomy.json")["samples"]}
    rules = []
    for row in rows:
        key = row["id"]
        src = (root / inputs[key]["code_file"]).read_text(encoding="utf-8-sig")
        warnings = read(ROOT / "warnings" / (key + ".json"))["warnings"]
        tags, _ = rule_labels(src, row["x"]["raw"], row["detail"], warnings)
        rules.append({"rule": tags})
    return rules_matrix(rules)


def main(write=True):
    tracemalloc.start()
    t0 = time.monotonic()
    data = load_all()
    real, syn, public = data["sample"], data["synthetic"], data["public"]
    gold = [r["y"] for r in real]
    report = {"counts": {"sample": len(real), "public": len(public), "synthetic": len(syn),
                         "synthetic_seeds": len({r["group"] for r in syn}),
                         "synthetic_label_support": {LABELS[i - 1]: sum(i in r["y"] for r in syn) for i in range(1, 11)}},
              "load_seconds": round(time.monotonic() - t0, 1)}
    res = {}
    report["mutation_audit"] = mutation_audit(json.loads((SYN / "dataset.json").read_text(encoding="utf-8"))["rows"])

    # A. Fixed systems on the 32 samples (development scores: rules were designed on them).
    v1 = {r["sample_id"]: {LABELS.index(v) + 1 for v in r["output"]["taxonomy_error"]}
          for r in json.loads(Path("runs/rl/public/oof_sample/task2/predictions.json").read_text(encoding="utf-8"))}
    dev = {"v1_ucb_oof": [v1[r["id"]] for r in real], "v2": [r["v2"] for r in real], "v3": [r["v3"] for r in real],
           "v4": [r["rule_v4"] for r in real], "v5 rule part (v4 func + unfinished->logic, edge kept)": [r["rule"] for r in real]}
    for k, p in dev.items():
        res["dev:" + k] = metrics(gold, p)

    # B. Learned models, same grouped folds and leave-one-exam-out folds as runs/task2_joint.
    mixed_oof = {}
    for proto, folds in (("oof", data["grouped_folds"]), ("loeo", data["exam_folds"])):
        for name, use_syn, use_real in (("LR_real", False, True), ("LR_syn+real", True, True)):
            P = oof_proba(real, syn, folds, use_syn, use_real)
            if use_syn:
                mixed_oof[proto] = P
            res[f"{proto}:{name}@0.5"] = metrics(gold, as_sets(P >= 0.5))
        for name, use_syn in (("fusion_rule+LR_real", False), ("fusion_rule+LR_syn+real", True)):
            pred, chosen = nested_fusion(real, syn, folds, use_syn)
            res[f"{proto}:{name} (nested)"] = metrics(gold, as_sets(pred)) | {"chosen": chosen}
    P_syn = fit_predict(syn, real)
    for t in (0.5,):
        res["syn->real:LR_syn@0.5"] = metrics(gold, as_sets(P_syn >= t))
    # Synthetic-only threshold/alpha chosen on synthetic leave-seed-out, then applied to real once.
    syn_folds = group_folds(syn)
    Ps = np.zeros((len(syn), 10))
    for fold in syn_folds:
        Ps[fold] = fit_predict([syn[j] for j in range(len(syn)) if j not in fold], [syn[i] for i in fold])
    res["syn:LR_syn leave-seed-out@0.5"] = metrics([r["y"] for r in syn], as_sets(Ps >= 0.5))
    best = max(((metrics([r["y"] for r in syn], as_sets(fuse(Ps, rules_matrix(syn), a, t)))["macro"], a, t)
                for a in ALPHAS for t in THRESHOLDS))
    report["syn_selected"] = {"alpha": best[1], "threshold": best[2], "syn_macro": best[0]}
    res["syn->real:fusion(alpha,t from synthetic)"] = metrics(gold, as_sets(fuse(P_syn, rules_matrix(real), best[1], best[2])))
    # Match predict_public: fit LR on synthetic + real training rows, keep the
    # synthetic-only operating point fixed. Rules still saw the development set.
    for proto, probabilities in mixed_oof.items():
        pred = fuse(probabilities, rules_matrix(real), best[1], best[2])
        res[f"{proto}:public fusion (rules dev, LR_syn+real)"] = metrics(gold, as_sets(pred))
    res["syn->real:fusion without cached LLM"] = metrics(
        gold, as_sets(fuse(P_syn, without_cached_llm(real, SAMPLE), best[1], best[2])))
    public_rules, no_llm = rules_matrix(public), without_cached_llm(public, PUBLIC)
    public_p = fit_predict(syn + real, public)
    with_llm = fuse(public_p, public_rules, best[1], best[2])
    without_llm = fuse(public_p, no_llm, best[1], best[2])
    report["public_without_cached_llm"] = {
        "changed_rules": int(np.any(public_rules != no_llm, axis=1).sum()),
        "changed_predictions": int(np.any(with_llm != without_llm, axis=1).sum())}

    # C. Rules evaluated on synthetic programs (rules never saw them; LLM signals off).
    sy = [r["y"] for r in syn]
    res["rules->syn:v5 rules (no LLM)"] = metrics(sy, [r["rule"] for r in syn])
    P_real_on_syn = fit_predict(real, syn)
    res["real->syn:LR_real@0.5"] = metrics(sy, as_sets(P_real_on_syn >= 0.5))
    per_kind = {}
    for kind in sorted({r["kind"] for r in syn}):
        idx = [i for i, r in enumerate(syn) if r["kind"] == kind]
        per_kind[kind] = {"n": len(idx),
                          "rules": metrics([sy[i] for i in idx], [syn[i]["rule"] for i in idx])["macro_present"],
                          "LR_real": metrics([sy[i] for i in idx], as_sets(P_real_on_syn[idx] >= .5))["macro_present"],
                          "LR_syn_lso": metrics([sy[i] for i in idx], as_sets(Ps[idx] >= .5))["macro_present"]}
    report["synthetic_by_kind_macro_present"] = per_kind

    # D. LLM multi-label prompting, if the cache exists (python llm_multilabel.py).
    for model in ("mistral_latest", "qwen2.5-coder_1.5b"):
        for variant in ("zero", "rag"):
            d = OUT / "llm" / model / variant
            if all((d / f"{r['id']}.json").exists() for r in real):
                items = [json.loads((d / f"{r['id']}.json").read_text()) for r in real]
                pred = [set(x["labels"]) for x in items]
                res[f"llm:{model}:{variant}"] = metrics(gold, pred) | {
                    "seconds_mean": round(sum(x["seconds"] for x in items) / len(items), 2)}
                rule = [r["rule"] for r in real]
                vote = [(a & b) | (a - {3, 4, 5, 6, 8}) for a, b in zip(rule, pred)]
                res[f"llm:{model}:{variant} AND rule (soft labels)"] = metrics(gold, vote)
                res[f"llm:{model}:{variant} OR rule"] = metrics(gold, [a | b for a, b in zip(rule, pred)])

    # E. GPU LoRA fine-tune (python finetune_v5.py in .venv-gpu), if results exist.
    a, t = report["syn_selected"]["alpha"], report["syn_selected"]["threshold"]
    for loss in ("bce", "asl"):
        for proto in ("syn", "oof", "loeo"):
            path = OUT / "finetune" / f"{loss}_{proto}.json"
            if not path.exists():
                continue
            ft = json.loads(path.read_text())
            folds = {"syn": [real], "oof": data["grouped_folds"], "loeo": data["exam_folds"]}[proto]
            sizes = [len(syn) + len(real) - len(fold) for fold in folds]
            P = np.asarray(ft["proba"], dtype=float)
            if (ft["protocol"] != proto or ft["args"]["loss"] != loss
                    or ft["ids"] != [r["id"] for r in real]
                    or [run["train_rows"] for run in ft["runs"]] != sizes
                    or P.shape != (len(real), len(LABELS)) or not np.all((0 <= P) & (P <= 1))):
                raise ValueError(f"Inconsistent fine-tuning cache: {path}")
            info = {"train_seconds": sum(x["train_seconds"] for x in ft["runs"]),
                    "peak_vram_mb": max(x["peak_vram_mb"] for x in ft["runs"])}
            res[f"{proto}:LoRA-all-layers {loss}@0.5"] = metrics(gold, as_sets(P >= 0.5)) | info
            res[f"{proto}:fusion rule+LoRA {loss} (alpha,t from synthetic)"] = metrics(gold, as_sets(fuse(P, rules_matrix(real), a, t)))

    report["codex_lora_rl_same_folds"] = {proto: {k: v["macro"] for k, v in d.items()} for proto, d in data["codex"].items()}
    report["results"] = res
    report["seconds_total"] = round(time.monotonic() - t0, 1)
    report["python_peak_mb"] = round(tracemalloc.get_traced_memory()[1] / 2**20, 1)
    OUT.mkdir(parents=True, exist_ok=True)
    if write:
        (OUT / "eval.json").write_text(json.dumps(report, ensure_ascii=False, indent=1, default=list), encoding="utf-8")
    print(f"{'method':58s} {'macro':>7s} {'micro':>7s} {'mPres':>7s} {'exact':>5s} {'hamm':>6s} {'FP':>4s} {'FN':>4s}")
    for k, m in res.items():
        print(f"{k:58s} {m['macro']:7.4f} {m['micro']:7.4f} {m['macro_present']:7.4f} {m['exact']:5d} {m['hamming']:6.3f} {m['fp']:4d} {m['fn']:4d}")
    print(json.dumps({k: v for k, v in report.items() if k not in ("results",)}, ensure_ascii=False, default=list)[:2500])
    return data, report


if __name__ == "__main__":
    sys.exit(main() and 0)
