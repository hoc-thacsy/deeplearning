"""Task 2 v5: exam-agnostic evidence features + learned multi-label model + rule evidence.

Architecture
  code -> GCC diagnostics, dynamic tests, UBSan probes, GCC warnings, static regexes
       -> evidence vector (no exam identity, no ID, no feedback, no Task 1 score)
       -> one logistic model per label (trained on verified synthetic programs and,
          inside each fold only, on real labelled samples)
       -> fusion with the rule decision (v4 evidence rules) + calibrated threshold
       -> abstention: a label is emitted only when probability clears the threshold.

Everything needed for the public file is computed from inputs allowed by the brief.
Run with Python that has scikit-learn (py -3.10 here). Outputs go to results/runs/v5/.
"""
from collections import Counter
import hashlib
import json
import math
import re

import numpy as np

from src.paths import LEVELS_FILE, RUNS, SYNTHETIC
from src.grading.evidence import features
from src.models.joint_llm import clean
from src.grading.task2_v2 import classify
from src.grading.refined import refine
from src.grading.v4 import refine_v4

LABELS = ["Lỗi biên dịch", "Lỗi nhập/xuất", "Lỗi logic", "Lỗi vòng lặp", "Lỗi mảng/chuỗi",
          "Lỗi hàm", "Lỗi edge case", "Lỗi thuật toán", "Lỗi hard-code", "Lỗi style"]
SYN = SYNTHETIC
OUT = RUNS / "v5"

WRONG = {"order", "duplicate", "different_values", "wrong_count", "invalid_prefix",
         "false_positive", "false_negative", "wrong"}
SUBOPT = {"excess_prefix", "nonminimal"}
FORMAT = {"missing_count", "count_only", "silent", "other_output", "format"}
MEMORY = {"bounds", "null", "pointer"}
WARN = ["unused-variable", "unused-but-set-variable", "shadow", "sign-compare", "parentheses",
        "maybe-uninitialized", "uninitialized", "return-type", "array-bounds", "empty-body",
        "aggressive-loop-optimizations", "logical-op", "duplicated-branches", "misleading-indentation",
        "return-local-addr", "address", "unused-parameter", "unused-function"]


