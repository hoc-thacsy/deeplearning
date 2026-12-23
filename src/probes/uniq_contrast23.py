"""Independent value and order test for candidate duplicate-removal diagnoses."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from hashlib import sha256

from src.probes.contrast23 import OUT, compile_mode, sandbox, encode, controls, grading_inputs, RELEASE, RUNS
from src.grading.refined import write
from src.models.joint_llm import PRIVATE
from src.quickcheck import require, read


def holdout():
    rng=Random(42)
    for n in (3,5,8,13,17,31,49,67):
        for _ in range(2):
            a,b,c=rng.sample(range(1,300),3)
            tail=rng.choices([a,b,c], k=n-3)
            for seq in ([a,b,a]+tail,[a,a,b]+tail,[c,b,a]+tail):
                yield seq
                yield [1-x for x in seq]


def expected(x):
    first=list(dict.fromkeys(x))
    return {"first":first, "adjacent":[a for i,a in enumerate(x) if i==0 or a!=x[i-1]],
            "sorted":sorted(first),"last":list(reversed(dict.fromkeys(reversed(x))))}


def verify(job):
    k,src=job
    results=[]
    with TemporaryDirectory(dir="/tmp") as tmp:
        folder=Path(tmp)
        (folder/"main.cpp").write_text(src,encoding="utf8")
        for mode in ("-O0","-O2"):
            compile_mode(folder,mode)
            hits=dict.fromkeys(expected([0]),0)
            complete=0
            for x in holdout():
                rc,out=sandbox(folder,["./main"],encode("uniq",x))
                if rc:
                    break
                complete+=1
                for label,ref in expected(x).items():
                    hits[label]+=int(out.split()==list(map(str,[len(ref),*ref])))
            results.append(dict(complete=complete,hits=hits))
    return k,dict(runs=results,source=sha256(src.encode()).hexdigest())


def jobs():
    for k,kind,src,_ in controls():
        if kind=="uniq":
            yield k,src
    data=read(OUT/"observations.json")
    for k,_,src in grading_inputs(RELEASE):
        if k in data and data[k]["kind"]=="uniq" and data[k]["runs"][0]==data[k]["runs"][1] and (
                set(data[k]["runs"][0]) & {"sorted","adjacent","last"}):
            yield k,src
    for r in read(RUNS/"experiments/hybrid23plus/gcc11.json"):
        if r["split"]=="synthetic" and r["kind"]=="uniq" and not r["f"]["compile_fail"] and not r["f"]["t_time"]:
            key=r["key"]
            yield key,(RUNS/"v5/synthetic/programs"/(key+".cpp")).read_text(encoding="utf8")


def run():
    require(not PRIVATE,"Development only")
    cases=list(jobs())
    with ThreadPoolExecutor(4) as pool:
        data=dict(pool.map(verify,cases))
    require(len(data)==len(cases),"Duplicate key")
    write(OUT/"holdout.json",data)
    print(len(data))


if __name__=="__main__":
    run()
