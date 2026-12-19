"""Offline V10 experiment. Is an extra algorithm label justified by a single tie bug?

Read Task 2 only. Run both copies of each candidate under Bubblewrap. No changes
to the submission, evidence caches, reference outputs or archived predictions.
"""
from itertools import combinations
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from src.experiments.task2_protocol import records, similarity
from src.grading.evidence import features
from src.grading.refined import infer, refine, write
from src.grading.task2_v2 import classify, compare
from src.grading.task2_v7 import synthetic, variants
from src.paths import RELEASE, RESULTS_DIR, RUNS, SAMPLE
from src.probes.detail_probes import explain, extra_cases
from src.probes.probe_cpp import build, cases, sandbox
from src.probes.probe_v9 import OUT as V9_CACHE, key, run_code
from src.probes.synthetic_data_generator import ALGO, LOGIC, NAMES, STYLE, evidence
from src.quickcheck import read, require, validate
from src.submission_archive import digest, V9_PATH, V9_SHA
from src.tasks.task2_v9 import drop_io

OUT = RUNS / "experiments/task2_v10"
ARCHIVE = RESULTS_DIR / V9_PATH
REBUILT = RUNS / "experiments/rebuilt/task2/predictions.json"
# Counts recorded alongside the scored V9 file in docs/BAO_CAO_VI.md.
REPORTED = dict(labels=372, io=22, hard_code=11, empty=85)
HISTORY = tuple(cases("name")) + tuple(extra_cases("name"))


def boundary_cases():
    """Nine triples differing only in one first-name letter, inside the exam bounds."""
    for prefix, tail in (("q", "z"), ("saa", "aa"), ("k" + "a"*6, "ab")):
        for boundary in "cmy":
            last = boundary + "ji"
            for shift in (-1, 0, 1):
                first = prefix + chr(ord(boundary) + shift) + tail
                best = min(first[:i] + last[:j] for i in range(1, len(first)+1)
                           for j in range(1, len(last)+1))
                yield f"{first} {last}\n", best


def tie_oracle(stdin):
    first, last = stdin.split()
    pos = 1
    while pos < len(first) and first[pos] <= last[0]:
        pos += 1
    return first[:pos] + last[0]


FRESH = tuple(boundary_cases())
PROFILE = tuple(explain("name", s, best, tie_oracle(s)) for s, best in HISTORY)
# Match a loop that keeps equality, or a break that fails to stop at equality.
COMPARE = re.compile(r"\b\w+\s*\[\s*[a-zA-Z_]\w*\s*\]\s*(<=|>)\s*\w+\s*\[\s*0\s*\]")


def change_comparison(code):
    found = list(COMPARE.finditer(code))
    if len(found) != 1:
        return None
    op = found[0]
    strict = "<" if op[1] == "<=" else ">="
    return code[:op.start(1)] + strict + code[op.end(1):]


def matches(code, tie):
    with TemporaryDirectory(dir="/tmp") as tmp:
        folder = Path(tmp)
        if not build(folder, code)[0]:
            return False
        for stdin, best in FRESH + HISTORY:
            status, out = sandbox(folder, ["./main"], stdin)
            if status or out.strip() != (tie_oracle(stdin) if tie else best):
                return False
    return True


def revise(code, kind, detail, base):
    if kind != "name" or base - {STYLE} != {LOGIC, ALGO} or detail.get("probe_error"):
        return base
    if tuple(v for v, _ in detail.get("checks", ())) != PROFILE:
        return base
    edited = change_comparison(code)
    if edited and matches(code, tie=True) and matches(edited, tie=False):
        return base - {ALGO}
    return base


def from_v7(code, x, detail, v7):
    # Synthetic and sample V9 use the original IO check. Never populate its cache.
    base = set(v7)
    if x["kind"] == "uniq" and 2 in base:
        cache = V9_CACHE / (key(code) + ".json")
        if cache.exists():
            data = read(cache)
            require(data["key"] == key(code), "Stale V9 check")
            counts = data["counts"]
        else:
            counts = run_code(code, paired=True)
        if drop_io(detail, counts):
            base.remove(2)
    return dict(kind=x["kind"], v9=base, v10=revise(code, x["kind"], detail, base))


