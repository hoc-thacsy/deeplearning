"""Preserve V8 unless the new text adds a testable technical detail from V9."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

from src.experiments import task3_v9 as v9
from src.grading.feedback_audit import audit
from src.grading.guided_feedback import leakage
from src.grading.refined import write
from src.paths import LEVELS_FILE, RELEASE
from src.quickcheck import audit_levels, load, read, require, validate
from src.reproduce_best import feedback_level
from src.submission_archive import digest

OUT = v9.OUT.with_name("task3_v9b")
ORIGINAL_EDIT = v9.edit


def adds_detail(trace):
    issue = trace.get("issue")
    if issue == "bounds":
        index, size = trace.get("index"), trace.get("size")
        return (type(index) is int and type(size) is int and size > 0
                and not 0 <= index < size and bool(trace.get("line")))
    if issue == "overflow":
        return trace.get("operation") in ("nhân","cộng","trừ") and bool(trace.get("line"))
    if issue in ("wrong_count", "different_values"):
        key = "direction" if issue == "wrong_count" else "length"
        return trace.get(key) in ("ít","nhiều")
    return issue == "pow" and bool(trace.get("line"))


def edit(old, kind, level, labels, rec):
    if not rec or not adds_detail(rec):
        return old
    return ORIGINAL_EDIT(old, kind, level, labels, rec)


def run():
    require(not v9.PRIVATE, "Use public inputs only")
    _, _, space, tables, files = load(RELEASE)
    names = space["taxonomy_error"]
    audit_levels(read(LEVELS_FILE), tables[2], space["feedback_level"])
    parent = read(v9.OUT/"report.json")
    require(digest(v9.BASE) == parent["baseline_sha256"] and
            digest(v9.OUT/"predictions.json") == parent["sha256"], "Mismatched V8/V9 inputs")
    before, trial = [validate(read(p),set(files),3,{},names)
                     for p in (v9.BASE, v9.OUT/"predictions.json")]
    traces = read(v9.OUT/"traces.json")
    require(set(traces) == {k for k in before if trial[k] != before[k]}, "Stale observations")
    kept, output, count = {}, [], Counter()
    for k, old in before.items():
        level = feedback_level(tables[2][k]["input"]["target_feedback_level"], space)
        kind = v9.KINDS[tables[2][k]["input"]["exam_id"]]
        tags = sorted(names.index(t)+1 for t in old["taxonomy_error"])
        text = edit(old["feedback"], kind, level, tags, traces.get(k))
        new = dict(old, feedback=text)
        if old != new:
            require(level in (2,3) and new == trial[k], "Unexpected edit")
            v9.check_change(kind,level,tags,text,traces[k])
            kept[k] = traces[k]
            count[level] += 1
        require(not audit(text, level, tags) and not leakage(text,level), "Feedback failed")
        output.append(dict(sample_id=k,output=new))
    with patch.object(v9,"edit",edit), ThreadPoolExecutor(max_workers=3) as pool:
        controls = v9.controls(pool)
    path = OUT/"predictions.json"
    validate(output, set(files), 3, {}, names)
    write(path, output)
    require(read(path)==output, "Serialization mismatch")
    write(OUT/"traces.json", kept)
    result = dict(n=len(output), changed=len(kept), changed_by_level=count,
                  changed_by_issue=Counter(r["issue"] for r in kept.values()), controls=controls,
                  labels_unchanged=len(output), baseline_sha256=digest(v9.BASE), v9_sha256=parent["sha256"],
                  sha256=digest(path), public_score=None)
    write(OUT/"report.json", result)
    print({k:v for k,v in result.items() if k!="controls"})


if __name__ == "__main__":
    run()
