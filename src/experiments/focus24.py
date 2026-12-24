"""Narrow the new CSV label to a verified prob2 -> prob1 -> ifstream path."""

from collections import Counter
import re
from src.experiments.loop_file24 import DEST as WIDE, propose, v13, GCC11
from src.experiments.order24 import scored_order24
from src.experiments.review24 import DEST as REVIEW
from src.experiments.task2_v12 import loss_bound
from src.experiments.task2_v17 import masked
from src.grading.refined import write
from src.models.joint_llm import PRIVATE
from src.paths import RELEASE, RESULTS_DIR, RUNS
from src.probes.loop24 import OUT
from src.probes.synthetic_data_generator import HARD, LOOP, NAMES
from src.quickcheck import read, require, validate
from src.submission_archive import digest

DEST = RESULTS_DIR / "NOP_BAI/02_THU_NGHIEM/Task2_Focus24"


def function(src, name):
    text = masked(src)
    sig = re.search(r"\b" + name + r"\s*\(([^;{}]*)\)\s*\{", text)
    if sig:
        depth = 1
        for i in range(sig.end(), len(text)):
            depth += (text[i] == "{") - (text[i] == "}")
            if depth == 0:
                return sig[1], src[sig.end() : i]
    return "", ""


def fixed_reader(src):
    """Conservative structural test for this course's C++ functions, not a full parser."""
    params, reader = function(src, "prob1")
    _, caller = function(src, "prob2")
    p = re.match(r"\s*(?:const\s+)?(?:std::)?string\s*&?\s*(\w+)\s*,", params)
    if not p or not caller:
        return False
    name = re.escape(p[1])
    code = masked(reader)
    use = re.search(r"(?:\bifstream\s+\w+|\.\s*open)\s*\(\s*" + name + r"\s*[,)]", code)
    if not use or re.search(r"\b" + name + r"\s*=", code[: use.start()]):
        return False
    return any(
        re.match(r'prob1\s*\(\s*"[^"\n]+\.csv"\s*,', caller[m.start() :])
        for m in re.finditer(r"\bprob1\s*\(", masked(caller))
    )


def select(pair, old, proof):
    diff = propose(pair, old, proof)
    if HARD in diff and not (all(z["probe"]["compile"] for z in pair) and fixed_reader(pair[0]["src"])):
        del diff[HARD]
    return diff


def run():
    require(not PRIVATE, "Public experiment only")
    record = scored_order24()
    ids = {r["sample_id"] for r in read(RELEASE / "task2_error_taxonomy.json")["samples"]}
    before = validate(read(RESULTS_DIR / record["file"]), ids, 2, {}, NAMES)
    require(len(before) == 328, "Expected 328 rows")
    inputs = [v13.sources(root, "public", before) for root in (GCC11, RUNS)]
    proofs = read(OUT / "repairs.json")
    review = read(REVIEW)
    require(digest(WIDE / "predictions.json") == review["candidate_sha256"], "Wrong reference")
    wide = validate(read(WIDE / "predictions.json"), ids, 2, {}, NAMES)
    counts = Counter()
    changes = Counter()
    output = []
    checks = []
    for k, row in before.items():
        tags = {NAMES.index(n) + 1 for n in row["taxonomy_error"]}
        pair = [r[k] for r in inputs]
        diff = select(pair, tags, proofs.get(k))
        new = tags | diff.keys()
        require(
            new.issubset({NAMES.index(n) + 1 for n in wide[k]["taxonomy_error"]}), "Unexpected addition"
        )
        if LOOP in diff:
            checks.append(diff[LOOP])
        counts.update(tags)
        changes.update(diff.keys())
        result = dict(taxonomy_error=[NAMES[i - 1] for i in sorted(new)]) if diff else row
        output.append(dict(sample_id=k, output=result))
    after = validate(output, ids, 2, {}, NAMES)
    require(changes == {LOOP: 3, HARD: 2}, "Unexpected change count")
    require(
        sorted(checks)
        == sorted(v["change"] for v in review["name_checks"] if v["passing_edits"] == 1 and v["n"] == 468),
        "Loop holdout mismatch",
    )
    path = DEST / "predictions.json"
    require(not path.exists() or read(path) == output, "Refusing to overwrite a different version")
    write(path, output, prediction=True)
    report = dict(
        base="Task2_Order24",
        base_score=record["public_score"],
        base_sha256=record["sha256"],
        rows=len(output),
        sha256=digest(path),
        public_score=None,
        changed=sum(before[k] != after[k] for k in before),
        additions={NAMES[k - 1]: dict(before=counts[k], added=v) for k, v in changes.items()},
        conditional_max_loss=float(sum(loss_bound(counts[k], v) for k, v in changes.items())),
        filters=[
            "same compilation success in GCC11 and GCC15 for new CSV labels",
            "prob2 calls prob1 with literal CSV path and reader opens parameter",
        ],
        generator="src.experiments.focus24",
    )
    write(DEST / "manifest.json", report)
    print(path, report["sha256"], report["conditional_max_loss"])


if __name__ == "__main__":
    run()
