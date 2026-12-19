"""Reproduce the retired V8 rules for comparison only. Use V7 for submissions."""
from collections import Counter
import re

from src.paths import RUNS
from src.models.joint_llm import clean
from src.quickcheck import read, require, validate
from src.grading.refined import PUBLIC, SAMPLE, infer, write
from src.submission_archive import digest, historical
from src.grading.task2_v2 import compare, omit_main
from src.grading.task2_v7 import EXPERIMENTS, REPORTS, synthetic, variants

BASE = RUNS / "KHO_KHONG_NOP/DIEM_THAP/Task2_V7_0.3612.json"
DEST = EXPERIMENTS / "Task2_V8/predictions.json"
HARD = 9
CSV = r'"[^"\n]+\.csv"'
DIRECT = re.compile(r'\b(?:i?fstream|prob1)\s*\(\s*' + CSV + r'\s*[,)]', re.I)
ASSIGNED = re.compile(r'\b(?:string|auto)\s+(\w+)\s*=\s*' + CSV, re.I)
LIMIT = re.compile(r'\bfor\s*\([^;]*\b(\w+)\s*=\s*0\s*;\s*\1\s*<\s*20\b\s*&&\s*'
                   r'(?:std::)?getline\s*\(')


def fixed_input(code):
    body = omit_main(clean(code))
    if DIRECT.search(body):
        return "literal"
    for match in ASSIGNED.finditer(body):
        var = re.escape(match[1])
        # Restrict the use to the same block, before any reassignment.
        following = re.split(r'[{}]|\b' + var + r'\s*=(?!=)', body[match.end():], 1)[0]
        if re.search(r'\b(?:\w*(?:read|count|load|open)\w*|prob1|i?fstream\s+\w+)\s*\(\s*'
                     + var + r'\s*[,)]', following, re.I):
            return "assigned"
    if LIMIT.search(body):
        return "limit"
    return None


def options(code, x, detail, v7):
    reason = fixed_input(code) if x["multi"] and HARD not in v7 else None
    result = {"reason": reason}
    if reason:
        result["evidence"] = evidence(x)
    for label, reasons in (("filename", {"literal","assigned"}), ("size", {"limit"}),
                           ("v8", {"literal","assigned","limit"})):
        result[label] = v7 | {HARD} if reason in reasons else set(v7)
    # Independent alternative: do not treat a few coincidental token matches
    # as proof of a missing count when the normal format is demonstrably present.
    checks = Counter(b for b, _ in detail.get("checks", []))
    io = set(v7)
    if (x["kind"] == "uniq" and checks["ok"] > sum(checks.values()) / 2
            and checks["missing_count"] and checks["wrong_count"]
            and set(checks) <= {"ok","missing_count","wrong_count","bounds"}):
        io.discard(2)
    result["io_only"] = io
    return result


def evidence(x):
    """Summarize what was actually observed, separately from the regex match."""
    if not x.get("compiled"):
        return "no_executable"
    if x.get("data") == "crash" or x.get("small") == "crash":
        return "crash"
    if all(isinstance(p, list) and p[:2] == [1, 1] for p in (x.get("data"), x.get("small"))):
        return "count_and_names_match_both_sizes"
    return "inconclusive"


def collect(root):
    rows, names = infer(root)
    data = read(root / "task2_error_taxonomy.json")["samples"]
    out = {}
    for row in data:
        k = row["sample_id"]
        item = rows[k]
        x, d = item["x"], item["detail"]
        code = (root / row["input"]["code_file"]).read_text(encoding="utf-8-sig")
        v7 = variants(x, d, item["v3"])["v7"]
        out[k] = dict(v7=v7, **options(code, x, d, v7))
        if root == SAMPLE:
            out[k]["gold"] = {names.index(n)+1 for n in row["output"]["taxonomy_error"]}
    require(out.keys() == rows.keys() and len(out) == len(data), "Mismatched input")
    return out, names


def metrics(rows, names):
    return {v:compare(rows, names, v) for v in ("v7", "filename", "size", "v8", "io_only")}


def delta_counts(rows):
    return {key: sum(r[key] != r["v7"] for r in rows.values())
            for key in ("filename", "size", "v8", "io_only")}


