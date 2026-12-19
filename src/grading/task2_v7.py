"""Task 2 v7: change only the function label, with a separate ablation per cause."""
from collections import Counter
from hashlib import sha256

from src.paths import RUNS, SYNTHETIC
from src.grading.evidence import features
from src.quickcheck import read, require, validate
from src.grading.refined import PUBLIC, SAMPLE, infer, refine, write
from src.grading.task2_v2 import classify, compare
from src.grading.task2_v6 import refine_v6
from src.submission_archive import historical
from src.grading.v4 import FUNC, part_of

EXPERIMENTS = RUNS / "improvements/scored"
REPORTS = RUNS / "improvements"
SYN = SYNTHETIC
CAUSES = ("bare_return", "missing_return", "conversion")


def function_change(x, detail):
    if not x["compiled"]:
        if x["multi"] and "return-statement with no value" in x["raw"].get("err", ""):
            return "bare_return"
        return None
    if detail.get("probe_error"):
        return None
    if not x["multi"]:
        return "missing_return" if any(b == "return" and line for b, line in detail.get("checks", [])) else None
    issues = detail.get("issues", {})
    for opt, (bug, line) in issues.items():
        if part_of(opt) in x["missing"] or (not x["pass1"] and opt != "1"):
            continue
        if bug == "return" and line:
            return "missing_return"
        if bug == "conversion" and (x["pass1"] or (
                x["blocked"] and x["data"] == "crash"
                and not any(t[0] == "timeout" for t in issues.values()))):
            return "conversion"
    return None


def variants(x, detail, v3):
    base = refine_v6(x, detail, v3)
    cause = function_change(x, detail)
    result = {"v6": base}
    for mode in (*CAUSES, "v7"):
        tags = set(base)
        if cause and mode in (cause, "v7"):
            if cause == "bare_return":
                tags.discard(FUNC)
            else:
                tags.add(FUNC)
        result[mode] = tags
    return result


def synthetic(names, extra=None):
    ds = read(SYN / "dataset.json")
    require(ds["labels"] == names and len(ds["rows"]) == ds["stats"]["kept"], "Synthetic metadata")
    output = {}
    for r in ds["rows"]:
        data = (SYN / "programs" / (r["id"] + ".cpp")).read_bytes()
        require(sha256(data).hexdigest() == r["sha256"] and r["id"] not in output, "Synthetic source")
        code, ev = data.decode("utf8"), r["evidence"]
        x = features(code, ev["probe"], [0]*7)
        w, d = ev["warnings"], ev["detail"]
        v3 = refine(code, x, w, d, classify(code, x, w))
        output[r["id"]] = dict(**variants(x, d, v3), gold=set(r["labels"]),
                               mutations=len(r["mutations"]), seed=r["seed"])
        if extra is not None:
            item = output[r["id"]]
            item.update(extra(code, x, d, item["v7"]))
    return output


def results(rows, names):
    return dict(n=len(rows), scores={mode: compare(rows, names, mode) for mode in ("v6", *CAUSES, "v7")})


def sensitivity(rows, names):
    """Remove all mutations of one source at a time. Rules stay fixed throughout."""
    deltas = []
    for seed in sorted({r["seed"] for r in rows.values()}):
        rest = {k:r for k, r in rows.items() if r["seed"] != seed}
        deltas.append(round(compare(rest, names, "v7")["macro"] - compare(rest, names, "v6")["macro"], 5))
    return dict(groups=len(deltas), positive=sum(d > 0 for d in deltas), low=min(deltas), high=max(deltas))


def save_candidate(path, rows, ids, task, limits, names):
    validate(rows, ids, task, limits, names)
    path = historical(path)
    if path.exists():
        require(read(path) == rows, f"Different file already exists at {path}")
    else:
        write(path, rows, prediction=True)
    validate(read(path), ids, task, limits, names)
    return sha256(path.read_bytes()).hexdigest()


def main():
    rows, names = infer(SAMPLE)
    sample = {k: variants(r["x"], r["detail"], r["v3"]) for k, r in rows.items()}
    for r in read(SAMPLE / "task2_error_taxonomy.json")["samples"]:
        sample[r["sample_id"]]["gold"] = {names.index(n)+1 for n in r["output"]["taxonomy_error"]}
    syn = synthetic(names)
    report = dict(dev=results(sample, names), synthetic=results(syn, names),
                  leave_one_seed_out=sensitivity(syn, names),
                  simple=results({k:r for k,r in syn.items() if r["mutations"] <= 1}, names))
    rows, space = infer(PUBLIC)
    require(space == names, "Label order changed")
    old = validate(read(RUNS / "v6/task2/predictions.json"), set(rows), 2, {}, names)
    changes = Counter()
    output = []
    for k, r in rows.items():
        versions = variants(r["x"], r["detail"], r["v3"])
        a, b = versions["v6"], versions["v7"]
        require({names.index(n)+1 for n in old[k]["taxonomy_error"]} == a, "V6 mismatch")
        require((a ^ b) <= {FUNC}, "Unexpected change")
        if a != b:
            changes[function_change(r["x"], r["detail"])] += 1
        output.append(dict(sample_id=k, output=dict(taxonomy_error=[names[i-1] for i in sorted(b)])))
    digest = save_candidate(EXPERIMENTS / "Task2_V7/predictions.json", output, set(rows), 2, {}, names)
    report["public"] = dict(n=len(rows), changes=changes, sha256=digest)
    write(REPORTS / "task2_v7.json", report)
    for group in ("dev", "synthetic", "simple"):
        print(group, {v: (m["macro"], m["micro"]) for v,m in report[group]["scores"].items()})
    print(report["public"])
    print(report["leave_one_seed_out"])


if __name__ == "__main__":
    main()
