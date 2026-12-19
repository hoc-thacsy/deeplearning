"""Localize compiler failures, verify input handling with the original and permuted CSV."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import csv
from hashlib import sha256
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from src.grading.refined import write
from src.models.joint_llm import KINDS, PRIVATE, csv_for
from src.paths import RUNS, SAMPLE, RELEASE
from src.probes.probe_cpp import build, harness, sandbox
from src.probes.round13 import OUT
from src.quickcheck import read, require

MULTI = ("tree", "battle", "list")


def location(message, line):
    match = re.search(r"^main\.cpp:(\d+):(\d+): (?:fatal )?error: ", message, re.M)
    if not match or int(match[1]) != line:
        return {}
    head = message[:match.start()]
    current = re.findall(r"^main\.cpp: (?:In (?:member )?function|In constructor|At global scope).*",head,re.M)
    section = re.search(r"\bprob([1-4])\(", current[-1]) if current else None
    return dict(line=line, column=int(match[2]), part=int(section[1]) if section else None)


def classify_csv(rc, text, names):
    if rc:
        if rc in (124,-9,-24,137,152):
            return "time"
        conv = re.search(r"what\(\):\s*(stoi|stof|stod|stol)\b",text)
        return conv[1] if conv else "crash"
    counts = re.findall(r"^@N (-?\d+)$",text,re.M)
    found = re.findall(r"^@R (\d+)\|([^\r\n]*)",text,re.M)
    if len(counts) != 1:
        return "unmeasured"
    if int(counts[0]) != len(names):
        return "count"
    return "ok" if found == [(str(i), n) for i,n in enumerate(names)] else "names"


def check_names(folder, src, kind, path):
    body,_ = harness(kind,src,path.name,names_only=True)
    if not body or not build(folder,body)[0]:
        return {}
    raw=path.read_bytes()
    lines=raw.decode("utf-8-sig").splitlines()
    require(len(lines)==21,"Wrong CSV count")
    outcomes={}
    for version,data in (("source",raw),("reverse",("\r\n".join([lines[0],*lines[:0:-1]])+"\r\n").encode()),
                         ("short",("\r\n".join(lines[:6])+"\r\n").encode())):
        names=[r[0] for r in list(csv.reader(data.decode("utf-8-sig").splitlines()))[1:]]
        target = "small.csv" if version=="short" else path.name
        (folder/target).write_bytes(data)
        opts = ["5","7"] if version=="short" else ["1","6"]
        outcomes[version] = [classify_csv(*sandbox(folder,["./main",opt]),names)
                             for opt in (opts[:1] if kind=="tree" else opts)]
    return outcomes


def key(kind,src,path):
    return sha256(("v1"+kind+src).encode()+(path.read_bytes() if kind in MULTI else b"")).hexdigest()


def collect(job):
    src,kind,path,probe=job
    name=key(kind,src,path)
    dest=OUT/"diagnostics"/(name+".json")
    if dest.exists():
        data=read(dest)
        require(data["key"]==name, "Diagnostic key mismatch")
        return data
    result=dict(key=name,kind=kind)
    with TemporaryDirectory(dir="/tmp") as tmp:
        folder=Path(tmp)
        if not probe["compile"]:
            compiled,msg=build(folder,src,syntax=kind in MULTI)
            if not compiled:
                result["location"]=location(msg,probe.get("line"))
        elif kind in MULTI:
            result["csv"]=check_names(folder,src,kind,path)
    write(dest,result)
    return result


def jobs():
    unique={}
    for split in (SAMPLE,RELEASE):
        exams={r["exam_id"]:r for r in read(split/"exams.json")["exams"]}
        for r in read(split/"task1_grading.json")["samples"]:
            k,inp=r["sample_id"],r["input"]
            exam=exams[inp["exam_id"]]
            kind=KINDS[inp["exam_id"]]
            probe=read(RUNS/"rl/tests"/(k+".json"))
            if kind in MULTI or not probe["compile"]:
                src=(split/inp["code_file"]).read_text(encoding="utf-8-sig")
                path=csv_for(exam) if kind in MULTI else None
                unique[key(kind,src,path)]=(src,kind,path,probe)
    return list(unique.values())


if __name__=="__main__":
    require(not PRIVATE, "Public data only")
    with ThreadPoolExecutor(max_workers=5) as pool:
        data=list(pool.map(collect,jobs()))
    print(Counter("compile" if d.get("location") else "csv" if d.get("csv") else "unresolved" for d in data))
