"""Data checks and evaluation independent of the training framework."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import json
import random
import re
import unicodedata

from src.paths import RUNS
from src.models.joint_llm import KINDS, PUBLIC, SAMPLE, WORK, clean
from src.quickcheck import read, require
from src.probes.task2_warnings import ROOT, digest
from src.probes.detail_probes import OUT, signature
from src.grading.evidence import features
from src.grading.task2_v2 import fixed_file
from src.models.run_bandit import f1

DEST = RUNS / "task2_joint"
NEAR = .85


def normal(label):
    return unicodedata.normalize("NFC", label.strip())


def encode_labels(raw, names):
    require(isinstance(raw,list) and all(isinstance(x,str) for x in raw),"Invalid label list")
    values=list(map(normal,raw))
    require(len(set(values))==len(values) and set(values)<=set(names),"Duplicate or unknown label")
    return [int(n in values) for n in names]


def grams(source):
    # A similarity screen only. Never rewrite the C++ actually compiled.
    tokens=re.findall(r"\w+|[^\s\w]",clean(source))
    return set(zip(*(tokens[i:] for i in range(5))))


def similarity(a,b):
    if not a or not b:
        return 0.
    common=len(a & b)
    return common/(len(a)+len(b)-common)


def records(root,labeled):
    names=list(map(normal,read(root/"label_space.json")["taxonomy_error"]))
    require(len(set(names))==len(names)==10,"Expected ten unique labels")
    rows=read(root/"task2_error_taxonomy.json")
    data={}
    for row in rows["samples"]:
        k=row["sample_id"]
        require(isinstance(k,str) and re.fullmatch(r"[\w-]+",k) and k not in data,"Invalid ID")
        require(("output" in row)==labeled,"Unexpected split")
        inp=row["input"]
        path=(root/inp["code_file"]).resolve()
        require(path.is_relative_to((root/"submissions").resolve()) and path.suffix==".cpp","Bad code path")
        source=path.read_text(encoding="utf-8-sig")
        code=clean(source)
        kind=KINDS[inp["exam_id"]]
        probe=read(WORK/"tests"/(k+".json"))
        warnings=read(ROOT/"warnings"/(k+".json"))
        detail=read(OUT/"probes"/(k+".json"))
        require(probe["kind"]==kind and warnings["key"]==digest(source)
                and detail["key"]==signature(source,kind),"Stale diagnostic cache")
        data[k]=dict(exam=kind,group=sha256(code.encode()).hexdigest(),grams=grams(source),
                     raw_hash=sha256(source.encode()).hexdigest(),blank=not source.strip(),
                     commented=not code and bool(source.strip()),log=bool(inp.get("compile_log")),
                     report=bool(inp.get("test_report")),source=source,probe=probe,
                     warnings=warnings["warnings"],detail=detail)
        if labeled:
            data[k]["y"]=encode_labels(row["output"]["taxonomy_error"],names)
    require(len(data)==rows["n_samples"],"Unexpected number of IDs")
    return data,names


def merge_near(rows):
    for a,b in combinations(rows.values(),2):
        if a["group"]==b["group"] or similarity(a["grams"],b["grams"])<NEAR:
            continue
        old,new=b["group"],a["group"]
        for item in rows.values():
            if item["group"]==old:
                item["group"]=new


def normalize():
    train,names=records(SAMPLE,True)
    public,other=records(PUBLIC,False)
    require(names==other and train.keys().isdisjoint(public),"Split or label mismatch")
    stats={}
    for split,rows in [("sample",train),("public",public)]:
        stats[split]={key:sum(r[key] for r in rows.values()) for key in ("blank","commented","log","report")}
        stats[split].update(count=len(rows),distinct_clean=len({r["group"] for r in rows.values()}),
                            kinds=dict(Counter(r["exam"] for r in rows.values())))
    similarities=[max((similarity(a["grams"],b["grams"]) for b in public.values()),default=0)
                  for a in train.values()]
    public_groups={b["group"] for b in public.values() if clean(b["source"])}
    exact=[i for i,r in enumerate(train.values()) if r["group"] in public_groups]
    stats.update(exact_nonempty=len(exact),near_cutoff=NEAR,max_similarity=max(similarities),
                 sample_max_similarity=max(similarity(a["grams"],b["grams"]) for a,b in combinations(train.values(),2)))
    merge_near(train)
    excluded={r["group"] for i,r in enumerate(train.values()) if similarities[i]>=NEAR or i in exact}
    eligible=[i for i,r in enumerate(train.values()) if r["group"] not in excluded]
    stats["excluded_from_export"]=len(train)-len(eligible)
    stats["sample_support"]=[sum(a["y"][i] for a in train.values()) for i in range(10)]
    stats["labels"]=names
    # Local only. Hashes are useful to disambiguate identical runs without copying code.
    manifest=[{**{key:r[key] for key in ("exam","group","raw_hash","y")},
               "id":k,"eligible":i in eligible} for i,(k,r) in enumerate(train.items())]
    stats["sample_sha256"]=sha256(json.dumps(manifest,sort_keys=True).encode()).hexdigest()
    return train,public,stats,manifest,eligible


def partition(rows,indices,n=4):
    """Seed 42 fixes folds across all optimizer seeds. Group before shuffling."""
    bins=[[] for _ in range(n)]
    groups=defaultdict(list)
    for i in indices:
        groups[rows[i]["group"]].append(i)
    categories=defaultdict(list)
    for members in groups.values():
        categories[rows[members[0]]["exam"]].append(members)
    rng=random.Random(42)
    for cat in sorted(categories):
        order=categories[cat]
        rng.shuffle(order)
        for j,members in enumerate(order):
            bins[j%n].extend(members)
    check_folds(rows,indices,bins)
    return bins


def check_folds(rows,indices,bins):
    require(all(bins) and sorted(i for b in bins for i in b)==sorted(indices),"Invalid fold coverage")
    for b in bins:
        seen={rows[i]["group"] for i in b}
        require(all(rows[i]["group"] not in seen for i in indices if i not in b),"Code group leaked")


def score(y,p):
    require(len(y)==len(p)>0 and all(len(v)==10 and set(v)<={0,1} for v in list(y)+list(p)),
            "Expected matching binary label matrices")
    gold=[{i+1 for i,x in enumerate(row) if x} for row in y]
    pred=[{i+1 for i,x in enumerate(row) if x} for row in p]
    macro,micro=f1(gold,pred)
    details=[]
    for a,b in zip(zip(*y),zip(*p)):
        tp=sum(v*w for v,w in zip(a,b))
        details.append(dict(support=sum(a),pred=sum(b),tp=tp,fp=sum(b)-tp,fn=sum(a)-tp,
                            precision=tp/max(1,sum(b)),recall=tp/max(1,sum(a)),
                            f1=2*tp/max(1,sum(a)+sum(b))))
    valid=[r["f1"] for r in details if r["support"]]
    return dict(macro=macro,micro=micro,macro_supported=sum(valid)/max(1,len(valid)),
                exact=sum(a==b for a,b in zip(gold,pred)),empty=pred.count(set()),labels=details)


def signals(record):
    """Fixed, label-free input schema. A blocked P1 never discards P2-P4 observations."""
    code=record["source"]
    x=features(code,record["probe"],[0]*7)
    w=Counter(record["warnings"])
    d=record["detail"]
    bugs={b for b,_ in d.get("checks",[])}
    p1={b for i,(b,_) in d.get("issues",{}).items() if i in ("1","6")}
    signals={k:int(x[k]) for k in ("multi","compiled","blank","commented","loop","func","pow","good","blocked","pass1")}
    signals.update(fixed=int(fixed_file(clean(code)) if x["multi"] else x["hard"]),
                   unused=min(3,w["unused-variable"]+w["unused-but-set-variable"])/3,
                   p1_conversion=int("conversion" in p1),p1_bounds=int("bounds" in p1),
                   p1_crash=int(x["data"]=="crash"),pass_rate=x["f"])
    for label in ("return-type","address","array-bounds","shadow","uninitialized","duplicated-branches",
                  "misleading-indentation","return-local-addr"):
        signals[label]=int(w[label]>0)
    for issue in ("ok","time","case","format","crash","wrong","silent"):
        signals["test_"+issue]=int(x["counts"][issue]>0)
    for issue in ("missing_count","wrong_count","order","duplicate","nonminimal","return","overflow",
                  "bounds","zero","invalid_prefix","timeout","false_positive","false_negative"):
        signals["extra_"+issue]=int(issue in bugs)
    for i in "1234":
        signals["missing_"+i]=int(x["multi"] and i in x["missing"])
        for status in ("time","crash","wrong","ok"):
            signals[i+status]=int(x["parts"].get(i)==status)
    return signals
