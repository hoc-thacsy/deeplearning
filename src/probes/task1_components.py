"""Isolate loss of input order, missing counts, and reliance on irrelevant suffixes."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from random import Random
import re
from tempfile import TemporaryDirectory

from src.experiments.task1_v6 import GCC11, STABLE
from src.grading.evidence import features
from src.grading.refined import write
from src.models.joint_llm import PRIVATE
from src.paths import RUNS, RELEASE, SAMPLE
from src.probes.probe_cpp import sandbox
from src.quickcheck import read, require

OUT = RUNS/"experiments/task1_v11"


def pairs(kind):
    rng = Random(1912)
    if kind == "uniq":
        for domain in (range(1,20), [0,-8,3,-2,1,6,-3,8], [-10**9,10**9,1,0,-50,76,44]):
            for n in (3,4,6,7):
                keys = rng.sample(domain,n)
                if keys == sorted(keys):
                    keys.reverse()
                # Add repetitions without changing the first occurrence of any key.
                for data in (keys,[x for k in keys for x in (k,k)]+keys[::-1]):
                    yield str(len(data))+"\n"+" ".join(map(str,data))+"\n", keys
    elif kind=="name":
        for i in range(12):
            # Only the first character of the second word can affect a shortest minimum.
            a = "g" + ("b","m","w")[i%3] + "".join(rng.choices("abcdeqrstuz",k=2+i//3))
            for b in ("m","m"+"".join(rng.choices("acinrzy",k=9))):
                expected = min(a[:j]+b[:k] for j in range(1,len(a)+1) for k in range(1,len(b)+1))
                yield a+" "+b+"\n",expected
    else:
        raise ValueError(kind)


def classify(kind, inp, target, output):
    tokens=output.split()
    if not tokens:
        return "empty"
    if kind=="name":
        a,b=inp.split()
        if tokens==[target]:
            return "ok"
        if len(tokens)==1 and any(tokens[0]==a[:i]+b[:j] for i in range(1,len(a)+1)
                                  for j in range(1,len(b)+1)):
            return "nonminimal"
        return "invalid"
    if any(not re.fullmatch(r"-?\d{1,12}",t) for t in tokens):
        return "format"
    values = list(map(int,tokens))
    if values==[len(target),*target]:
        return "ok"
    if values==target:
        return "missing_count"
    if values[1:]==target:
        return "wrong_count"
    if values==[len(target)]:
        return "only_count"
    if values[0]==len(target) and sorted(values[1:])==sorted(target):
        return "order"
    return "wrong"


def jobs(root):
    unstable={k for v in ("gcc11","gcc15")
              for k,flags in read(STABLE/(v+"_checks.json")).items() if not all(flags)}
    for r in read(root/"task1_grading.json")["samples"]:
        k, inp = r["sample_id"], r["input"]
        if k in unstable or inp["exam_type"]=="multi_problem":
            continue
        src=(root/inp["code_file"]).read_text(encoding="utf-8-sig")
        left,right=[features(src,read(base/"rl/tests"/(k+".json")),None) for base in (GCC11,RUNS)]
        kind=left["kind"]
        if kind in ("name","uniq") and all(x["compiled"] and not x["hard"] and x["f"]<1
                and not x["counts"]["time"] for x in (left,right)):
            yield k,kind,src,sha256(("components1"+kind+src).encode()).hexdigest()


def replication(kind):
    """Vary both the alphabet and the data size independently of the first panel."""
    rng = Random(526)
    for i in range(24):
        if kind=="name":
            a="".join(rng.choices("abcdefghijklmnopqrstuwxyz",k=rng.randint(2,10)))
            b="".join(rng.choices("abcdefghijklmnopqrstuvwxyz",k=rng.randint(1,10)))
            if i%4==0:
                b=a[1]+b[1:]
            yield a+" "+b+"\n", min(a[:j]+b[:l] for j in range(1,len(a)+1)
                                      for l in range(1,len(b)+1))
        else:
            keys=rng.sample(range(-100,101),rng.randint(4,18))
            data=keys+rng.choices(keys,k=i*3)
            rng.shuffle(data)
            yield str(len(data))+"\n"+" ".join(map(str,data))+"\n",list(dict.fromkeys(data))


def run(kind, src, mode, panel):
    with TemporaryDirectory(dir="/tmp") as tmp:
        folder=Path(tmp)
        (folder/"main.cpp").write_text(src,encoding="utf8")
        rc,_=sandbox(folder,["g++","-std=c++11",mode,"-w","-fmax-errors=2","main.cpp","-o","main"],compile=True)
        require(rc in (0,1),"Compiler failed")
        if rc:
            return []
        checks=[]
        for inp,answer in panel(kind):
            rc,out=sandbox(folder,["./main"],inp)
            checks.append("failed" if rc else classify(kind,inp,answer,out))
            if checks.count("failed")>=3:
                break
        return checks


def probe(job, second=False):
    _,kind,src,key=job
    path=OUT/("replication" if second else "probes")/(key+".json")
    if not path.exists():
        results=[run(kind,src,mode,replication if second else pairs) for mode in ("-O0","-O2")]
        write(path,dict(key=key,kind=kind,results=results))
    data=read(path)
    require(data["key"]==key and data["kind"]==kind, "Stale probe")
    a,b=data["results"]
    return a if a==b and len(a)==24 else []


if __name__=="__main__":
    require(not PRIVATE,"Public only")
    for root in (SAMPLE,RELEASE):
        unique={job[-1]:job for job in jobs(root)}
        with ThreadPoolExecutor(max_workers=5) as pool:
            runs=list(pool.map(probe,unique.values()))
        print(root.name, len(runs),sum(bool(r) for r in runs),Counter(x for r in runs for x in r))
        confirmations=[job for job,r in zip(unique.values(),runs) if r and set(r)<={"order","ok"}]
        with ThreadPoolExecutor(max_workers=4) as pool:
            checked=list(pool.map(lambda job:probe(job,True),confirmations))
        print("replication",len(checked),sum(bool(r) for r in checked))