def audit_branches(sample, syn, public):
    """Test each active rule separately. Unrelated validation gains cannot support it."""
    counts = {key:delta_counts(rows) for key, rows in
              (("sample", sample), ("synthetic", syn), ("public", public))}
    unsupported = [key for key in ("filename", "size") if counts["public"][key]
                   and not (counts["sample"][key] or counts["synthetic"][key])]
    return dict(changes=counts, untested_public_rules=unsupported)


def audit_delta(old, new, label):
    """Compare by ID, independent of JSON ordering. This analysis is for additions only."""
    require(old.keys() == new.keys(), "Different IDs")
    before = {k:set(r["taxonomy_error"]) for k,r in old.items()}
    after = {k:set(r["taxonomy_error"]) for k,r in new.items()}
    require(all(before[k] <= after[k] <= before[k] | {label} for k in before),
            "Expected only hard-code additions")
    return dict(changed=sum(before[k] != after[k] for k in before),
                total=[sum(map(len, group.values())) for group in (before, after)],
                hard_code=[sum(label in tags for tags in group.values()) for group in (before, after)])


def decline_bound(added, old_micro, new_micro):
    """Upper bound on extra true positives under standard unweighted pooled Micro-F1."""
    # F_old = 2 TP / D. A decline implies 2 * extra_TP < added * F_old.
    # Use the upper rounding endpoint of the displayed value for a conservative bound.
    import math
    require(added > 0 and 0 <= new_micro < old_micro <= 1, "Expected additions and a Micro-F1 decline")
    return math.ceil(added * (old_micro + 0.00005) / 2) - 1


def main():
    sample, names = collect(SAMPLE)
    public, labels = collect(PUBLIC)
    require(names == labels and names[HARD-1] == "Lỗi hard-code", "Wrong label space")
    syn = synthetic(names, extra=options)
    report = {}
    for group, rows in (("sample", sample), ("synthetic", syn),
                        ("simple", {k:r for k,r in syn.items() if r["mutations"] <= 1})):
        report[group] = dict(n=len(rows), scores=metrics(rows, names))
        print(group, {k:(v["macro"], v["micro"]) for k,v in report[group]["scores"].items()})
    require(digest(BASE) == read(REPORTS / "task2_v7.json")["public"]["sha256"], "V7 hash")
    saved = validate(read(BASE), set(public), 2, {}, names)
    output = []
    for k,r in public.items():
        require([names[i-1] for i in sorted(r["v7"])] == saved[k]["taxonomy_error"], "V7 mismatch")
        require(r["v7"] <= r["v8"] <= r["v7"] | {HARD}, "Unexpected change")
        output.append(dict(sample_id=k, output=dict(taxonomy_error=[names[i-1] for i in sorted(r["v8"])])))
    archived = historical(DEST)
    require(read(archived) == output, "Retired V8 differs from the archived output")
    actual = validate(read(archived), set(public), 2, {}, names)
    diff = audit_delta(saved, actual, names[HARD-1])
    require(diff["changed"] == 4 and len(public) == 328, "Unexpected comparison for 18 Dec")
    # The two screenshots describe these historical artifacts only, never training targets.
    require(digest(BASE) == "a9e64cef96f912fc726e6cadec934b2b133185b44b6358ddd364dea5a50deed6"
            and digest(archived) == "f42b8cddbf0e6754b91bcb82d54cd559dec72de8d3b2fd1f7925c8f822d2576b",
            "Wrong scored artifacts")
    report["ablation"] = audit_branches(sample, syn, public)
    report["comparison"] = dict(**diff, macro=[0.3612,0.3512], micro=[0.4852,0.4822],
                                max_added_tp_if_standard_micro=decline_bound(diff["changed"], 0.4852, 0.4822))
    report["public"] = dict(n=len(public), changes=Counter(r["reason"] for r in public.values() if r["reason"]),
                            evidence=Counter(r["evidence"] for r in public.values() if r["reason"]),
                            alternatives=delta_counts(public),
                            sha256=digest(archived))
    print(report["public"])
    print(report["ablation"])
    print(report["comparison"])
    write(REPORTS / "task2_v8.json", report)


if __name__ == "__main__":
    main()
