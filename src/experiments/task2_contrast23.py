"""Evaluate rare-label controls and produce a separate, unsubmitted Task 2 ablation."""
from collections import Counter

from sklearn.tree import DecisionTreeClassifier
from src.experiments.evaluate_v5 import metrics
from src.grading.refined import write
from src.models.joint_llm import PRIVATE
from src.paths import RUNS
from src.probes.contrast23 import OUT, controls
from src.probes.synthetic_data_generator import NAMES, ALGO, LOGIC
from src.probes.uniq_contrast23 import holdout
from src.quickcheck import read, require, validate
from src.replay_hybrid import SCORED, scored_file
from src.replay_lora import ADAPTER
from src.submission_archive import digest

TARGET = OUT/"Task2_contrast"
STRATEGIES = ("sorted","adjacent","last")


def stable(obs):
    a,b=obs["runs"]
    return a==b and len(a)==40 and "failed" not in a


def vector(obs):
    require(stable(obs),"Need two complete equivalent runs")
    states=obs["runs"][0]
    return [40-states.count("ok"),sum(states.count(x) for x in (*STRATEGIES,"prefix","order")),
            sum(a!=b for a,b in zip(states,states[1:])),len(set(states))]


def crossfit(obs):
    """Never train on the assignment being predicted, even in the synthetic comparison."""
    result={}
    generated={k:(kind,label) for k,kind,_,label in controls()}
    require({k:(v["kind"],v["label"]) for k,v in obs.items() if v["label"]}==generated, "Controls changed")
    for family in sorted({v["kind"] for v in obs.values()}):
        train=[r for r in obs.values() if r["label"] and r["kind"]!=family]
        tree=DecisionTreeClassifier(max_depth=3,min_samples_leaf=2,random_state=42)
        tree.fit([vector(v) for v in train],[v["label"] for v in train])
        for k,r in obs.items():
            if r["kind"]==family and stable(r):
                result[k]=str(tree.predict([vector(r)])[0])
    return result


def strategy(entry):
    runs=entry["runs"]
    if len(runs)!=2 or runs[0]!=runs[1]:
        return None
    n=len(list(holdout()))
    hits=runs[0]["hits"]
    if runs[0]["complete"]!=n or hits["first"]==n:
        return None
    matched=[s for s in STRATEGIES if hits[s]==n]
    return matched[0] if len(matched)==1 else None


def confirmed(r, second, prediction):
    if r["kind"]!="uniq" or prediction!="algorithm" or not stable(r) or not second:
        return None
    require(r["source"]==second["source"],"Source changed")
    method=strategy(second)
    if method and set(r["runs"][0])=={"ok",method}:
        return method
    return None


def run():
    require(not PRIVATE and digest(scored_file(2))==SCORED[2][1],"Public only")
    obs=read(OUT/"observations.json")
    hold=read(OUT/"holdout.json")
    controls_pred=crossfit(obs)
    data=read(RUNS/"experiments/hybrid23plus/gcc11.json")
    sample=[r for r in data if r["split"]=="sample"]
    synthetic=[r for r in data if r["split"]=="synthetic"]
    public={r["key"] for r in data if r["split"]=="public"}
    require(len(sample)==32 and len(synthetic)==439 and len(public)==328,"Invalid splits")
    old=validate(read(scored_file(2)),public,2,{},NAMES)
    lora_path=RUNS/"lora_recheck/inference.json"
    if not lora_path.exists():
        lora_path=RUNS.parent.parent/"runs/v9/controlled/inference.json"
    lora=read(lora_path)
    require(lora["weights"]==ADAPTER,"Wrong LoRA weights")
    probs=lora["probabilities"]
    require(set(probs)==public|{r["key"] for r in sample},"LoRA IDs")
    def support(k):
        return {j for j,p in enumerate(probs[k],1) if p>=.5}
    report=dict(base=SCORED[2][1],lora=ADAPTER,seed=42,public_score=None,
                stable=sum(map(stable,obs.values())),total=len(obs),holdout=len(list(holdout())))
    report["control_confusion"]={kind:Counter(r["label"]+"->"+controls_pred[k]
        for k,r in obs.items() if r["label"] and r["kind"]==kind) for kind in ("arm","name","uniq")}
    matched=[r for r in synthetic if r["key"] in hold]
    report["synthetic"]=dict(n=len(matched),active=Counter(strategy(hold[r["key"]]) or "abstain" for r in matched),
                              algo=sum(ALGO in r["y"] for r in matched))
    report["control_holdout"]=Counter(r["label"]+"->"+str(strategy(hold[k]))
        for k,r in obs.items() if r["label"] and k in hold)
    def test(v):
        scores=metrics([r["y"] for r in sample],[v(r) for r in sample])
        return {k:scores[k] for k in ("macro","micro","fp","fn")}
    report["sample"]=dict(base=test(lambda r:r["rule"]),lora=test(lambda r:support(r["key"])),
        union=test(lambda r:set(r["rule"])|support(r["key"])),
        union_rare=test(lambda r:set(r["rule"])|(support(r["key"])&{7,8,9,10})))
    # Reject mechanisms that earlier generated examples consistently labelled differently.
    conflict=Counter(strategy(hold[r["key"]]) for r in matched
                     if strategy(hold[r["key"]]) and ALGO not in r["y"])
    report["conflicts"]=conflict
    report["mechanisms"]={}
    new=old.copy()
    added={}
    for k,row in old.items():
        labels={NAMES.index(t)+1 for t in row["taxonomy_error"]}
        if k not in obs or LOGIC not in labels or ALGO in labels:
            continue
        method=confirmed(obs[k],hold.get(k),controls_pred.get(k))
        if method:
            report["mechanisms"][k]=method
        if method and method not in conflict:
            added[k]=method
            new[k]=dict(taxonomy_error=[NAMES[i-1] for i in sorted(labels|{ALGO})])
    records=[dict(sample_id=k,output=r) for k,r in new.items()]
    validate(records,public,2,{},NAMES)
    report["public"]=dict(added=Counter(added.values()),changed=len(added),
                         lora_support=sum(ALGO in support(k) for k in added))
    report["matches"]=added
    report["sample_applicable"]=sum(r["kind"]=="uniq" for r in sample)
    if added:
        dest=TARGET/"predictions.json"
        require(not dest.exists() or read(dest)==records,"Local trial differs")
        write(dest,records,prediction=True)
        from src.contrast_archive import scored_result
        report.update(scored_result(2,dest))
    write(TARGET/"report.json",report)
    print({k:v for k,v in report.items() if k!="matches"})


if __name__=="__main__":
    run()
