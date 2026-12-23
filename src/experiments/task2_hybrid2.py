"""Task 2 Hybrid 2. Separate training, grouped validation, and rule-gated pruning."""
import argparse
from collections import Counter

from src.experiments.task1_v6 import GCC11
from src.experiments.task2_v17 import primary_guard
from src.experiments.evaluate_v5 import metrics
from src.probes.synthetic_data_generator import NAMES, LOGIC, ALGO, LOOP, COMPILE
from src.models.joint_llm import PRIVATE
from src.paths import SAMPLE, RELEASE
from src.quickcheck import require, validate
from src.replay_hybrid import SCORED, scored_file
from src.submission_archive import digest
import numpy as np
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.model_selection import GroupKFold
from src.grading.refined import write
from src.paths import RUNS
from src.quickcheck import read
P=RUNS/'experiments/hybrid23plus'

OUT = P/"Task2_Hybrid2"


def trees(rows):
    """Public rows are never used to fit. Hold out source groups or entire exam families."""
    require([r['split'] for r in rows] == ["sample"]*32+["synthetic"]*439+["public"]*328,
            "Unexpected split order")
    require(all((r["y"] is None)==(r["split"]=="public") for r in rows), "Unexpected labels")
    X=np.array([[r['f'][s] for s in sorted(r['f'])] for r in rows])
    y=np.array([[int(i in r['y']) for i in range(1,11)] for r in rows if r['y'] is not None])
    wt=np.array([3 if r['split']=='sample' else 1 for r in rows])
    pred=[]
    for field,n in [('group',5), ('kind',6)]:
        groups=np.array([str(r[field]) for r in rows])
        p=np.zeros((len(rows),10))
        splits=GroupKFold(n).split(X[:len(y)], y, groups[:len(y)])
        for train,test in splits:
            require(not set(groups[train]) & set(groups[test]), "Overlap")
            if field=='kind':
                test=np.flatnonzero(np.isin(groups,groups[test]))
            m=ExtraTreesClassifier(n_estimators=160,random_state=42,min_samples_leaf=2,n_jobs=1)
            m.fit(X[train],y[train],sample_weight=wt[train])
            for j,scores in enumerate(m.predict_proba(X[test])):
                if 1 in m.classes_[j]:
                    p[test,j]=scores[:,-1]
        if field=='group':
            m.fit(X[:len(y)],y,sample_weight=wt[:len(y)])
            p[len(y):]=np.array([x[:,-1] for x in m.predict_proba(X[len(y):])]).T
        pred.append(p)
    return np.array(pred)


def refresh():
    from src.experiments.task2_v16 import evidence
    from src.probes import prefix23, raw_output23
    for cc,root in [(11,GCC11),(15,RUNS)]:
        rows=evidence(root)
        for r in rows:
            r["rule"]=sorted(r["rule"])
            if r["y"] is not None:
                r["y"]=sorted(r["y"])
        write(P/f"gcc{cc}.json",rows)
    raw_output23.run()
    prefix23.run()


def consistent_prefix(result):
    if set(result) != {"-O0","-O2"} or result["-O0"] != result["-O2"]:
        return False
    counts=result["-O0"]
    # Invalid concatenations dominate nonoptimal but valid answers.
    invalid=sum(counts.get(s,0) for s in ("wrong","left","right","empty","nul"))
    return sum(counts.values()) == 100 and not counts.get("failed") and invalid > counts.get("prefix",0) > 0


def filter_reason(pair, votes, prefix):
    if any(set(r["rule"]) != {LOGIC, ALGO} for r in pair) or max(votes) >= .20:
        return None
    if pair[0]["kind"] == "name" and consistent_prefix(prefix):
        return "prefix"
    if all(r["f"]["multi"] and r["f"]["parts_missing"] > 0 and r["f"]["parts_wrong"] > 0
           and r["f"]["p1_pass"] for r in pair):
        return "incomplete"
    return None


def guards():
    # Reuse V17b's first-error rule. Do not infer a loop error from later diagnostics.
    from src.probes.task1_recheck import grading_inputs
    selected=set()
    for root in (SAMPLE, RELEASE):
        for k, _, source in grading_inputs(root):
            pair = [dict(src=source,probe=read(cc/"rl/tests"/(k+".json"))) for cc in (GCC11,RUNS)]
            if all(not r["probe"]["compile"] for r in pair) and primary_guard(pair):
                selected.add(k)
    return selected


