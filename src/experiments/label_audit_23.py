"""Read-only Task 2 sensitivity analysis. Requires the restored cache and Linux sandbox."""
from collections import Counter

from src.experiments.task2_v16 import GCC11, RUNS, evidence, predict
from src.probes.synthetic_data_generator import NAMES
from src.quickcheck import read, require, validate
from src.submission_archive import digest
from src.verify_submissions import CURRENT, current_files


def proposal(pair, label, threshold):
    """Only change one label when both compiler views and both training splits agree."""
    require(0.5 <= threshold < 1 and label in (4, 6, 8), "Unsupported experiment")
    before = pair[0]["rule"]
    if before != pair[1]["rule"]:
        return None
    votes = [r[f][label - 1] for r in pair for f in ("score_group", "score_kind")]
    if label == 8:
        if label in before and max(votes) < 1 - threshold:
            return before - {label}
    elif label not in before and min(votes) > threshold:
        return before | {label}
    return None


def evaluate(left, right):
    from src.experiments.evaluate_v5 import metrics

    pairs = list(zip(left, right, strict=True))
    for a, b in pairs:
        require(all(a[f] == b[f] for f in ("key", "group", "split", "kind", "y")), "Misaligned rows")
    file = current_files()[1]
    require(digest(file) == CURRENT[1][-1], "Unexpected V13 digest")
    public = {a["key"]: (a, b) for a, b in pairs if a["split"] == "public"}
    saved = validate(read(file), set(public), 2, {}, NAMES)
    for key, row in saved.items():
        expected = {NAMES.index(t) + 1 for t in row["taxonomy_error"]}
        require(all(r["rule"] == expected and r["y"] is None for r in public[key]), "V13 mismatch")
    require(len(public) == 328, "Incomplete public set")
    for split in ("sample", "synthetic", "public"):
        subset = [p for p in pairs if p[0]["split"] == split]
        print(split, len(subset))
        gold = [a["y"] for a, _ in subset]
        if split != "public":
            for idx in (0, 1):
                base = metrics(gold, [p[idx]["rule"] for p in subset])
                print((11, 15)[idx], base["macro"], base["micro"],
                      [(i, base["per_label"][NAMES[i-1]]) for i in (4, 6, 8)])
        for label in (4, 6, 8):
            for threshold in (0.85, 0.7, 0.5):
                updates = [proposal(p, label, threshold) for p in subset]
                changed = [a for (a, _), v in zip(subset, updates) if v is not None]
                counts = Counter(a["kind"] for a in changed)
                print(label, threshold, len(changed), dict(sorted(counts.items())), end=" ")
                if split == "public":
                    print("unlabelled")
                    continue
                correct = sum((label in a["y"]) == (label != 8) for a in changed)
                scores = [metrics(gold, [p[i]["rule"] if v is None else v
                          for p, v in zip(subset, updates)])["macro"] for i in (0, 1)]
                print("correct", correct, "groups", len({a["group"] for a in changed}), "macro", scores)


if __name__ == "__main__":
    evaluate(*(predict(evidence(root)) for root in (GCC11, RUNS)))
