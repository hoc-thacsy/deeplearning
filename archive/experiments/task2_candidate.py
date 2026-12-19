"""Independent diagnosis experiments. Never feed their labels to the neural comparison."""
from collections import Counter
from functools import lru_cache

from src.probes.detail_probes import extra_cases
from src.probes.probe_cpp import cases
from src.quickcheck import validate, read, require
from src.grading.refined import infer, write, WRONG, SAMPLE, PUBLIC
from src.experiments.task2_protocol import DEST, encode_labels, score


def boundary(kind,stdin):
    values=stdin.split()
    if kind=="arm":
        n=int(values[0])
        return n<=9 or n>=999999999
    if kind=="name":
        a,b=values
        return len(a) in (1,10) or len(b) in (1,10) or (len(a)>1 and a[1]==b[0])
    if kind=="uniq":
        arr=list(map(int,values[1:]))
        return len(arr) in (1,10000) or len(set(arr))==1 or max(map(abs,arr))==10**9
    raise ValueError("No stdin tests for this family")


@lru_cache(maxsize=None)
def masks(kind):
    return [boundary(kind,x) for x,_ in (*cases(kind),*extra_cases(kind))]


def evidence_changes(x,d):
    """A change must have an observable trigger, apart from the previous tag set."""
    if not x["compiled"]:
        return {}
    if x["multi"]:
        updates={}
        for i,(bug,line) in d.get("issues",{}).items():
            # Evaluate calls separately, never attribute a fault to source in the harness.
            if i not in ("1","6","2","3","4") or not line:
                continue
            if bug=="return":
                updates["missing_return"]=6
            elif bug=="bounds":
                updates["bounds"]=5
        return updates
    checks=d.get("checks",[])
    observed=[bug for bug,_ in checks]
    updates={}
    if any(bug=="bounds" and line for bug,line in checks):
        updates["bounds"]=5
    # An empty answer is allowed. Overflow is never an automatic taxonomy label.
    mask=masks(x["kind"])
    if len(mask)==len(observed) and any(bug in WRONG for bug in observed):
        ordinary=[bug for bug,edge in zip(observed,mask) if not edge]
        if len(ordinary)>=3 and all(v=="ok" for v in ordinary):
            updates["boundary_only"]=7
        elif any(v in WRONG for v in ordinary):
            updates["ordinary_failure"]=-7
    return updates


def apply_changes(original,changes):
    tags=set(original)
    for label in changes.values():
        if label>0:
            tags.add(label)
        else:
            tags.discard(-label)
    return tags


def main():
    summary={}
    for root,split in [(SAMPLE,"sample"),(PUBLIC,"public")]:
        base,names=infer(root)
        items=read(root/"task2_error_taxonomy.json")["samples"]
        ids=[row["sample_id"] for row in items]
        require(len(set(ids))==len(ids)==len(base) and set(ids)==base.keys(),"ID mismatch")
        changes={k:evidence_changes(r["x"],r["detail"]) for k,r in base.items()}
        results={}
        for action in ("v3","bounds","missing_return","edge","combined"):
            rows=[]
            delta=Counter()
            for k in ids:
                r=base[k]
                selected={key:v for key,v in changes[k].items()
                          if key==action or action=="combined" or (action=="edge" and abs(v)==7)}
                tags=apply_changes(r["v3"],selected)
                if tags!=r["v3"]:
                    delta[r["x"]["kind"]]+=1
                rows.append({"sample_id":k,"output":{"taxonomy_error":[names[i-1] for i in sorted(tags)]}})
            validate(rows,set(ids),2,{},names)
            result={"changed":sum(delta.values()),"by_family":dict(delta)}
            if root==SAMPLE:
                gold=[encode_labels(r["output"]["taxonomy_error"],names) for r in items]
                guess=[encode_labels(r["output"]["taxonomy_error"],names) for r in rows]
                result["scores"]=score(gold,guess)
            elif action=="combined":
                path=DEST/"experimental"/"rules"/"task2"/"predictions.json"
                write(path,rows)
                validate(read(path),set(ids),2,{},names)
            results[action]=result
            print(split,action,result["changed"],result.get("scores",{}).get("macro"),dict(delta))
        summary[split]=results
    write(DEST/"candidate.json",summary)


if __name__=="__main__":
    main()