def without_qwen(row):
    code, w, d = row["source"], row["warnings"], row["detail"]
    x = features(code, row["probe"], [0]*7)
    v3 = refine(code, x, w, d, classify(code, x, w))
    return from_v7(code, x, d, variants(x, d, v3)["v7"])


def controls():
    """A separate break-based implementation with correct, tie and unrelated faults."""
    template = """#include <iostream>
#include <string>
int main(){
    std::string first,last;
    std::cin>>first>>last;
    std::size_t end=1;
    for(;end<first.size();++end){
        if(first[end] OP last[0]) break;
    }
    std::cout << first.substr(0,end) << LAST;
}"""
    checks = {}
    for label, op, last in [("correct", ">=", "last[0]"), ("tie", ">", "last[0]"),
                             ("whole_last", ">=", "last"), ("double_fault", ">", "last"),
                             ("reversed", "<", "last[0]"),
                             ("long_pair", ">", "last[0]")]:
        code = template.replace("OP", op).replace("LAST", last)
        if label == "long_pair":
            # A second fault invisible on the 36 earlier cases.
            code = code.replace("std::cout", "if(first.size()==10 && last.size()==3) return 0; std::cout")
        ev = evidence(dict(code=code, kind="name"))
        require(ev["probe"]["compile"] and len(ev["detail"].get("checks", [])) == len(HISTORY),
                "Incomplete control")
        row = without_qwen(dict(source=code, **ev))
        require((row["v9"] != row["v10"]) == (label == "tie"), "Control failed: " + label)
        if label == "correct":
            require(not row["v9"] and matches(code, tie=False), "Correct control failed")
        if label == "long_pair":
            require(tuple(v for v, _ in ev["detail"]["checks"]) == PROFILE, "Control not masked")
        checks[label] = {v: sorted(row[v]) for v in ("v9", "v10")}
    return checks


def evaluate(rows):
    changed = [r for r in rows.values() if r["v9"] != r["v10"]]
    return dict(n=len(rows), name=sum(r["kind"] == "name" for r in rows.values()),
                changed=len(changed), affected_seeds=sorted({r["seed"] for r in changed if "seed" in r}),
                removed_true=sum(ALGO in r["gold"] for r in changed),
                scores={v: compare(rows, NAMES, v) for v in ("v9", "v10")})


def sensitivity(rows):
    deltas = {}
    for seed in sorted({r["seed"] for r in rows.values()}):
        rest = {k:r for k,r in rows.items() if r["seed"] != seed}
        m = evaluate(rest)["scores"]
        deltas[seed] = {f: round(m["v10"][f]-m["v9"][f], 5) for f in ("macro", "micro")}
    return deltas


def baseline(rows):
    """Compare by ID only when both sources exist. Counts cannot prove equality."""
    saved = {}
    report = {}
    for key, path in [("archive", ARCHIVE), ("rebuilt", REBUILT)]:
        if not path.is_file():
            continue
        old = validate(read(path), set(rows), 2, {}, NAMES)
        saved[key] = old
        labels = [v["taxonomy_error"] for v in old.values()]
        stats = dict(labels=sum(map(len, labels)), io=sum(NAMES[1] in y for y in labels),
                     hard_code=sum(NAMES[8] in y for y in labels), empty=labels.count([]))
        report[key] = dict(sha256=digest(path), counts=stats,
                           minus_scored_counts={k: stats[k]-n for k,n in REPORTED.items()})
    verified = [k for k in saved if report[k]["sha256"] == V9_SHA]
    if len(saved) == 2:
        report["different_label_sets"] = sum(set(saved["archive"][k]["taxonomy_error"]) !=
                                             set(saved["rebuilt"][k]["taxonomy_error"]) for k in rows)
    active = verified[0] if verified else "rebuilt" if "rebuilt" in saved else "name_without_qwen"
    report["selected"] = active
    return saved.get(active), bool(verified), report


