"""Train contextual UCB policies on labeled examples only, score out of fold, predict public."""
from collections import Counter, defaultdict
from pathlib import Path
import hashlib
import math
import random
import re
import json
import argparse

from src.paths import LEVELS_FILE
from src.models.joint_llm import PUBLIC,SAMPLE,WORK,clean,make_prompt
from src.grading.evidence import DIMS,features,score,labels_for,feedback
from src.quickcheck import read,load,require,validate,grading,audit_levels

SEED=42
ARMS=(4,4,2)
STEPS=180


def prepare(root):
    exams,limits,space,tables,files=load(root)
    labels=space["taxonomy_error"]
    level_index={rule["level"]:i+1 for i,rule in enumerate(space["feedback_level"])}
    if root==PUBLIC and LEVELS_FILE.exists():
        print(audit_levels(read(LEVELS_FILE),tables[2],space["feedback_level"]))
    examples={}
    for k,code in files.items():
        probe=read(WORK/"tests"/(k+".json"))
        model=read(WORK/"llm"/(k+".json"))
        exam=exams[tables[0][k]["input"]["exam_id"]]
        key=hashlib.sha256((model["digest"]+make_prompt(exam,code)).encode()).hexdigest()
        require(key==model["key"],"Stale LLM record: "+k)
        x=features(code,probe,model["values"])
        x["digest"]=model["digest"]
        x["group"]=hashlib.sha256(clean(code).encode()).hexdigest()
        x["context"]="multi" if x["multi"] else "single"
        path=WORK/"review"/(k+".json")
        if path.exists():
            x["review"]=read(path)["index"]
        x["scores"]=[score(x,i) for i in range(ARMS[0])]
        x["errors"]=[labels_for(x,i) for i in range(ARMS[1])]
        x["level"]=level_index[tables[2][k]["input"]["target_feedback_level"]]
        examples[k]=x
    return examples,tables,limits,labels


def truth(tables,labels):
    # Called only on the sample split. Teacher comments are isolated from the T1/T2 reward functions.
    a,b,c=tables
    return {k:([a[k]["output"]["rubric"][f] for f in DIMS],
               [1+labels.index(v) for v in b[k]["output"]["taxonomy_error"]],
               c[k]["output"]["feedback"]) for k in a}


def f1(y,p):
    tp=Counter()
    den=Counter()
    for a,b in zip(y,p):
        tp.update(set(a)&set(b))
        den.update(a)
        den.update(b)
    macro=sum(2*tp[i]/den[i] for i in range(1,11) if den[i])/10
    micro=2*sum(tp.values())/max(1,sum(den.values()))
    return round(macro,5),round(micro,5)


def lexical(a,b):
    # Word-set overlap is only a weak diagnostic proxy, never an official T3 score.
    aa,bb=(set(re.findall(r'\w+',t.lower())) for t in (a,b))
    return 2*len(aa&bb)/max(1,len(aa)+len(bb))


def safety(level,text):
    if not text.strip() or (level<=2 and re.search(r'\x60|#include|std::|[{}]|;|==|<=|>=|->|thay .* thành|hãy sửa',text,re.I)):
        return False
    if level==1 and re.search(r'\bdòng\b|vòng lặp|hàm |mảng|biên dịch|lỗi |P[1-4]',text,re.I):
        return False
    return True


def metrics(ids,gold,pred):
    g=[gold[k] for k in ids]
    p=[pred[k] for k in ids]
    totals=grading([sum(v[0]) for v in g],[sum(v[0]) for v in p])
    macro,micro=f1([v[1] for v in g],[v[1] for v in p])
    exact=[round(sum(a[0][i]==b[0][i] for a,b in zip(g,p))/len(ids),4) for i in range(6)]
    return {**totals,"exact":dict(zip(DIMS,exact)),"macro_F1":macro,"micro_F1":micro,
            "feedback_word_overlap":round(sum(lexical(a[2],b[2]) for a,b in zip(g,p))/len(ids),5)}


def reward(task,batch,arm,x,y,selected):
    if task==0:
        gold=[y[k][0] for k in batch]
        pred=[x[k]["scores"][arm] for k in batch]
        result=grading([sum(a) for a in gold],[sum(a) for a in pred])
        exact=sum(u==v for a,b in zip(gold,pred) for u,v in zip(a,b))/(6*len(batch))
        return .7*((result["qwk"] or 0)+1)/2+.2*(1-result["mae"]/10)+.1*exact
    if task==1:
        macro,micro=f1([y[k][1] for k in batch],[x[k]["errors"][arm] for k in batch])
        return .85*macro+.15*micro
    total=0
    for k in batch:
        row=x[k]
        text=feedback(row,row["errors"][selected[1]],row["level"],arm)
        if safety(row["level"],text):
            total+=lexical(text,y[k][2])
    return total/len(batch)


def train(ids,x,y,seed,pooled=False):
    """A one-step contextual bandit. Update only the action actually tried on this batch."""
    policy={}
    stats={}
    for ctx in (["all"] if pooled else ["single","multi"]):
        pool=[k for k in ids if pooled or x[k]["context"]==ctx]
        require(len(pool)>0,"Empty training context")
        actions=[]
        logs=[]
        for task,size in enumerate(ARMS):
            rng=random.Random(seed+1000*task+int(ctx=="multi"))
            q=[0.]*size
            count=[0]*size
            for step in range(STEPS):
                if step<size:
                    action=step
                else:
                    action=max(range(size),key=lambda i:q[i]+.35*math.sqrt(2*math.log(step+1)/count[i]))
                batch=rng.choices(pool,k=len(pool))
                r=reward(task,batch,action,x,y,actions)
                count[action]+=1
                q[action]+=(r-q[action])/count[action]
            actions.append(max(range(size),key=q.__getitem__))
            logs.append({"visits":count,"mean_reward":[round(v,6) for v in q]})
        policy[ctx]=actions
        stats[ctx]=logs
    if pooled:
        policy={c:list(policy["all"]) for c in ("single","multi")}
    return policy,stats


