"""A second, disjoint panel for the tentative logic-credit and efficiency rules."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from tempfile import TemporaryDirectory
from random import Random
from collections import Counter

from src.experiments.task1_v6 import tests_for
from src.probes.probe_cpp import build, sandbox
from src.probes.probe_task1_v4 import fixture
from src.probes.round13 import panel, key, OUT, classify
from src.probes.round13_multi import MULTI, jobs
from src.grading.refined import write
from src.probes.probe_task13 import unwrap
from src.models.joint_llm import KINDS, clean, PRIVATE
from src.paths import RELEASE, SAMPLE
from src.quickcheck import read, require


def disjoint(kind):
    rng = Random(42)
    known = {raw for raw,_ in tests_for(kind)} | {raw for _,raw,_ in panel(kind)}
    if kind=="arm":
        # No new three-digit positives remain after the earlier tests.
        for n in (3,4,5,6,8,128,254,343,999,1001,3713,4096,6174,9476,90001,99999,123456,1111111,88888888,987654321):
            s=str(n)
            if s+"\n" not in known:
                yield s+"\n",str(n==sum(int(c)**len(s) for c in s))
        return
    for j in range(16):
        if kind=="name":
            a,b = ["".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(rng.randint(3,9))) for _ in range(2)]
            if j % 4 == 0:
                b=a[1]+b[1:]
            stdin=a+" "+b+"\n"
            target=min(a[:i]+b[:l] for i in range(1,len(a)+1) for l in range(1,len(b)+1))
        elif kind=="uniq":
            options=rng.sample(range(1,31),rng.randint(3,9))
            vals=options + [rng.choice(options) for _ in range(7)]
            rng.shuffle(vals)
            stdin=str(len(vals))+"\n"+" ".join(map(str,vals))+"\n"
            answer=list(dict.fromkeys(vals))
            target=" ".join(map(str,[len(answer),*answer]))
        else:
            raise ValueError(kind)
        require(stdin not in known,"Repeated input")
        known.add(stdin)
        yield stdin, target


def multi_driver(kind,src):
    code = "#define main student_main\n"+src+"\n#undef main\n#include <functional>\n#include <iostream>\n#include <vector>\n#include <string>\nusing namespace std;\nint main(int argc,char** argv){"
    targets=[]
    for j,order in enumerate((list(range(20)),list(range(19,-1,-1)),Random(42).sample(range(20),20))):
        statement,expected=fixture(kind,"2",order,None)
        code+="if(argv[1][0]=='"+str(j)+"'){"+statement+"return 0;}"
        targets.append(expected)
    return code+"return 1;}",targets


def check(pair):
    kind,src=pair
    id_=key(kind,src)
    path=OUT/"validation"/(id_+".json")
    if path.exists():
        require(read(path)["key"]==id_,"Mismatched evidence")
        return read(path)
    results=[]
    with TemporaryDirectory(dir="/tmp") as tmp:
        folder=Path(tmp)
        if kind in MULTI:
            code,answers=multi_driver(kind,src)
            if build(folder,code)[0]:
                for i,answer in enumerate(answers):
                    rc,out=sandbox(folder,["./main",str(i)])
                    results.append("ok" if not rc and out.splitlines()[-1:]==[answer] else "wrong")
        else:
            code=unwrap(src) if not clean(src) else src
            if build(folder,code)[0]:
                for stdin,target in disjoint(kind):
                    rc,out=sandbox(folder,["./main"],stdin)
                    results.append(classify(kind,stdin,target,rc,out))
                    if results.count("time")>=2:
                        break
    report=dict(key=id_,kind=kind,results=results)
    write(path,report)
    return report


def todo():
    all_jobs={}
    for src,kind,_,probe in jobs():
        if kind in MULTI and probe["compile"] and probe["parts"].get("2")=="ok" and any(
                isinstance(test,list) and test == [1,1,1] for test in [probe["parts"].get(i) for i in ("1","6")]):
            all_jobs[key(kind,src)]=(kind,src)
    for root in SAMPLE,RELEASE:
        for r in read(root/"task1_grading.json")["samples"]:
            kind=KINDS[r["input"]["exam_id"]]
            if kind in MULTI:
                continue
            src=(root/r["input"]["code_file"]).read_text(encoding="utf-8-sig")
            marker=key(kind,src)
            path=OUT/"probes"/(marker+".json")
            if not path.exists():
                continue
            plain,other=read(path)["runs"].values()
            if plain and plain==other and (plain[:12].count("ok")==12 or not clean(src)):
                all_jobs[marker]=(kind,src)
    return list(all_jobs.values())


if __name__=="__main__":
    require(not PRIVATE,"Public trials only")
    with ThreadPoolExecutor(max_workers=5) as pool:
        values=list(pool.map(check,todo()))
    print(len(values),Counter(v["kind"] for v in values),sum(len(v["results"]) for v in values))