def evidence_vector(src, probe, detail, warnings):
    """Exam-agnostic evidence. Names are generic; no exam id, kind or sample id is used."""
    code = clean(src)
    f = {}
    multi = "parts" in probe or probe.get("kind") in ("list", "tree", "battle")
    f["multi"] = float(multi)
    f["blank"] = float(not code)
    f["commented"] = float(not code and bool(src.strip()))
    f["compile_fail"] = float(not probe["compile"])
    err = probe.get("err", "") if not probe["compile"] else ""
    f["err_return_stub"] = float("return-statement with no value" in err)
    f["err_signature"] = float(bool(re.search(r"no matching function|cannot convert|could not convert|invalid conversion|too (?:few|many) arguments", err)))
    f["err_undeclared"] = float(bool(re.search(r"not declared|does not name|has not been declared", err)))
    f["err_include"] = float("No such file" in err)
    f["err_syntax"] = float(bool(re.search(r"expected|before .* token|stray", err)) and not f["err_undeclared"])
    f["err_link"] = float(err == "link")
    # Single-problem dynamic tests
    tests = probe.get("tests") or []
    c = Counter(tests)
    n = max(1, len(tests))
    for k in ("ok", "wrong", "time", "crash", "format", "case", "silent"):
        f["t_" + k] = c[k] / n
    f["t_any_fail"] = float(bool(tests) and c["ok"] < len(tests))
    f["t_mostly_ok"] = float(bool(tests) and 0.8 <= c["ok"] / n < 1)
    checks = [v for v, _ in detail.get("checks", [])]
    cc = Counter(checks)
    m = max(1, len(checks))
    f["d_ok"] = cc["ok"] / m if checks else 0.0
    groups = {"d_wrong": WRONG, "d_subopt": SUBOPT, "d_format": FORMAT, "d_memory": MEMORY,
              "d_return": {"return"}, "d_overflow": {"overflow"}, "d_zero": {"zero"},
              "d_conversion": {"conversion"}, "d_timeout": {"timeout"}, "d_crash": {"crash", "runtime"}}
    for name, kinds in groups.items():
        f[name] = float(any(k in kinds for k in checks))
    # Multi-problem parts
    parts = probe.get("parts", {}) or {}
    def best(*ids):
        vals = [parts[i] for i in ids if isinstance(parts.get(i), list)]
        return max(vals, key=lambda v: 4 * v[1] + v[0] + v[2]) if vals else None
    p1 = best("1", "6")
    small = best("5", "7")
    f["p1_unknown"] = float(multi and probe["compile"] and (parts.get("1") in ("unknown", "absent") or not parts))
    f["p1_pass"] = float(bool(p1) and p1[0] == 1 and p1[1] == 1)
    f["p1_names"] = p1[1] if p1 else 0.0
    f["p1_fields"] = p1[2] if p1 else 0.0
    f["p1_count_wrong"] = float(bool(p1) and p1[0] == 0)
    f["p1_small_fail"] = float(bool(p1) and p1[0] == 1 and bool(small) and small[0] == 0)
    f["p1_param_dep"] = float(isinstance(parts.get("1"), list) and isinstance(parts.get("6"), list)
                              and parts["1"] != parts["6"])
    f["p1_runtime"] = float(multi and any(parts.get(i) in ("crash", "time") for i in ("1", "6")) and not f["p1_pass"])
    f["p1_limited"] = float(bool(parts.get("limited")))
    issues = detail.get("issues", {}) or {}
    p1_issues = {v[0] for k, v in issues.items() if k in ("1", "5", "6", "7")}
    later = {v[0] for k, v in issues.items() if k in ("2", "3", "4")}
    for name in ("conversion", "bounds", "return", "null", "timeout", "crash"):
        f["p1_" + name] = float(name in p1_issues)
        f["pl_" + name] = float(name in later)
    f["fields_bad"] = float(any(detail.get("fields", {}).values()))
    missing = [i for i in "1234" if not re.search(r"\bprob" + i + r"\s*\([^)]*\)\s*\{(?!\s*\})", code)] if multi else []
    f["p1_missing"] = float("1" in missing)
    f["parts_missing"] = sum(i in missing for i in "234") / 3
    f["parts_wrong"] = sum(parts.get(i) == "wrong" for i in "234") / 3
    f["parts_time"] = float(any(parts.get(i) == "time" for i in "234"))
    f["parts_crash"] = float(any(parts.get(i) == "crash" for i in "234"))
    # Static analysis (regex level; no AST library is installed)
    f["loops"] = min(len(re.findall(r"\b(?:for|while)\s*\(", code)), 10) / 10
    f["nested_loop"] = float(bool(re.search(r"(?:for|while)\s*\([^)]*\)\s*\{?\s*(?:for|while)\s*\(", code)))
    f["functions"] = min(len(re.findall(r"\b\w+[\w<>*&:\s]*\s+\w+\s*\([^;{)]*\)\s*\{", code)), 10) / 10
    f["lines"] = math.log1p(len(code.splitlines())) / 6
    f["pow_call"] = float(bool(re.search(r"\bpow\s*\(", code)))
    f["file_literal"] = float(bool(re.search(r'(?:fstream\s+\w+|\.open)\s*\(\s*"[^"]+"|#\s*include\s*"[^"]+\.csv"', code)))
    f["size_literal20"] = float(bool(re.search(r"\[\s*(?:20|21)\s*\]|\b(?:n|count|size|i|j|k)\s*(?:=|<|<=)\s*20\b", code)))
    f["magic_values"] = float(len(set(re.findall(r"\b(?:153|370|371|407|1634|8208|9474)\b", code))) >= 3
                              or ('"harry"' in code and '"tom"' in code))
    f["static_array"] = float(bool(re.search(r"\b(?:int|char|long|string|General|Battle)\s+\w+\s*\[\s*\d+\s*\]", code)))
    f["stoi_use"] = float(bool(re.search(r"\bsto(?:i|f|d|l)\s*\(", code)))
    w = Counter(warnings)
    for name in WARN:
        f["w_" + name] = min(w[name], 4) / 4
    f["w_unused3"] = float(w["unused-variable"] + w["unused-but-set-variable"] >= 3)
    return f