def predict(x,ids,policy):
    pred={}
    for k in ids:
        row=x[k]
        grade,diag,style=policy[row["context"]]
        scores=row["scores"][grade]
        labels=row["errors"][diag]
        text=feedback(row,labels,row["level"],style)
        require(safety(row["level"],text),k+": feedback check")
        require(not row["blocked"] or sum(scores)<=1,k+": prerequisite")
        pred[k]=(scores,labels,text)
    return pred


def folds(x):
    rng=random.Random(SEED)
    result=[[] for _ in range(4)]
    for ctx in ["single","multi"]:
        groups=defaultdict(list)
        for k,v in x.items():
            if v["context"]==ctx:
                groups[v["group"]].append(k)
        ordered=list(groups.values())
        rng.shuffle(ordered)
        for n,group in enumerate(ordered):
            result[n%4].extend(group)
    return result


def evaluate_oof(x,y):
    oof={}
    pooled_oof={}
    splits=[]
    for idx,held in enumerate(folds(x)):
        train_ids=[k for k in x if k not in held]
        assert not ({x[k]["group"] for k in held}&{x[k]["group"] for k in train_ids})
        policy,_=train(train_ids,x,{k:y[k] for k in train_ids},SEED+idx)
        oof.update(predict(x,held,policy))
        shared,_=train(train_ids,x,{k:y[k] for k in train_ids},SEED+idx,pooled=True)
        pooled_oof.update(predict(x,held,shared))
        splits.append({"held_out":held,"policy":policy,"pooled":shared})
    assert oof.keys()==x.keys()
    base={k:(v["model"][:6],[v["model"][6]] if v["model"][6] else [],"") for k,v in x.items()}
    evidence=predict(x,x,{"multi":[0,0,0],"single":[0,0,0]})
    direct=metrics(x,y,base)
    direct.pop("feedback_word_overlap")
    candidates={"contextual":oof,"pooled":pooled_oof}
    for i in range(4):
        candidates[f"fixed_{i}"]=predict(x,x,{c:[i,i,1] for c in ("single","multi")})
    measured={name:metrics(x,y,p) for name,p in candidates.items()}
    grade=max(measured,key=lambda n:(measured[n]["qwk"],-measured[n]["mae"]))
    diag=max(measured,key=lambda n:(measured[n]["macro_F1"],measured[n]["micro_F1"]))
    # Keep free text paired with the diagnosis from the same policy.
    combined={k:(candidates[grade][k][0],*candidates[diag][k][1:]) for k in x}
    return {"llm_unconstrained":direct,"fixed_evidence":metrics(x,y,evidence),
            "compared":measured,"folds":splits,"selected":[grade,diag,diag],
            "selected_oof":metrics(x,y,combined)},combined


def export(root,pred,limits,labels):
    for task in (1,2,3):
        rows=[]
        for k,(scores,diagnosis,text) in pred.items():
            out={"rubric":dict(zip(DIMS,scores)),"total_score":sum(scores)} if task==1 else {
                "taxonomy_error":[labels[i-1] for i in sorted(set(diagnosis))]}
            if task==3:
                out["feedback"]=text
            rows.append({"sample_id":k,"output":out})
        validate(rows,set(pred),task,limits,labels)
        path=root/f"task{task}"/"predictions.json"
        path.parent.mkdir(exist_ok=True,parents=True)
        path.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
        validate(read(path),set(pred),task,limits,labels)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--dest",type=Path,default=WORK/"public")
    args=parser.parse_args()
    sample,st,_,names=prepare(SAMPLE)
    gold=truth(st,names)
    report,oof=evaluate_oof(sample,gold)
    contextual,stats=train(list(sample),sample,gold,SEED)
    pooled,shared_stats=train(list(sample),sample,gold,SEED,pooled=True)
    policies={"contextual":contextual,"pooled":pooled}
    for i in range(4):
        policies[f"fixed_{i}"]={c:[i,i,1] for c in ("single","multi")}
    policy={c:[policies[name][c][i] for i,name in enumerate(report["selected"])] for c in ("single","multi")}
    report.update(policy=policy,ucb=stats,pooled_ucb=shared_stats,seed=SEED,steps=STEPS,
                  contextual_policy=contextual,pooled_policy=pooled)
    print("Selected",report["selected"],report["selected_oof"])
    public,tables,limits,labels=prepare(PUBLIC)
    require(labels==names and not any('output' in row for t in tables for row in t.values()),"unexpected split")
    pred=predict(public,public,policy)
    report["public"]={"n":len(pred),"compiled":sum(x['compiled'] for x in public.values()),
        "blocked":sum(x['blocked'] for x in public.values()),"levels":dict(Counter(v["level"] for v in public.values())),
        "llm_digest":sorted({v['digest'] for v in public.values()}),
        "reviews":sum("review" in v for v in public.values()),
        "score_histogram":dict(sorted(Counter(sum(v[0]) for v in pred.values()).items())),
        "labels":dict(Counter(labels[i-1] for v in pred.values() for i in v[1])),
        "tests":sum(len(x['raw'].get("tests",[])) for x in public.values())}
    export(args.dest,pred,limits,labels)
    export(args.dest/"contextual_only",predict(public,public,contextual),limits,labels)
    export(args.dest/"oof_sample",oof,limits,labels)
    print(report["public"])
    (args.dest/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf8")


if __name__=="__main__":
    main()