def build():
    require(not PRIVATE, "Development only")
    require(digest(scored_file(2))==SCORED[2][1],"Unexpected baseline")
    data=[read(P/f"gcc{i}.json") for i in (11,15)]
    tables = [{r["key"]:r for r in rows} for rows in data]
    require(all(len(t)==799 for t in tables) and tables[0].keys()==tables[1].keys(),"Missing evidence")
    # Each cache may be ordered differently, so align scores by key.
    views=[]
    for rows in data:
        pred=trees(rows)
        views.append({r["key"]:pred[:,i,ALGO-1].tolist() for i,r in enumerate(rows)})
    prefix=read(P/"prefix.json")
    raw=read(P/"raw.json")
    loop=guards()
    old=validate(read(scored_file(2)),{k for k,r in tables[0].items() if r["split"]=="public"},2,{},NAMES)
    report={"seed":42,"base_sha256":SCORED[2][1],"public_score":None,
            "raw_output":{"programs":len(raw),"stable":sum(a["-O0"]==a["-O2"] for a in raw.values())}}
    predictions=old.copy()
    for split in ("sample","synthetic","public"):
        keys=[k for k,r in tables[0].items() if r["split"]==split]
        reasons={}
        unguarded=set()
        for k in keys:
            pair=[t[k] for t in tables]
            require(all(pair[0][f]==pair[1][f] for f in ("group","kind","y","split")), "Mismatched examples")
            if split=="public":
                expected=sorted(NAMES.index(n)+1 for n in old[k]["taxonomy_error"])
                for r in pair:
                    require(r["rule"]==expected or (r["kind"]=="uniq" and r["rule"]==[ALGO] and not expected),
                            "Unexpected change from V13")
                    r["rule"]=expected
            votes=views[0][k]+views[1][k]
            if max(votes)<.20 and all(ALGO in r["rule"] for r in pair):
                unguarded.add(k)
            why=filter_reason(pair,votes,prefix.get(k,{}))
            if k in loop and all(COMPILE in r["rule"] and LOOP not in r["rule"] for r in pair):
                why="guard"
            if why:
                reasons[k]=why
        out=report[split]=dict(n=len(keys),by_rule=Counter(reasons.values()),ungated=len(unguarded))
        if split!="public":
            removed=[k for k,reason in reasons.items() if reason!="guard"]
            out["algo_positives"]=Counter(tables[0][k]["kind"] for k in keys if ALGO in tables[0][k]["y"])
            out["true_algo_removed"]=sum(ALGO in tables[0][k]["y"] for k in removed)
        if split=="synthetic":
            out["origins"]=len({str(tables[0][k]["group"]) for k in reasons})
        for cc,tab in zip(("gcc11","gcc15"),tables):
            for version in ("base","ungated","guard","prefix","incomplete","combined"):
                results=[]
                for k in keys:
                    tags=set(tab[k]["rule"])
                    reason=reasons.get(k)
                    if version=="ungated" and k in unguarded:
                        tags.discard(ALGO)
                    elif reason and version in ("combined",reason):
                        if reason=="guard":
                            tags.add(LOOP)
                        else:
                            tags.remove(ALGO)
                    results.append(tags)
                    if split=="public" and version=="combined" and reason:
                        predictions[k]={"taxonomy_error":[NAMES[j-1] for j in sorted(tags)]}
                if split!="public":
                    score=metrics([tab[k]["y"] for k in keys],results)
                    out.setdefault(cc,{})[version]={field:score[field] for field in ("macro","micro")}
        print(split,out,flush=True)
    records=[dict(sample_id=k,output=r) for k,r in predictions.items()]
    validate(records,set(old),2,{},NAMES)
    require(any(predictions[k]!=old[k] for k in old),"No change")
    path=OUT/"predictions.KHONG_NOP.json"
    if not path.exists():
        write(path,records,prediction=True)
    require(read(path)==records,"Conflicting local trial")
    from src.experiments.hybrid_regression import result
    report.update(result(2, path))
    write(OUT/"report.json",report)
    print(report["sha256"])


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--refresh",action="store_true",help="Recreate evidence on Linux/WSL")
    require(not PRIVATE, "Development only")
    if parser.parse_args().refresh:
        refresh()
    build()
