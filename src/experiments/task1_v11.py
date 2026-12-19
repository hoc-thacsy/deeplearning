"""Confirm partial logic credit using paired inputs, then a second seed."""
from collections import Counter

from src.experiments.package_trials import publish
from src.experiments.score_ceiling import ceiling
from src.experiments.task1_v8 import apply, consistent, supplement
from src.experiments.task1_v9 import TRIAL, V8, V8_SHA
from src.grading.refined import write
from src.models.joint_llm import PRIVATE
from src.paths import SAMPLE, RELEASE
from src.probes.task1_components import OUT, jobs, probe
from src.probes.task1_v9 import key
from src.quickcheck import read, validate, require, grading
from src.submission_archive import digest


def proposal(kind, score, paired, replication, v8, v9):
    # Keep all deductions outside of the logic dimension. No extra credit for
    # crash-prone routines, missing counts, or already high logic scores.
    if score["rubric"]["logic"] != 2 or any(len(x)!=24 for x in (paired,replication,v8,v9)):
        return None
    previous = v8 + v9
    if kind == "uniq" and set(previous+paired+replication) <= {"ok","order"}:
        if "order" in previous and "order" in paired and "order" in replication and "ok" in previous:
            return "distinct_set", {2:3}
    if kind == "name" and (set(paired)=={"ok"} and set(replication)<={"ok","nonminimal"}
                           and replication.count("ok")>=20 and previous.count("ok")>=32
                           and set(previous)<={"ok","nonminimal","silent"}):
        return "prefix_logic", {2:3}
    return None


def run(root):
    public = root == RELEASE
    data = read(root/"task1_grading.json")["samples"]
    ids = {r["sample_id"] for r in data}
    dims = read(root/"label_space.json")["rubric"]["dimensions"]
    limits = {d["name"]:d["range"][1] for d in dims}
    part = "public" if public else "sample"
    base = OUT.parent/"task1_v10"
    path = TRIAL/"Task1_V10/predictions.json" if public else base/"sample.json"
    require(digest(path)==read(base/"report.json")[part]["sha256"],"Different V10")
    v10 = validate(read(path),ids,1,limits,{})
    out, changes, stats = v10.copy(),{},Counter()
    for job in jobs(root):
        k,kind,src,_ = job
        stats["eligible"]+=1
        paired=probe(job)
        if not paired:
            continue
        stats["same_complete"]+=1
        if not set(paired)<={"order","ok"}:
            continue
        second=probe(job,True)
        stats["replicated"]+=int(bool(second))
        rec=OUT.parent/"task1_v9/probes"/(key(kind,src)+".json")
        if not rec.exists():
            continue
        entry=read(rec)
        require(entry["key"]==rec.stem and entry["kind"]==kind,"Probe mismatch")
        modes=entry["modes"]
        if modes["-O0"]!=modes["-O2"]:
            continue
        old=consistent(supplement(kind,src)[0])
        change=proposal(kind,v10[k],paired,second,old,modes["-O0"])
        if change:
            changes[k]=change[0]
            out[k]=apply(v10[k],change)
    records=[dict(sample_id=k,output=value) for k,value in out.items()]
    require(validate(records,ids,1,limits,{})==out,"Invalid V11")
    dest=OUT/("predictions.json" if public else "sample.json")
    require(not dest.exists() or read(dest)==records,"Output changed")
    write(dest,records,prediction=True)
    report=dict(sha256=digest(dest),baseline_sha256=digest(path),n=len(out),stats=stats,
                changed=len(changes),by_rule=Counter(changes.values()))
    if public:
        require(digest(V8)==V8_SHA,"Wrong V8 reference")
        scored=validate(read(V8),ids,1,limits,{})
        before,after=[[x[k]["total_score"] for k in out] for x in (scored,out)]
        report.update(changes_from_v8=sum(scored[k]!=out[k] for k in out),
                      conditional_upper=ceiling(before,after,.9090,.9055),public_score=None)
    else:
        report.update(v11=grading([r["output"]["total_score"] for r in data],
                                  [out[r["sample_id"]]["total_score"] for r in data]))
    return report


if __name__=="__main__":
    require(not PRIVATE,"Public only")
    stats=dict(sample=run(SAMPLE),public=run(RELEASE))
    write(OUT/"report.json",stats)
    print(stats)
    publish(TRIAL/"Task1_V11",{"predictions.json":(OUT/"predictions.json").read_bytes()})
