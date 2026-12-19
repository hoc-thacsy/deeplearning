"""Independent C++11 probes for the two new releases. Cache categories, never raw output."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import re

from src.grading.refined import write
from src.models.joint_llm import KINDS, PRIVATE, clean
from src.paths import RUNS, SAMPLE, RELEASE
from src.probes.probe_cpp import build, sandbox
from src.probes.probe_task13 import unwrap
from src.quickcheck import read, require

OUT = RUNS / "experiments/round13"
VERSION = "v1"


def panel(kind):
    if kind == "arm":
        # Include both true and false values of the same number of digits.
        for i, n in enumerate([370, 372, 407, 406, 9474, 9464, 8208, 8209, 92727, 92726,
                               93084, 93085, 6, 8, 1000, 10000, 1741725, 24678050,
                               146511208, 912985153, 999999999, 1000000000]):
            digits = str(n)
            answer = n == sum(int(c)**len(digits) for c in digits)
            yield ("standard" if i < 12 else "boundary"), digits+"\n", str(answer)
    elif kind == "name":
        ordinary = [("maria","brown"),("lisa","king"),("zoe","yang"),("bob","cho"),
                    ("lena","elliot"),("hang","luu"),("alex","more"),("nga","le"),
                    ("tan","pham"),("max","xu"),("nikita","lam"),("carry","sie")]
        edge = [("a","b"),("z","z"),("ab","bc"),("ba","a"),("bbbb","bb"),
                ("xyzzzzzzzz","zzzzzzzzzz"),("yxwvutsrqp","z"),("aaaaaaaaaa","a"),
                ("baaaaaaaab","bba"),("baaaaabaaz","baa"),("abcb","c"),("zzzzzzzzzz","a")]
        for i,(a,b) in enumerate(ordinary+edge):
            expected = min(a[:j]+b[:k] for j in range(1,len(a)+1) for k in range(1,len(b)+1))
            yield ("standard" if i < len(ordinary) else "boundary"), a+" "+b+"\n", expected
    elif kind == "uniq":
        ordinary = [[2,4,1,4,5,6,5], [1,2,3,2,3,4,2,4], [2,2,1,3,5,8,1,8], [6,3,6,4,3],
                    [2,7,2,7,9,8,4,8,9], [7,3,4,5,3,4,7,2], [4,1,5,4,3,1,8,2,1],
                    [2,3,7,8,2,3,1], [3,2,2,1,1,3,8], [5,5,4,5,3,3,1], [9,7,9,3,1,9,5],
                    [3,1,3,5,1,4,1,1,2]]
        edge = [[1], [0], [5]*6, [-2,-1,1,-2,2], [2,0,4,0,1,4], [5,4,3,2,1],
                [1,2,3,4,5], [10**9,-10**9,0,10**9], [33]*10000,
                list(range(10000,0,-1)), [i%41+1 for i in range(10000)], [i%101-50 for i in range(10000)]]
        for i,a in enumerate(ordinary+edge):
            distinct = list(dict.fromkeys(a))
            yield ("standard" if i < len(ordinary) else "boundary"), (
                str(len(a))+"\n"+" ".join(map(str,a))+"\n"), " ".join(map(str,[len(distinct),*distinct]))
    else:
        raise ValueError(kind)


def classify(kind, stdin, expected, rc, raw):
    if rc:
        return "time" if rc in (124,-9,-24,137,152) else "crash"
    value = " ".join(raw.split())
    if not value:
        return "silent"
    if value == expected:
        return "ok"
    if kind == "arm":
        if value.lower() == expected.lower() or value == str(int(expected=="True")):
            return "case"
        if re.fullmatch(r"(?:Input|Nhap|Enter)[^:]*:\s*"+expected, value, re.I):
            return "prompt"
        return "wrong"
    if kind == "name":
        a,b = stdin.split()
        if value.endswith(" "+expected) and len(value.split()) == 2 and value.split()[0].endswith(":"):
            return "prompt"
        if any(value == a[:i]+b[:j] for i in range(1,len(a)+1) for j in range(1,len(b)+1)):
            return "nonminimal"
        return "invalid"
    ref, tokens = expected.split(), value.split()
    if not all(re.fullmatch(r"-?\d+", t) for t in tokens):
        return "extra"
    if tokens == ref[1:] and tokens != ref[:1]:
        return "no_count"
    if tokens[1:] == ref[1:]:
        return "wrong_count"
    if tokens == ref[:1]:
        return "count_only"
    if tokens[0] == ref[0] and sorted(tokens[1:]) == sorted(ref[1:]):
        return "order"
    return "wrong"


def key(kind, source):
    return sha256((VERSION+kind+source).encode()).hexdigest()


def collect(job):
    kind, source = job
    code = unwrap(source) if not clean(source) else source
    path = OUT/"probes"/(key(kind, source)+".json")
    if path.exists():
        require(read(path)["key"] == path.stem, "Wrong cached probes")
        return read(path)
    info = dict(key=path.stem, kind=kind, unwrapped=code!=source, runs={})
    for mode in ("plain","optimized"):
        with TemporaryDirectory(dir="/tmp") as temp:
            folder=Path(temp)
            if mode=="plain":
                compiled=build(folder,code)[0]
            else:
                (folder/"main.cpp").write_text(code,encoding="utf8")
                rc,_=sandbox(folder,["g++","-std=c++11","-O2","-w","-fmax-errors=2","main.cpp","-o","main"],compile=True)
                require(rc in (0,1), "Failed to run compiler")
                compiled=rc==0
            values=[]
            if compiled:
                for section,stdin,target in panel(kind):
                    rc, answer = sandbox(folder, ["./main"], stdin)
                    values.append(classify(kind, stdin, target, rc, answer))
                    if values.count("time") >= 2:
                        break
            info["runs"][mode] = values
    write(path,info)
    return info


def jobs():
    inputs={}
    for root in (SAMPLE,RELEASE):
        for item in read(root/"task1_grading.json")["samples"]:
            inp = item["input"]
            kind=KINDS[inp["exam_id"]]
            if kind not in ("arm","name","uniq"):
                continue
            src=(root/inp["code_file"]).read_text(encoding="utf-8-sig")
            if not clean(src) and not unwrap(src):
                continue
            inputs[key(kind,src)] = (kind,src)
    return list(inputs.values())


if __name__=="__main__":
    require(not PRIVATE, "Public evidence only")
    tasks=jobs()
    print("Sources",len(tasks),flush=True)
    with ThreadPoolExecutor(max_workers=5) as pool:
        observations=[]
        for i,obs in enumerate(pool.map(collect,tasks),1):
            observations.append(obs)
            if i%40==0: print(i,flush=True)
    print(Counter((r["kind"],bool(r["runs"]["plain"])) for r in observations))
