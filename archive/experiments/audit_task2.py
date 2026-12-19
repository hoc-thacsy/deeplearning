"""Auditable diagnostics. Public counts are predictions, never treated as truth."""
from collections import Counter
import json
from src.paths import RUNS
from src.models.joint_llm import PUBLIC, SAMPLE, KINDS, WORK, clean
from src.quickcheck import read,validate,require
from src.grading.refined import infer,write,refine
from src.grading.task2_v2 import classify
from src.models.run_bandit import f1

VERSIONS={"v1":WORK/"public","v2":RUNS / "task2_v2","v3":RUNS / "refined"}


def scores(y,p):
    macro,micro=f1(y,p)
    return dict(macro=macro,micro=micro,exact=sum(a==b for a,b in zip(y,p)),
                empty=sum(not a for a in p),cardinality=round(sum(map(len,p))/len(p),3))


def profile(root):
    examples,names=infer(root)
    rows=read(root/"task2_error_taxonomy.json")["samples"]
    kinds={r["sample_id"]:KINDS[r["input"]["exam_id"]] for r in rows}
    summary={"size":len(rows),"with_report":sum(bool(r["input"].get("test_report")) for r in rows),
             "with_log":sum(bool(r["input"].get("compile_log")) for r in rows)}
    ablations=("no_first_vote","no_llm_votes","no_warnings","no_extra_probes")
    for row in rows:
        r=examples[row["sample_id"]]
        src=(root/row["input"]["code_file"]).read_text(encoding="utf-8-sig")
        for trial in ablations:
            if trial=="no_extra_probes":
                r[trial]=r["v2"]
                continue
            x=dict(r["x"])
            if trial in ("no_first_vote","no_llm_votes"):
                x["model"]=[0]*7
            if trial=="no_llm_votes":
                x.pop("review",None)
            warnings=[] if trial=="no_warnings" else r["warnings"]
            r[trial]=refine(src,x,warnings,r["detail"],classify(src,x,warnings))
    summary["ablation_changes"]={v:sum(r[v]!=r["v3"] for r in examples.values()) for v in ablations}
    summary["first_vote"]=dict(Counter(r["x"]["model"][6] for r in examples.values()))
    summary["review_count"]=sum("review" in r["x"] for r in examples.values())
    summary["empty_with_symptoms"]=dict(Counter(bug for r in examples.values() if not r["v3"]
        for bug in {a for a,_ in r["detail"].get("checks",[])}-{"ok"}))
    summary["p1_blocked_with_io"]=sum(r["x"]["blocked"] and 2 in r["v3"] for r in examples.values())
    if root==SAMPLE:
        for row in rows:
            examples[row["sample_id"]]["gold"]={names.index(v)+1 for v in row["output"]["taxonomy_error"]}
        y=[r["gold"] for r in examples.values()]
        pred=[r["v3"] for r in examples.values()]
        summary["gold_counts"]={"empty":sum(not a for a in y),"total_labels":sum(map(len,y))}
        summary["metrics"]={v:scores(y,[r[v] for r in examples.values()]) for v in ("v3",*ablations)}
        loo=[f1(y[:i]+y[i+1:],pred[:i]+pred[i+1:])[0] for i in range(len(y))]
        summary["leave_one_out_sensitivity"]=[min(loo),max(loo)]
        summary["compiler_vs_label_disagreements"]=sum((1 in r["gold"])==r["x"]["compiled"]
                                                       for r in examples.values())
    else:
        for variant,folder in VERSIONS.items():
            submitted=validate(read(folder/"task2/predictions.json"),set(examples),2,{},names)
            for k,r in examples.items():
                tags={names.index(v)+1 for v in submitted[k]["taxonomy_error"]}
                if variant in r:
                    require(tags==r[variant],"Baseline mismatch")
                r[variant]=tags
        summary["versions"]={}
        for v in VERSIONS:
            sets=[r[v] for r in examples.values()]
            summary["versions"][v]={"empty":sum(not a for a in sets),"total_labels":sum(map(len,sets)),
                                    "histogram":dict(Counter(map(len,sets)))}
        summary["delta_v2_v3"]={name:[sum(i in r["v3"]-r["v2"] for r in examples.values()),
                                       sum(i in r["v2"]-r["v3"] for r in examples.values())]
                                for i,name in enumerate(names,1)}
    summary["by_family"]={}
    for family in sorted(set(kinds.values())):
        items=[r for k,r in examples.items() if kinds[k]==family]
        def counts(v):
            return [sum(i in r[v] for r in items) for i in range(1,11)]
        summary["by_family"][family]={
            "n":len(items),"v3":counts("v3"),"empty":sum(not r["v3"] for r in items),
            "changed":sum(r["v2"]!=r["v3"] for r in items),
            "failed_compile":sum(not r["x"]["compiled"] for r in items),
            "blocked_p1":sum(r["x"]["blocked"] for r in items),
            "only_logic":sum(r["v3"]=={3} for r in items),
            "only_compile":sum(r["v3"]=={1} for r in items)}
        if root==SAMPLE:
            summary["by_family"][family]["gold"]=counts("gold")
    return summary,names


def main():
    sample,names=profile(SAMPLE)
    public,other=profile(PUBLIC)
    require(names==other,"Different labels")
    seen=set(sample["by_family"])
    public["outside_sample_families"]=sum(v["n"] for k,v in public["by_family"].items() if k not in seen)
    codes=[]
    for root in (SAMPLE,PUBLIC):
        codes.append([clean((root/r["input"]["code_file"]).read_text(encoding="utf-8-sig"))
                      for r in read(root/"task2_error_taxonomy.json")["samples"]])
    public["nonempty_matches_sample"]=sum(bool(code) and code in codes[0] for code in codes[1])
    report={"label_order":names,"sample":sample,"public":public}
    write(RUNS / "task2_audit/report.json",report)
    print(json.dumps(report,ensure_ascii=False))


if __name__=="__main__":
    main()
