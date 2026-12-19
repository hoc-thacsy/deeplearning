"""Task 2 only. Reuse existing compiler/test and local LLM results. Never write to results/runs/rl."""
from collections import Counter
import json
import re

from src.grading.evidence import diagnosis, features
from src.models.joint_llm import SAMPLE, PUBLIC, WORK, clean
from src.quickcheck import read, validate, require
from src.models.run_bandit import f1
from src.probes.task2_warnings import ROOT, digest


def omit_main(code):
    """Do not attribute a literal passed by a test main() to the submitted CSV function."""
    m = re.search(r'\bmain\s*\([^)]*\)\s*\{', code)
    if not m:
        return code
    depth = 1
    for j in range(m.end(),len(code)):
        depth += int(code[j]=='{')-int(code[j]=='}')
        if not depth:
            return code[:m.start()]+' '+code[j+1:]
    return code[:m.start()]


def fixed_file(code):
    body = omit_main(code)
    return bool(re.search(
        r'(?:\b(?:i?fstream)\s+\w+|\.open)\s*\(\s*"[^"]+"'
        r'|#\s*include\s*"[^"]+\.csv"'
        r'|\bnew\s+(?:General|Battle)\s*\[\s*(?:20|21)\s*\]'
        r'|\b(?:i|n|j|k|count|size)\s*(?:=|<|<=)\s*20\b', body))


def classify(raw, row, warnings, use_gcc=True):
    """Independent evidence for each label. A warning by itself is not a ground-truth error."""
    code = clean(raw)
    tags = {item[0] for item in diagnosis(row)}
    counts = Counter(warnings if use_gcc else [])
    w = set(counts)
    tests = row["counts"]
    if row['commented'] and re.search(r'\bmain\s*\(',raw):
        tags.add(10)
    # Compilable code with clearly redundant or misleading statements.
    if row["compiled"] and (counts["unused-variable"]+counts["unused-but-set-variable"]>=3
                            or "misleading-indentation" in w or "duplicated-branches" in w):
        tags.add(10)
    if row["multi"]:
        hard = fixed_file(code)
        small = row["small"]
        if row["pass1"] and isinstance(small,list) and not small[0]:
            hard = True
        if hard:
            tags.add(9)
        else:
            tags.discard(9)
        if row["blocked"]:
            # Failure to parse CSV is not sufficient evidence of a stdout format error.
            tags.discard(2)
            if '1' in row["missing"] or len(row["missing"])>=3:
                tags.add(6)
            if row["data"] == "crash" and ("return-local-addr" in w or 'array-bounds' in w):
                tags.add(5)
            if "time" in row["parts"].values():
                tags.add(4)
            if hard and isinstance(row["data"],list) and row["data"][1]==0:
                tags.discard(3)
        if row["pass1"] and row["data"][2]<.95 and not row["parts"].get("limited"):
            tags.add(8)
    if not row["compiled"]:
        return tags
    if row['kind']=='arm' and re.search(r'<<\s*"\s+(?:True|False)',code):
        tags.add(2)
    if w & {"array-bounds","stringop-overflow","stringop-overread","array-bounds-pointer-arith"}:
        tags.add(5)
    if "address" in w and not row["good"]:
        tags.add(6)
    if tests["wrong"] or tests["time"]:
        # A model vote plus the mere presence of a loop cannot explain a failed
        # string test. Require a separate symptom before adding a loop label.
        if row["loop"] and row.get("review")==4 and (
                tests["time"] or w & {"aggressive-loop-optimizations","empty-body","logical-op"}):
            tags.add(4)
        if row["kind"]=="uniq" and row.get("review")==5 and "[" in code and tests["wrong"]:
            tags.add(5)
        if tests["time"]:
            tags.add(3)
        if "shadow" in w and re.search(r'\b(?:int|long|float|double)\s+(\w+)\s*=\s*\1\b',code):
            tags.add(8)
        # Watch for modification of the upper bound inside the loop.
        for upper,body in re.findall(r'\bfor\s*\([^;]*;[^;]*<\s*=?\s*(\w+)\s*;[^)]*\)\s*\{([^{}]*)\}', code):
            if re.search(r'\b'+re.escape(upper)+r'\s*[*+/%-]=',body):
                tags.add(4)
                if row.get("review")==6:
                    tags.add(6)
    return tags


def collect(root):
    names = read(root/"label_space.json")["taxonomy_error"]
    rows = read(root/"task2_error_taxonomy.json")["samples"]
    old = WORK/"public"
    if root==SAMPLE:
        old=old/"oof_sample"
    previous={r["sample_id"]:r["output"]["taxonomy_error"] for r in read(old/"task2"/"predictions.json")}
    result={}
    for r in rows:
        k=r["sample_id"]
        src=(root/r["input"]["code_file"]).read_text(encoding="utf-8-sig")
        diag=read(ROOT/"warnings"/(k+".json"))
        require(diag["key"]==digest(src), "Stale warnings "+k)
        row=features(src,read(WORK/"tests"/(k+".json")),read(WORK/"llm"/(k+".json"))["values"])
        review=WORK/"review"/(k+".json")
        if review.exists():
            row["review"]=read(review)["index"]
        result[k]={
            "old":{names.index(v)+1 for v in previous[k]},
            "uncapped":{item[0] for item in diagnosis(row)},
            "source":classify(src,row,[],False),
            "gcc":classify(src,row,diag["warnings"])
        }
        if root==SAMPLE:
            result[k]["gold"]={names.index(v)+1 for v in r["output"]["taxonomy_error"]}
    require(result.keys()==previous.keys(), "Task 2 IDs differ")
    return result,names


def compare(rows,names,variant):
    gold=[r["gold"] for r in rows.values()]
    pred=[r[variant] for r in rows.values()]
    macro,micro=f1(gold,pred)
    details={}
    for i,name in enumerate(names,1):
        tp=sum(i in a and i in b for a,b in zip(gold,pred))
        hits=sum(i in a for a in gold)
        guesses=sum(i in b for b in pred)
        details[name]={"tp":tp,"fp":guesses-tp,"fn":hits-tp,"support":hits,
                       "f1":round(2*tp/max(1,hits+guesses),4)}
    return {"macro":macro,"micro":micro,"per_label":details}


def main():
    sample,names=collect(SAMPLE)
    public,other=collect(PUBLIC)
    require(names==other,"Label definitions differ")
    report={v:compare(sample,names,v) for v in ("old","uncapped","source","gcc")}
    for v,m in report.items():
        print(v,m["macro"],m["micro"])
    selected="gcc"
    output=[]
    for k,r in public.items():
        labels=[names[i-1] for i in sorted(r[selected])]
        output.append({"sample_id":k,"output":{"taxonomy_error":labels}})
    validate(output,set(public),2,{},names)
    report["public"]={"changed":sum(r["old"]!=r[selected] for r in public.values()),
                      "counts":{name:{v:sum(i in r[v] for r in public.values()) for v in ("old",selected)}
                                for i,name in enumerate(names,1)}}
    print(report["public"])
    dest=ROOT/"task2"
    dest.mkdir(exist_ok=True,parents=True)
    path=dest/"predictions.json"
    path.write_text(json.dumps(output,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    validate(read(path),set(public),2,{},names)
    (ROOT/"metrics.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf8")


if __name__=="__main__":
    main()
