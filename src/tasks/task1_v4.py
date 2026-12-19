"""Retain Task 1 V2 unless an unmeasured P2-P4 passes all independent checks."""
from collections import Counter
from statistics import mean

from src.paths import RESULTS_DIR, RUNS
from src.grading.evidence import DIMS
from src.grading.improve_task13 import grade, load_rows
from src.probes.probe_task1_v4 import jobs, OUT
from src.quickcheck import read, require, validate, grading
from src.grading.refined import PUBLIC, SAMPLE, write
from src.submission_archive import EXPECTED, V4_PATH, V4_SHA, digest
from src.grading.task2_v7 import save_candidate

BASE = RUNS / "KHO_KHONG_NOP/DIEM_THAP/Task1_V2_0.8973.json"
DEST = RESULTS_DIR / V4_PATH
REPORT = RUNS / "v10/task1_v4.json"
CASES = {"2":5, "3":5, "4":10}


def qwk_upper_bound(before, after, displayed=0.8973):
    """Conservative bound for standard QWK, fixed 0..10, same unweighted public IDs."""
    require(len(before)==len(after)>0 and all(0<=x<=10 for x in before+after), "Invalid scores")
    center = mean(after)
    lower = sum((x-center)**2 for x in after)
    require(lower>0, "Zero prediction variance")
    # Endpoint maxima over every possible reference in [0,10] and its mean.
    observed = sum(max((a-y)**2-(b-y)**2 for y in (0,10)) for a,b in zip(before,after))
    expected = max(sum((b-y)**2-(a-y)**2 for a,b in zip(before,after)) for y in (0,10))
    return min(1.0,displayed+0.00005+(observed+(1-displayed+0.00005)*max(0,expected))/lower)


def recover(row, diagnostics):
    x = row["x"]
    if not (x["multi"] and x["compiled"] and x["pass1"] and not x["blocked"]):
        return row
    parts = dict(x["parts"])
    for part,checks in diagnostics.items():
        if (part in CASES and part not in x["missing"] and parts.get(part) is None
                and checks == ["ok"]*CASES[part]):
            parts[part] = "ok"
    return dict(row,x=dict(x,parts=parts))


def compute(root):
    rows,names,retries = load_rows(root)
    limits = {d["name"]:d["range"][1] for d in read(root/"label_space.json")["rubric"]["dimensions"]}
    diagnostics = {k:{} for k in rows}
    stats = Counter()
    for k,p,_,expected,key in jobs(root,rows):
        rec = read(OUT/(key+".json"))
        checks = rec["checks"]
        require(key==rec["key"] and rec["part"]==p, "Stale function probe")
        require(len(expected)==CASES[p] and (checks==["unsupported"] or
                (len(checks)==len(expected) and set(checks)<={"ok","wrong","timeout","crash"})), "Bad checks")
        diagnostics[k][p]=checks
        stats["functions"]+=1
        stats["unmeasured_before"]+=int(p not in rows[k]["x"]["parts"])
        stats["adapted"]+=int(rec["adapted"])
        stats["unsupported"]+=int(checks==["unsupported"])
        stats["executions"]+=len(checks) if checks!=["unsupported"] else 0
        stats["all_pass"]+=int(checks==["ok"]*len(expected))
    report = dict(diagnostics=dict(stats))
    baseline, output, changes = {}, [], Counter()
    for k,r in rows.items():
        pts = grade(r,retries.get(k,{}))[0]
        baseline[k] = dict(rubric=dict(zip(DIMS,pts)),total_score=sum(pts))
        tested = recover(r,diagnostics[k])
        points = grade(tested,retries.get(k,{}))[0]
        if points!=pts:
            require(r["x"]["pass1"] and not r["x"]["blocked"] and sum(points)>sum(pts),"Unexpected grade")
            changes[f"{sum(pts)} to {sum(points)}"]+=1
        require(not r["x"]["blocked"] or sum(points)<=1,"P1 gate failed")
        output.append(dict(sample_id=k,output=dict(rubric=dict(zip(DIMS,points)),total_score=sum(points))))
    new = validate(output, set(rows), 1, limits, names)
    report.update(n=len(rows),changed=sum(changes.values()),changes=dict(changes))
    return report, baseline, output, new, limits, names


def score(root):
    report, baseline, output, new, limits, names = compute(root)
    rows = baseline.keys()
    if root==SAMPLE:
        gold = {r["sample_id"]:r["output"]["total_score"] for r in read(root/"task1_grading.json")["samples"]}
        for ver,data in (("v2",baseline),("v4",new)):
            report[ver]=grading(list(gold.values()),[data[k]["total_score"] for k in gold])
    else:
        base = RUNS / "reproduced/task1/predictions.json"
        if not base.exists():
            base = BASE
        require(digest(base)==EXPECTED[0] and validate(read(base),set(rows),1,limits,names)==baseline,
                "Task 1 baseline mismatch")
        require(report["changed"]==2, "Unexpected changes for the scored V4 release")
        if report["changed"]:
            report["conditional_qwk_upper"]=qwk_upper_bound(
                [baseline[k]["total_score"] for k in rows],[new[k]["total_score"] for k in rows])
            report["sha256"]=save_candidate(DEST,output,set(rows),1,limits,names)
            require(report["sha256"]==V4_SHA,"Task 1 V4 hash mismatch")
    return report


def main():
    controls=read(OUT.parent/"controls.json")
    require(controls=={kind+p:n for kind in ("list","tree","battle") for p,n in CASES.items()},
            "Check independent harness controls first")
    result=dict(sample=score(SAMPLE),public=score(PUBLIC))
    write(REPORT,result)
    print(result)


if __name__=="__main__":
    main()
