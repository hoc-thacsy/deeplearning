"""One targeted change to Task 2 v3. Reuse the cached compiler and sandbox runs."""

from src.paths import RUNS
from src.quickcheck import read, require, validate
from src.grading.refined import PUBLIC, infer, write
from src.grading.v4 import FUNC, function_evidence

DEST = RUNS / "v6"
LOGIC = 3


def refine_v6(x, detail, v3):
    """Treat unfinished secondary parts as incomplete logic when P1 passed."""
    tags = set(v3)
    if (x["multi"] and x["compiled"] and x["pass1"] and "1" not in x["missing"]
            and any(i in x["missing"] for i in "234") and not x["parts"].get("limited")
            and not detail.get("probe_error") and "issues" in detail):
        tags.add(LOGIC)
        if not function_evidence(x, detail):
            tags.discard(FUNC)
    return tags


def export(pred, names):
    rows = [{"sample_id": k, "output": {"taxonomy_error": [names[n-1] for n in sorted(tags)]}}
            for k, tags in pred.items()]
    ids = {r["sample_id"] for r in read(PUBLIC / "task2_error_taxonomy.json")["samples"]}
    validate(rows, ids, 2, {}, names)
    path = DEST / "task2/predictions.json"
    if path.exists():
        require(read(path) == rows, f"Different predictions already exist at {path}")
    else:
        write(path, rows)
    validate(read(path), ids, 2, {}, names)
    return path


if __name__ == "__main__":
    data, names = infer(PUBLIC)
    output = {k: refine_v6(r["x"], r["detail"], r["v3"]) for k, r in data.items()}
    print(export(output, names), len(output), "changed vs v3:",
          sum(output[k] != r["v3"] for k, r in data.items()))