def public(rows):
    old, verified, info = baseline(rows)
    subset = {k:r for k,r in rows.items() if r["exam"] == "name"}
    if old is not None:
        after = {}
        for k, r in subset.items():
            before = {NAMES.index(n)+1 for n in old[k]["taxonomy_error"]}
            after[k] = revise(r["source"], r["exam"], r["detail"], before)
        changed = [k for k in subset if len(after[k]) != len(old[k]["taxonomy_error"])]
    else:
        trials = {k: without_qwen(r) for k,r in subset.items()}
        changed = [k for k,r in trials.items() if r["v9"] != r["v10"]]
    similarities = [similarity(rows[a]["grams"], rows[b]["grams"]) for a,b in combinations(changed,2)]
    result = dict(n=len(rows), name=len(subset), v9_sha_verified=verified, baseline=info, changed=len(changed),
                  max_changed_similarity=round(max(similarities), 4) if similarities else None)
    if old is not None and changed:
        for k in changed:
            old[k]["taxonomy_error"].remove(NAMES[ALGO-1])
        candidate = [dict(sample_id=k, output=v) for k,v in old.items()]
        validate(candidate, set(rows), 2, {}, NAMES)
        dest = (OUT if verified else OUT / "rebuilt") / "predictions.json"
        write(dest, candidate, prediction=True)
        require(read(dest) == candidate, "Candidate serialization mismatch")
        result["candidate_sha256"] = digest(dest)
        result["candidate_source"] = "scored" if verified else "unverified_rebuild"
    return result


def main():
    sample, names = records(SAMPLE, True)
    unlabeled, space = records(RELEASE, False)
    require(names == space == NAMES and len(unlabeled) == 328, "Unexpected Task 2 release")
    labeled = {k:dict(gold={i for i,y in enumerate(r["y"],1) if y}, **without_qwen(r))
               for k,r in sample.items()}
    report = dict(history=len(HISTORY), fresh=len(FRESH), fresh_ties=sum(tie_oracle(s)!=b for s,b in FRESH),
                  sample_qwen=False, synthetic_qwen=False, controls=controls(), sample=evaluate(labeled))
    # Only use a complete sample review pass. Never write or request model predictions.
    targets = []
    for k, row in sample.items():
        x = features(row["source"], row["probe"], [0]*7)
        if (x["compiled"] and not x["blank"] and (not x["good"] or x["pow"])
                and not (x["multi"] and x["pass1"] and all(x["parts"].get(i)=="ok" for i in "234"))):
            targets.append(k)
    if (all((RUNS/"rl/llm"/(k+".json")).is_file() for k in sample)
            and all((RUNS/"rl/review"/(k+".json")).is_file() for k in targets)):
        full, _ = infer(SAMPLE)
        report["sample_without_qwen"] = report["sample"]
        for k, row in full.items():
            x, d = row["x"], row["detail"]
            v7 = variants(x, d, row["v3"])["v7"]
            labeled[k].update(from_v7(sample[k]["source"], x, d, v7))
        report.update(sample_qwen=True, sample=evaluate(labeled))
    syn = synthetic(NAMES, extra=from_v7)
    report["synthetic"] = evaluate(syn)
    report["simple"] = evaluate({k:r for k,r in syn.items() if r["mutations"] <= 1})
    report["leave_one_seed_out"] = sensitivity(syn)
    report["public"] = public(unlabeled)
    write(OUT / "metrics.json", report)
    for key in ("sample", "synthetic", "simple"):
        r = report[key]
        print(key, r["n"], r["changed"], [(m["macro"], m["micro"]) for m in r["scores"].values()])
    print("public", report["public"])


if __name__ == "__main__":
    main()