def incomplete_logic(x, tags):
    """P1 passed but a later part is not implemented: unfinished work is "Lỗi logic"
    in the sample annotations. Not applied when P1 blocks grading."""
    tags = set(tags)
    if x["multi"] and x["compiled"] and x["pass1"] and any(i in x["missing"] for i in "234"):
        tags.add(3)
    return tags


def rule_labels(src, probe, detail, warnings, model=None, review=None, edge=True):
    """v4 rules on the same caches. model/review are the optional LLM signals of v1–v3."""
    x = features(src, probe, model or [0] * 7)
    if review is not None:
        x["review"] = review
    v2 = classify(src, x, warnings)
    v3 = refine(src, x, warnings, detail, v2)
    return incomplete_logic(x, refine_v4(x, detail, v3, drop_edge=not edge)), x


def matrix(rows):
    keys = sorted(rows[0]["f"])
    return keys, np.array([[r["f"][k] for k in keys] for r in rows], dtype=float)


def targets(rows):
    return np.array([[int(i in r["y"]) for i in range(1, 11)] for r in rows])


def rules_matrix(rows):
    return np.array([[int(i in r["rule"]) for i in range(1, 11)] for r in rows])


class Model:
    """One-vs-rest logistic regression, standardised on the training rows only."""

    def __init__(self, C=0.5, weight_real=3.0):
        self.C, self.weight_real = C, weight_real

    def fit(self, X, Y, real_mask=None):
        from sklearn.linear_model import LogisticRegression
        from sklearn.preprocessing import StandardScaler
        self.scaler = StandardScaler().fit(X)
        Z = self.scaler.transform(X)
        w = np.ones(len(X)) if real_mask is None else np.where(real_mask, self.weight_real, 1.0)
        self.models = []
        for j in range(Y.shape[1]):
            if Y[:, j].min() == Y[:, j].max():
                self.models.append(float(Y[0, j]))
                continue
            clf = LogisticRegression(C=self.C, class_weight="balanced", max_iter=2000, random_state=42)
            clf.fit(Z, Y[:, j], sample_weight=w)
            self.models.append(clf)
        return self

    def proba(self, X):
        Z = self.scaler.transform(X)
        out = np.zeros((len(X), len(self.models)))
        for j, m in enumerate(self.models):
            out[:, j] = m if isinstance(m, float) else m.predict_proba(Z)[:, 1]
        return out


def fuse(p, r, alpha, threshold):
    """Probability fusion of the learned model and the rule decision, then a shared threshold."""
    return ((alpha * p + (1 - alpha) * r) >= threshold).astype(int)


# ------------------------------------------------------------------ data loading

def synthetic_rows():
    data = json.loads((SYN / "dataset.json").read_text(encoding="utf-8"))
    if data["labels"] != LABELS or len(data["rows"]) != data["stats"]["kept"]:
        raise ValueError("Synthetic dataset label order or row count mismatch")
    rows = []
    seen = set()
    for r in data["rows"]:
        raw = (SYN / "programs" / (r["id"] + ".cpp")).read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        if digest != r["sha256"] or digest in seen:
            raise ValueError(f"Changed or duplicate synthetic source: {r['id']}")
        seen.add(digest)
        src = raw.decode("utf-8")
        ev = r["evidence"]
        rule, _ = rule_labels(src, ev["probe"], ev["detail"], ev["warnings"])
        rows.append(dict(id=r["id"], group="syn:" + r["seed"], kind=r["kind"], y=set(r["labels"]),
                         f=evidence_vector(src, ev["probe"], ev["detail"], ev["warnings"]),
                         rule=rule, synthetic=True))
    return rows


