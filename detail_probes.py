"""Extra diagnostics in the same isolated Linux sandbox as the original probes."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from collections import Counter
import csv
import hashlib
import json
import re
import tempfile

from joint_llm import WORK, PUBLIC, SAMPLE, KINDS
from probe_cpp import BWRAP, sandbox, cases, harness
from quickcheck import read, require

OUT = Path("runs/refined")
REVISION = 2


def signature(code, kind):
    return hashlib.sha256((str(REVISION)+kind+code).encode()).hexdigest()


def build_checked(folder, source):
    (folder/"main.cpp").write_text(source, encoding="utf8")
    rc, msg = sandbox(folder, ["g++", "-std=c++11", "-O0", "-w", "-fmax-errors=3",
        "-D_GLIBCXX_ASSERTIONS", "-fsanitize=undefined", "-fno-sanitize-recover=undefined",
        "main.cpp", "-o", "main"], compile=True)
    require(rc in (0,1) and "Killed signal" not in msg, "compiler resource limit")
    return rc==0


def symptom(rc, out, lines):
    """Retain a category and source location, never raw output or patched code."""
    if rc in (124, -9,-24,137,152):
        return "timeout",None
    if rc==0:
        return "",None
    match=re.search(r'main\.cpp:(\d+):\d+: runtime error: ([^\n]+)',out)
    if match and int(match[1])<=lines:
        line=int(match[1])
        reason=match[2]
        for term,kind in [("out of bounds","bounds"),("overflow","overflow"),
                          ("division by zero","zero"),("null pointer","null"),
                          ("misaligned address","pointer"),("insufficient space","pointer"),
                          ("non-void","return"),("value-returning","return"),("unreachable","return")]:
            if term in reason:
                return kind,line
        return "runtime",line
    if "Assertion" in out and ("size()" in out or "__n" in out):
        return "bounds",None
    if re.search(r'what\(\):\s*(?:stoi|stol|stod|stof)',out):
        return "conversion",None
    if "out_of_range" in out:
        return "bounds",None
    return "crash",None


def extra_cases(kind):
    if kind=="name":
        for a,b in [("kb","b"),("bbb","b"),("kaba","b"),("bxy","x"),
                    ("aaaab","bba"),("za","zz"),("z","z"),("dabc","b")]:
            yield a+" "+b+"\n", min(a[:i]+b[:j] for i in range(1,len(a)+1) for j in range(1,len(b)+1))
    elif kind=="uniq":
        for values in [[2,3,1],[3,3,1,2,3],[2,1,2,3,1,1,2],[-1,-1,0,0],[-2,0,-2,2,2,-2]]:
            ref=list(dict.fromkeys(values))
            yield str(len(values))+"\n"+" ".join(map(str,values))+"\n"," ".join(map(str,[len(ref)]+ref))
    elif kind=="arm":
        for n in [2, 20, 101, 151, 372, 4150, 92728, 54749, 9926315, 146511208, 912985152, 999999998]:
            digits=str(n)
            yield digits+"\n",str(n==sum(int(c)**len(digits) for c in digits))


def explain(kind, stdin, expected, actual):
    actual=" ".join(actual.split())
    if actual==expected:
        return "ok"
    if not actual:
        return "silent"
    if actual.lower()==expected.lower() or (actual.endswith(" "+expected)
            and (kind!="uniq" or re.search(r"[a-zA-Z:=]",actual[:-len(expected)]))):
        return "format"
    if kind=="name":
        a,b=stdin.split()
        if any(actual==a[:i]+b[:j] for i in range(1,len(a)+1) for j in range(1,len(b)+1)):
            if actual.startswith(expected):
                return "excess_prefix"
            return "nonminimal"
        return "invalid_prefix"
    if kind=="uniq":
        ref=expected.split()
        tokens=actual.split()
        if not all(re.fullmatch(r"-?\d+",v) for v in tokens):
            return "other_output"
        if tokens==ref[1:] and tokens!=ref[:1]:
            return "missing_count"
        if tokens==ref[:1]:
            return "count_only"
        if tokens[0]!=ref[0]:
            return "wrong_count"
        if len(set(tokens[1:]))<len(tokens)-1:
            return "duplicate"
        return "order" if set(tokens[1:])==set(ref[1:]) else "different_values"
    if actual in ("1","0"):
        return "format" if (actual=="1")==(expected=="True") else "wrong"
    return "false_negative" if actual=="False" and expected=="True" else (
        "false_positive" if actual=="True" else "wrong")


def single(folder, code, kind):
    if not build_checked(folder,code):
        return {"probe_error":True}
    tests=[]
    for idx,(stdin,ref) in enumerate([*cases(kind),*extra_cases(kind)]):
        rc,out=sandbox(folder,["./main"],stdin)
        issue,line=symptom(rc,out,len(code.splitlines()))
        tests.append([issue or explain(kind,stdin,ref,out), line])
        if sum(t[0]=="timeout" for t in tests)>=2:
            break
    return {"checks":tests}


def mismatch_fields(kind, out, rows):
    """Compare only matching names to avoid blaming columns for shifted records."""
    different=set()
    first=dict(re.findall(r"@F (\d+)\|([^\n]*)",out))
    for idx, record in re.findall(r"@R (\d+)\|([^\n]*)",out):
        i=int(idx)
        values=record.split("|")
        if i>=len(rows) or len(values)!=5 or values[0]!=rows[i][0]:
            continue
        row=rows[i]
        if kind=="battle":
            items=row[6].split(";")
            names=["location","start","end","generals"]
            expected=row[1:4]
        else:
            items=row[4].split("|")
            names=["nationality","birth","death","battles"]
            expected=[row[1]]+[str(int(x.split("-")[2].split()[0])) for x in row[2:4]]
        for key,found,ref in zip(names,values[1:],expected+[str(len(items))]):
            if found!=ref:
                different.add(key)
        if first.get(idx)!=items[0]:
            different.add(names[-1])
    return sorted(different)


def multiple(folder, code, kind, csvpath):
    source,ids=harness(kind,code,csvpath.name)
    if not source:
        return {"missing_p1":True}
    if not build_checked(folder,source):
        source,ids=harness(kind,code,csvpath.name,names_only=True)
        if not build_checked(folder,source):
            return {"probe_error":True}
    rows=list(csv.reader(csvpath.read_text(encoding="utf-8-sig").splitlines()))
    for file,n in [(csvpath.name,20),("small.csv",5)]:
        with (folder/file).open("w",newline="") as stream:
            csv.writer(stream,lineterminator="\n").writerows(rows[:n+1])
    issues={}
    fields={}
    for opt in ids:
        rc,out=sandbox(folder,["./main",opt])
        if rc:
            bug,line=symptom(rc,out,len(code.splitlines())+1)
            issues[opt]=[bug,line-1 if line and line>1 else None]
        elif opt in ("1","6"):
            fields[opt]=mismatch_fields(kind,out,rows[1:21])
    return {"issues":issues,"fields":fields}


def collect(item):
    k,code,exam=item
    kind=KINDS[exam["exam_id"]]
    dest=OUT/"probes"/(k+".json")
    key=signature(code,kind)
    if dest.exists() and read(dest)["key"]==key:
        return
    with tempfile.TemporaryDirectory(dir="/tmp") as td:
        path=Path(td)
        if not read(WORK/"tests"/(k+".json"))["compile"]:
            result={"not_compiled":True}
        elif exam["exam_type"]=="multi_problem":
            data=PUBLIC/"data_files"/(exam.get("data_file") or "50-best-european-generals-cleaned-first-20.csv")
            result=multiple(path,code,kind,data)
        else:
            result=single(path,code,kind)
    tmp=dest.with_suffix(".tmp")
    tmp.write_text(json.dumps({"key":key,**result}))
    tmp.replace(dest)


if __name__=="__main__":
    require(Path(BWRAP).exists(),"Linux with Bubblewrap required")
    with tempfile.TemporaryDirectory(dir="/tmp") as td:
        path=Path(td)
        require(build_checked(path,"int main(){int a[2]={}; volatile int i=3; return a[i];}"),"UBSan build failed")
        require(symptom(*sandbox(path,["./main"]),1)[0]=="bounds","UBSan self test failed")
    (OUT/"probes").mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(max_workers=7) as pool:
        for root in [SAMPLE,PUBLIC]:
            exams={e["exam_id"]:e for e in read(root/"exams.json")["exams"]}
            rows=read(root/"task2_error_taxonomy.json")["samples"]
            items=[(r["sample_id"],(root/r["input"]["code_file"]).read_text(encoding="utf-8-sig"),
                    exams[r["input"]["exam_id"]]) for r in rows]
            for i,_ in enumerate(pool.map(collect,items),1):
                if i%40==0 or i==len(rows):
                    print(root.name,i,flush=True)
