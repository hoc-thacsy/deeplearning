"""Audit ordinary inputs separately from limiting cases, preserving all P1 gates."""
from collections import Counter

from src.experiments.package_trials import publish
from src.experiments.task1_v6 import GCC11, STABLE, load_evidence, metrics
from src.grading.evidence import DIMS
from src.grading.refined import write
from src.models.joint_llm import PRIVATE
from src.paths import RELEASE, SAMPLE, RUNS, RESULTS_DIR
from src.probes.round13 import OUT as EVIDENCE, key, panel
from src.probes.round13_holdout import disjoint
from src.quickcheck import require, read, validate
from src.submission_archive import digest
from src.tasks.task1_v4 import qwk_upper_bound
from src.verify_submissions import files_1105, BASE_1105

OUT=RUNS/"experiments/task1_v8"
DEST=RESULTS_DIR/"NOP_BAI/02_THU_NGHIEM/Task1_V8"


def supplement(kind, source):
    code_key=key(kind,source)
    def get(group):
        path=EVIDENCE/group/(code_key+".json")
        if not path.exists():
            return {}
        item=read(path)
        require(item["key"]==code_key and item["kind"]==kind,"Probe mismatch")
        return item
    return get("probes").get("runs",{}),get("validation").get("results",[])


def consistent(probes):
    a=probes.get("plain", [])
    return a if a and a == probes.get("optimized",[]) else []


def rule(r, probes, validation, v7):
    x,pts=r["x"],r["v5"]
    kind=x["kind"]
    if x["multi"]:
        if (x["compiled"] and x["pass1"] and not x["blocked"] and not pts[4]
                and x["data"] == x["small"] == [1,1,1] and r.get("p2")==["ok"]*5
                and validation==["ok"]*3 and x["parts"].get("2")=="ok"):
            return "p2", {4:1}
        return None
    trials=consistent(probes)
    if not trials:
        return None
    full=len(trials)==len(list(panel(kind)))
    if x["commented"]:
        old=r["retry"].get("results",[])
        safe={"ok","wrong"}
        # Only a diagnostic copy can run. The actual file still earns no compilation point.
        if (not r["retry"].get("unwrapped") or not pts[2] or not full
                or len(validation)!=len(list(disjoint(kind)))
                or set(trials+validation)-safe or validation.count("ok")*4<3*len(validation)
                or not old or old.count("ok")*2<=len(old)):
            return None
        if set(old+trials+validation)=={"ok"}:
            return "comment_complete",{1:1,3:2,4:1}
        if kind=="arm" and set(old)<={"ok","false_positive","false_negative"}:
            return "comment_partial",{1:1,4:1}
        return None
    if not x["compiled"]:
        return None
    if v7=="complexity" and full and set(trials)<={"silent","crash"}:
        return "no_result",{4:0}
    if v7=="edge_case" and trials==["time","time"]:
        return "no_boundary",{3:0}
    # Award one additional logic point only if the ordinary panel and fresh
    # replication set pass. Retain deductions for the independently tested limits.
    if (not full or trials[:12]!=["ok"]*12 or validation!=["ok"]*len(list(disjoint(kind)))
            or pts[2] not in (2,3) or pts[3]!=1 or not pts[1] or x["hard"] or x["pow"]
            or x["f"]<.60 or "time" in x["counts"]):
        return None
    edge=trials[12:]
    if set(edge)&{"crash","time","silent"} or edge.count("ok")*2 < len(edge):
        return None
    if pts[2]==3 and edge.count("ok")*5 < 4*len(edge):
        return None
    return "logic_"+kind,{2:pts[2]+1}


def apply(before, change):
    pts=[before["rubric"][d] for d in DIMS]
    if change:
        for idx,value in change[1].items():
            pts[idx]=value
    return dict(rubric=dict(zip(DIMS,pts)),total_score=sum(pts))


def run(root):
    public=root==RELEASE
    samples=read(root/"task1_grading.json")["samples"]
    limits={d["name"]:d["range"][1] for d in read(root/"label_space.json")["rubric"]["dimensions"]}
    path=files_1105()[0] if public else OUT.parent/"task1_v6/sample.json"
    expected=BASE_1105[0][3] if public else read(OUT.parent/"task1_v6/report.json")["sample"]["v6_sha256"]
    require(digest(path)==expected,"Task 1 V6 mismatch")
    old=validate(read(path),{s["sample_id"] for s in samples},1,limits,{})
    a,b=[load_evidence(cache,root,samples,old) for cache in (GCC11,RUNS)]
    unstable={k for v in ("gcc11","gcc15") for k,flags in read(STABLE/(v+"_checks.json")).items() if not all(flags)}
    v7=read(OUT.parent/"task1_v7/checks.json")["changes"] if public else {}
    output,edits={},{}
    for k,item in a.items():
        x=item["x"]
        runs,checking=supplement(x["kind"],item["source"])
        chosen=rule(item,runs,checking,v7.get(k))
        if k in unstable or chosen!=rule(b[k],runs,checking,v7.get(k)):
            chosen=None
        if x["blocked"] or b[k]["x"]["blocked"]:
            chosen=None
        out=apply(old[k],chosen)
        require(not x["blocked"] or (out==old[k] and out["total_score"]<=1),"P1 regression")
        if old[k]!=out:
            edits[k]=chosen[0]
        output[k]=out
    records=[dict(sample_id=k,output=o) for k,o in output.items()]
    require(validate(records,set(old),1,limits,{})==output,"Invalid V8")
    dest=OUT/("predictions.json" if public else "sample.json")
    require(not dest.exists() or read(dest)==records,"Changed experiment. Use new version.")
    write(dest,records,prediction=True)
    write(OUT/("changes.json" if public else "sample_changes.json"),edits)
    report=dict(n=len(old),changed=len(edits),by_rule=Counter(edits.values()),
                delta=Counter(output[k]["total_score"]-old[k]["total_score"] for k in edits),
                baseline_sha256=expected,sha256=digest(dest))
    if public:
        scores=[[y["total_score"] for y in rows.values()] for rows in (old,output)]
        report.update(conditional_upper=qwk_upper_bound(*scores,displayed=float(BASE_1105[0][1])),
                      public_score=None)
    else:
        report.update(v6=metrics(samples,old),v8=metrics(samples,output),
                      by_rule_alone={name:metrics(samples,{k:output[k] if edits.get(k)==name else old[k]
                                                          for k in old}) for name in sorted(set(edits.values()))})
    return report


def main():
    require(not PRIVATE,"Public only")
    sample=run(SAMPLE)
    public=run(RELEASE)
    write(OUT/"report.json",dict(sample=sample,public=public))
    print(sample["v6"],sample["v8"],sample["by_rule"],public)
    publish(DEST,{"predictions.json":(OUT/"predictions.json").read_bytes()})


if __name__=="__main__":
    main()