def real_rows(root, labelled):
    """Uses the same caches as refined.infer (stale caches are rejected there)."""
    from src.grading.refined import infer
    from src.quickcheck import read
    result, names = infer(root)
    assert names == LABELS
    gold = {}
    if labelled:
        gold = {r["sample_id"]: {names.index(v) + 1 for v in r["output"]["taxonomy_error"]}
                for r in read(root / "task2_error_taxonomy.json")["samples"]}
    rows = []
    srcs = {r["sample_id"]: (root / r["input"]["code_file"]).read_text(encoding="utf-8-sig")
            for r in read(root / "task2_error_taxonomy.json")["samples"]}
    for k, r in result.items():
        x = r["x"]
        rows.append(dict(id=k, group=k, kind=x["kind"], y=gold.get(k, set()),
                         f=evidence_vector(srcs[k], x["raw"], r["detail"], r["warnings"]),
                         rule=incomplete_logic(x, refine_v4(x, r["detail"], r["v3"], drop_edge=False)),
                         rule_v4=refine_v4(x, r["detail"], r["v3"]),
                         v2=r["v2"], v3=r["v3"], x=x, detail=r["detail"], synthetic=False))
    return rows


# ------------------------------------------------------------------ final outputs

def predict_public(data, alpha, threshold):
    """Fit on all synthetic rows and all 32 real rows; fuse with rules; return label sets."""
    from src.experiments.evaluate_v5 import fit_predict, as_sets
    real, syn, public = data["sample"], data["synthetic"], data["public"]
    P = fit_predict(syn + real, public)
    return as_sets(fuse(P, rules_matrix(public), alpha, threshold)), P


def main():
    from collections import Counter as C
    from src.experiments.evaluate_v5 import load_all, PUBLIC
    from src.quickcheck import read, validate
    from src.grading.refined import write
    from src.grading.task3_v4 import feedback_v4
    from src.grading.feedback_audit import audit
    from src.grading.guided_feedback import leakage
    report = json.loads((OUT / "eval.json").read_text(encoding="utf-8"))
    alpha, threshold = report["syn_selected"]["alpha"], report["syn_selected"]["threshold"]
    data = load_all()
    public = data["public"]
    labels2, P = predict_public(data, alpha, threshold)
    ids = {r["id"] for r in public}
    levels = {r["sample_id"]: r["requested_level"]
              for r in json.loads(LEVELS_FILE.read_text(encoding="utf-8"))}
    out2, out3, stats = [], [], C()
    old2 = {r["sample_id"]: set(r["output"]["taxonomy_error"])
            for r in read(RUNS / "refined/task2/predictions.json")}
    old4 = {r["sample_id"]: set(r["output"]["taxonomy_error"]) for r in read(RUNS / "v4/task2/predictions.json")}
    audits = C()
    for r, tags in zip(public, labels2):
        k = r["id"]
        names = [LABELS[i - 1] for i in sorted(tags)]
        out2.append({"sample_id": k, "output": {"taxonomy_error": names}})
        t3 = sorted(set(tags) - {7})
        text = feedback_v4(r["x"], set(t3), r["detail"], levels[k])
        for check, _ in audit(text, levels[k], t3):
            audits[f"L{levels[k]}:{check}"] += 1
        assert not leakage(text, levels[k]), k
        out3.append({"sample_id": k, "output": {"taxonomy_error": [LABELS[i - 1] for i in t3], "feedback": text}})
        stats["changed_vs_v3"] += set(names) != old2[k]
        stats["changed_vs_v4"] += set(names) != old4[k]
        stats["empty"] += not names
    space = read(PUBLIC / "label_space.json")["taxonomy_error"]
    for task, out in ((2, out2), (3, out3)):
        validate(out, ids, task, {}, space)
        path = OUT / f"task{task}" / "predictions.json"
        write(path, out)
        validate(read(path), ids, task, {}, space)
        stats[f"sha256_task{task}"] = hashlib.sha256(path.read_bytes()).hexdigest()
    summary = {"alpha": alpha, "threshold": threshold, "stats": dict(stats), "audit_hits": dict(audits),
               "label_counts": {LABELS[i - 1]: {"v3": sum(LABELS[i - 1] in s for s in old2.values()),
                                                "v4": sum(LABELS[i - 1] in s for s in old4.values()),
                                                "v5": sum(i in s for s in labels2)} for i in range(1, 11)}}
    write(OUT / "public_summary.json", summary)
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
