"""Rebuild and compare historical Task 2 predictions offline. Run with py -3.10."""
import hashlib
from collections import Counter
from itertools import combinations

from src.paths import RUNS
from src.experiments.evaluate_v5 import as_sets, load_all, metrics, oof_proba
from src.grading.evidence import features, labels_for
from src.quickcheck import read, require, validate
from src.submission_archive import historical
from src.grading.refined import refine, write
from src.grading.task2_v2 import classify
from src.grading.task2_v5 import LABELS, OUT, SYN, fuse, predict_public, rules_matrix
from src.grading.task2_v6 import DEST, export, refine_v6
from src.grading.v4 import refine_v4

DIRS = dict(v1="rl/public", v2="task2_v2", v3="refined", v4="v4", v5="v5", v6="v6")


def archived(path, ids):
    outputs = validate(read(path), ids, 2, {}, LABELS)
    return {k: {LABELS.index(label) + 1 for label in out["taxonomy_error"]}
            for k, out in outputs.items()}


def diff(before, after, kinds):
    require(before.keys() == after.keys() == kinds.keys(), "Mismatched IDs")
    changed = [k for k in before if before[k] != after[k]]

    def additions(a, b):
        return Counter(LABELS[i-1] for k in changed for i in sorted(b[k] - a[k]))

    return dict(changed=len(changed), by_kind=Counter(kinds[k] for k in changed),
                added=additions(before, after), removed=additions(after, before))


def variants(r):
    return dict(v2=r["v2"], v3=r["v3"], v4=r["rule_v4"], v5_rules=r["rule"],
                v6=refine_v6(r["x"], r["detail"], r["v3"]))


def synthetic_test(verified):
    # Reuse the programs integrity-checked by load_all. No cached LLM for these rows.
    rows = read(SYN / "dataset.json")["rows"]
    require([r["id"] for r in rows] == [r["id"] for r in verified], "Synthetic order changed")
    pred = []
    for row in rows:
        ev = row["evidence"]
        code = (SYN / "programs" / (row["id"] + ".cpp")).read_bytes().decode("utf8")
        x = features(code, ev["probe"], [0] * 7)
        w, d = ev["warnings"], ev["detail"]
        v3 = refine(code, x, w, d, classify(code, x, w))
        pred.append(dict(v3=v3, v4=refine_v4(x, d, v3), v6=refine_v6(x, d, v3)))
    result = {}
    for subset, indices in (("all", range(len(rows))),
                            ("zero_or_one_mutation", [i for i, r in enumerate(rows) if len(r["mutations"]) <= 1])):
        result[subset] = dict(n=len(indices), **{
            v: metrics([verified[i]["y"] for i in indices], [pred[i][v] for i in indices])
            for v in pred[0]})
    return result


def main():
    data = load_all()
    real, public, syn = data["sample"], data["public"], data["synthetic"]
    config = read(OUT / "public_summary.json")
    alpha, threshold = config["alpha"], config["threshold"]
    v5, _ = predict_public(data, alpha, threshold)
    policy = read(RUNS / "rl/public/report.json")["policy"]
    predictions = {}
    kinds = {}
    for row, tags in zip(public, v5):
        k, x = row["id"], row["x"]
        kinds[k] = row["kind"]
        arm = policy["multi" if x["multi"] else "single"][1]
        for v, y in dict(v1=set(labels_for(x, arm)), **variants(row), v5=tags).items():
            predictions.setdefault(v, {})[k] = y

    artifacts = {}
    for v, folder in DIRS.items():
        path = RUNS / folder / "task2/predictions.json"
        if v == "v6":
            export(predictions[v], LABELS)
        path = historical(path)
        saved = archived(path, set(kinds))
        require(saved == predictions[v], f"{v} differs from saved predictions")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if v == "v5":
            require(digest == config["stats"]["sha256_task2"], "V5 file hash changed")
        artifacts[v] = dict(path=path.as_posix(), sha256=digest, n=len(saved),
                            empty=sum(not y for y in saved.values()),
                            labels={label: sum(i in y for y in saved.values())
                                    for i, label in enumerate(LABELS, 1)})

    pairs = {f"{a}_to_{b}": diff(predictions[a], predictions[b], kinds)
             for a, b in combinations(DIRS, 2)}
    for a, b in (("v3", "v5_rules"), ("v5_rules", "v5")):
        pairs[f"{a}_to_{b}"] = diff(predictions[a], predictions[b], kinds)
    loops = [r for r in public if 4 in predictions["v5"][r["id"]] - r["v3"]]
    signals = dict(added=len(loops),
                   failed_compile=sum(not r["x"]["compiled"] for r in loops),
                   no_for_while=sum(not r["x"]["loop"] for r in loops),
                   timeout=sum(bool(r["x"]["counts"]["time"] or "time" in r["x"]["parts"].values()
                                    or any(c == "timeout" for c, _ in r["detail"].get("checks", []))
                                    or any(c == "timeout" for c, _ in r["detail"].get("issues", {}).values()))
                               for r in loops))

    gold = [r["y"] for r in real]
    v1 = archived(RUNS / "rl/public/oof_sample/task2/predictions.json", {r["id"] for r in real})
    dev = {"v1_oof": metrics(gold, [v1[r["id"]] for r in real])}
    fixed = [variants(r) for r in real]
    dev.update({v: metrics(gold, [row[v] for row in fixed]) for v in fixed[0]})
    for key in ("grouped_folds", "exam_folds"):
        prob = oof_proba(real, syn, data[key], True, True)
        dev["v5_" + key] = metrics(gold, as_sets(fuse(prob, rules_matrix(real), alpha, threshold)))
    familiar = {r["kind"] for r in real}
    report = dict(files=artifacts, public_changes=pairs, public_added_loop_signals=signals,
                  public_unseen_kind=sum(k not in familiar for k in kinds.values()),
                  development=dev, synthetic_no_llm=synthetic_test(syn))
    write(DEST / "comparison.json", report)
    for key, values in [("dev", dev), *report["synthetic_no_llm"].items()]:
        for v, m in values.items():
            if v != "n":
                print(key, v, m["macro"], m["micro"], "FP", m["fp"], "FN", m["fn"])
    print("Verified", list(artifacts), "on", len(kinds), "public IDs")
    print("V5 loop additions", signals)
    print(DEST / "comparison.json")


if __name__ == "__main__":
    main()
