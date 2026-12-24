"""Task 2. Evaluate loop and literal file errors against the scored Order24 file."""

from collections import Counter
from hashlib import sha256
import re

from src.experiments import task2_v12 as v13
from src.experiments.evaluate_v5 import metrics
from src.experiments.order24 import scored_order24
from src.experiments.task1_v6 import GCC11
from src.experiments.task2_v12 import loss_bound
from src.experiments.task2_v17 import masked, primary_guard
from src.grading.refined import write
from src.models.joint_llm import PRIVATE
from src.paths import RESULTS_DIR, RUNS, RELEASE
from src.probes.loop24 import OUT, candidates, mutations, panels
from src.probes.synthetic_data_generator import HARD, LOOP, NAMES
from src.quickcheck import read, require, validate
from src.submission_archive import digest

DEST = RESULTS_DIR / "NOP_BAI/02_THU_NGHIEM/Task2_LoopFile24"
FUNCTION = re.compile(r"\bprob[1-4]\s*\([^;{}]*\)\s*\{")
CALL = r"\b(?:i?fstream(?:\s+\w+)?|open|prob1|countline|demsodong)\s*\(\s*"
PATH = r'"[^"\n]+\.csv"'
SIZE = re.compile(r"\bfor\s*\([^;]*;\s*\w+\s*<\s*20\s*&&\s*(?:std::)?getline\s*\(")


def file_reason(src):
    """Only inspect exam functions. A file passed from a test main is allowed."""
    code = masked(src)
    for match in FUNCTION.finditer(code):
        depth = 1
        for i in range(match.end(), len(code)):
            depth += (code[i] == "{") - (code[i] == "}")
            if not depth:
                break
        else:
            continue
        body = code[match.end() : i]
        raw = src[match.end() : i]
        if SIZE.search(body):
            return "read_cap"
        for call in re.finditer(CALL, body, re.I):
            if re.match(CALL + PATH, raw[call.start() :], re.I):
                return "csv_literal"
        for var in re.finditer(r"\b(?:auto|string)\s+(\w+)\s*=\s*", body):
            prefix = rf"\b(?:auto|string)\s+{re.escape(var[1])}\s*=\s*"
            init = re.match(prefix + PATH, raw[var.start() :], re.I)
            if not init:
                continue
            tail = body[var.start() + init.end() :]
            key = re.escape(var[1])
            use = re.search(CALL + key + r"\s*[,)]", tail, re.I)
            if use and not re.search(rf"\b{key}\s*=", tail[: use.start()]):
                return "csv_binding"
    return None


def confirmed(proof):
    return (
        len(proof.get("edits", [])) == 1 and len(proof.get("wrong", [])) == 2 and min(proof["wrong"]) >= 2
    )


def propose(pair, old, proof):
    a, b = pair
    src = a["src"]
    kind = a["probe"]["kind"]
    require(b["src"] == src and b["probe"]["kind"] == kind, "Source or problem mismatch")
    changes = {}
    if HARD not in old and kind in ("list", "tree", "battle"):
        reason = file_reason(src)
        if reason:
            changes[HARD] = reason
    if LOOP not in old:
        if all(not row["probe"]["compile"] for row in pair) and primary_guard(pair):
            changes[LOOP] = "first_diagnostic"
        elif proof and confirmed(proof) and all(row["probe"]["compile"] for row in pair):
            require(
                proof["sha256"] == sha256(src.encode()).hexdigest() and proof["kind"] == kind,
                "Stale repair",
            )
            require(proof["n"] == list(map(len, panels(kind))), "Stale input panels")
            changes[LOOP] = proof["edits"][0]
    return changes


def evaluate(left, right, proofs):
    require(left.keys() == right.keys(), "Split mismatch")
    gold = [r["gold"] for r in left.values()]
    require(gold == [right[k]["gold"] for k in left], "Inconsistent gold")
    result = {}
    for cc, rows in (("gcc11", left), ("gcc15", right)):
        base = [rows[k]["V13"] for k in left]
        adds = [propose([left[k], right[k]], old, proofs.get(k)) for k, old in zip(left, base, strict=True)]
        result[cc] = {}
        for name, allowed in [("base", set()), ("loop", {LOOP}), ("file", {HARD}), ("both", {LOOP, HARD})]:
            changes = [allowed.intersection(a) for a in adds]
            labels = [y | z for y, z in zip(base, changes, strict=True)]
            score = metrics(gold, labels)
            result[cc][name] = dict(
                macro=score["macro"],
                micro=score["micro"],
                added=sum(map(len, changes)),
                false_additions=sum(len(z - y) for y, z in zip(gold, changes, strict=True)),
            )
    return result


def experiment():
    proofs = read(OUT / "repairs.json")
    expected = {k: sha256(src.encode()).hexdigest() for k, _, src in candidates() if any(mutations(src))}
    require({k: r["sha256"] for k, r in proofs.items()} == expected, "Rerun src.probes.loop24")
    results = {}
    for split in ("sample", "synthetic"):
        inputs = [v13.sources(root, split, {}) for root in (GCC11, RUNS)]
        for batch in inputs:
            v13.proposals(batch)
        results[split] = evaluate(*inputs, proofs)
    return results


def run():
    require(not PRIVATE, "Public development only")
    proofs = read(OUT / "repairs.json")
    entry = scored_order24()
    tasks = read(RELEASE / "task2_error_taxonomy.json")["samples"]
    ids = {r["sample_id"] for r in tasks}
    require(len(ids) == len(tasks) == 328, "Wrong public split")
    before = validate(read(RESULTS_DIR / entry["file"]), ids, 2, {}, NAMES)
    inputs = [v13.sources(root, "public", before) for root in (GCC11, RUNS)]
    output = []
    counts = Counter()
    added = Counter()
    reasons = Counter()
    for k, old in before.items():
        tags = {NAMES.index(n) + 1 for n in old["taxonomy_error"]}
        counts.update(tags)
        diff = propose([r[k] for r in inputs], tags, proofs.get(k))
        added.update(diff.keys())
        reasons.update(diff.values())
        new = old if not diff else dict(taxonomy_error=[NAMES[i - 1] for i in sorted(tags | diff.keys())])
        output.append(dict(sample_id=k, output=new))
    after = validate(output, ids, 2, {}, NAMES)
    print("Proposed additions", reasons, flush=True)
    local = experiment()
    print("Offline metrics", local, flush=True)
    path = DEST / "predictions.json"
    require(not path.exists() or read(path) == output, "Different existing trial")
    require(len(added) > 0, "Empty trial")
    write(path, output, prediction=True)
    stats = dict(
        base="Task2_Order24",
        base_score=entry["public_score"],
        base_sha256=entry["sha256"],
        public_score=None,
        rows=len(output),
        sha256=digest(path),
        changed=sum(before[k] != after[k] for k in before),
        additions={NAMES[k - 1]: dict(before=counts[k], added=v) for k, v in added.items()},
        reasons=dict(reasons),
        conditional_max_loss=float(sum(loss_bound(counts[k], v) for k, v in added.items())),
        probed=len(proofs),
        local_reference="V13",
        evaluation=local,
    )
    write(DEST / "manifest.json", stats)
    print(path, stats["sha256"])


if __name__ == "__main__":
    run()
