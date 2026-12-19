"""Task 2 v3 and Task 3 v2. All new outputs are written under results/runs/refined."""
from collections import Counter
import json
import re

from src.paths import LEVELS_FILE
from src.probes.detail_probes import OUT, signature
from src.grading.evidence import features
from src.models.joint_llm import PUBLIC, SAMPLE, WORK, KINDS, clean
from src.quickcheck import read, require, validate, audit_levels
from src.grading.task2_v2 import classify, compare
from src.probes.task2_warnings import ROOT, digest

WRONG = {"false_positive","false_negative","wrong","wrong_count","different_values","duplicate",
         "order","nonminimal","invalid_prefix","excess_prefix"}
IO = {"missing_count","count_only","other_output","format","silent"}


def passed(value):
    return isinstance(value,list) and value[0]==1 and value[1]==1


def refine(src, x, warnings, detail, previous):
    """No grade, target level, reference label or feedback enters this function."""
    tags=set(previous)
    if not x["compiled"]:
        if x["commented"] and 10 in tags:
            tags.discard(1)
        return tags
    w=set(warnings)
    if x["multi"]:
        issues=detail.get("issues",{})
        # A different initial value of the output parameter should not be required.
        if x["pass1"] and not passed(x["parts"].get("1")) and passed(x["parts"].get("6")):
            tags.add(3)
        opts=["1"] if x["kind"]=="tree" else ["1","6"]
        p1={issues[i][0] for i in opts if i in issues}
        if "bounds" in p1:
            tags.add(5)
        if "timeout" in p1:
            tags.add(4)
        # Failure in a secondary synthetic call need not be a second P1 fault.
        if x["blocked"] and 9 in tags and not ("timeout" in p1 or x["data"]=="time"):
            tags.discard(4)
        if x["blocked"] and len(x["missing"])>=3 and p1=={"conversion"}:
            tags.discard(3)
        if x["pass1"] and x["data"][2]<.95 and not x["parts"].get("limited"):
            # Avoid counting a column mismatch twice as an algorithm and a logic error.
            fields=detail.get("fields",{}).get("1",[])
            if (set(fields) & {"battles","generals"} and x["data"][2]==0
                    and passed(x["parts"].get("1")) and not issues):
                # Consistent failure splitting the nested list across the file.
                tags.discard(3)
            elif not any(x["parts"].get(i)=="wrong" for i in "234"):
                tags.discard(8)
        return tags

    checks=Counter(v for v,_ in detail.get("checks",[]))
    kinds=set(checks)
    if not checks:
        return tags
    if "bounds" in checks and x["kind"] in {"name","uniq"}:
        tags.add(5)
    if "timeout" in checks and x["loop"]:
        tags.add(4)
    if x["kind"]=="uniq" and kinds & IO:
        if not (kinds & WRONG) or checks["missing_count"]>=2 or checks["count_only"]>=2:
            tags.add(2)
        if kinds<=IO|{"ok"}:
            tags.discard(3)
            tags.discard(7)
    if kinds & WRONG:
        tags.add(3)
        if checks["ok"]/sum(checks.values())>=.8:
            tags.add(7)
    if x["kind"]=="name" and (checks["nonminimal"]+checks["excess_prefix"]>=3):
        tags.add(8)
    if x["kind"]=="arm":
        # The local model often confuses arithmetic errors with loop errors.
        if (not x["counts"]["time"] and not kinds & {"timeout","bounds"}
                and not w & {"empty-body","aggressive-loop-optimizations","logical-op"}
                and not re.search(r'\bfor\s*\([^;]*;[^;]*<\s*=?\s*(\w+)\s*;[^)]*\)\s*\{[^{}]*\b\1\s*[*+/%-]=',clean(src))):
            tags.discard(4)
        if "address" in w and 6 in tags and kinds<= {"ok","false_positive","false_negative"}:
            tags.discard(3)
        if "return" in checks:
            tags.add(6)
            if checks["return"]==sum(checks.values()) and not x["counts"]["wrong"]:
                tags.discard(4)
        if "zero" in checks:
            tags.add(3)
    return tags


def infer(root):
    rows=read(root/"task2_error_taxonomy.json")["samples"]
    names=read(root/"label_space.json")["taxonomy_error"]
    result={}
    for r in rows:
        k=r["sample_id"]
        src=(root/r["input"]["code_file"]).read_text(encoding="utf-8-sig")
        filename=k+".json"
        info=read(ROOT/"warnings"/filename)
        probe=read(WORK/"tests"/filename)
        detail=read(OUT/"probes"/filename)
        require(probe["kind"]==KINDS[r["input"]["exam_id"]] and info["key"]==digest(src)
                and detail["key"]==signature(src,probe["kind"]), "Stale diagnostics for "+k)
        x=features(src,probe,read(WORK/"llm"/filename)["values"])
        review=WORK/"review"/filename
        if review.exists():
            x["review"]=read(review)["index"]
        w=info["warnings"]
        v2=classify(src,x,w)
        labels=refine(src,x,w,detail,v2)
        result[k]=dict(v2=v2,v3=labels,x=x,detail=detail,warnings=w)
    require(len(rows)==len(result),"Duplicate IDs")
    return result,names


def write(path,obj, *, prediction=False):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(".tmp")
    # The scored prediction files were serialized on Windows, including the final CRLF.
    newline = "\r\n" if prediction or path.name == "predictions.json" else None
    tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf8",newline=newline)
    tmp.replace(path)


def evaluate():
    sample,names=infer(SAMPLE)
    for r in read(SAMPLE/"task2_error_taxonomy.json")["samples"]:
        sample[r["sample_id"]]["gold"]={names.index(v)+1 for v in r["output"]["taxonomy_error"]}
    return {v:compare(sample,names,v) for v in ("v2","v3")}


def main():
    from src.grading.guided_feedback import feedback, leakage
    report=evaluate()
    public,names=infer(PUBLIC)
    space=read(PUBLIC/"label_space.json")
    rows=read(PUBLIC/"task3_feedback.json")["samples"]
    requests=read(LEVELS_FILE)
    task3={r["sample_id"]:r for r in rows}
    require(public.keys()==task3.keys() and len(rows)==len(public),"Task 3 IDs")
    report["levels"]=audit_levels(requests,task3,space["feedback_level"])
    levels={r["sample_id"]:r["requested_level"] for r in requests}
    report["public_levels"]=dict(Counter(levels[k] for k in public))
    baseline=validate(read(WORK/"public/task3/predictions.json"),set(public),3,{},names)
    before=validate(read(ROOT/"task2/predictions.json"),set(public),2,{},names)
    outputs={2:[],3:[]}
    stats=Counter()
    for k,r in public.items():
        x,detail=r["x"],r["detail"]
        require(set(before[k]["taxonomy_error"])=={names[i-1] for i in r["v2"]},"Task 2 v2 baseline mismatch")
        labels=[names[i-1] for i in sorted(r["v3"])]
        text=feedback(x,r["v3"],detail,levels[k])
        require(not leakage(text,levels[k]),"Level check failed for "+k)
        require(not (labels and text.startswith("Kết quả phù hợp")), "Contradictory praise for "+k)
        outputs[2].append({"sample_id":k,"output":{"taxonomy_error":labels}})
        outputs[3].append({"sample_id":k,"output":{"taxonomy_error":labels,"feedback":text}})
        old=baseline[k]["feedback"]
        stats["label_mismatch_before"]+=set(before[k]["taxonomy_error"])!=set(baseline[k]["taxonomy_error"])
        stats["changed_task2"]+=r["v2"]!=r["v3"]
        stats["changed_feedback"]+=text!=old
        stats["probe_error"]+=bool(detail.get("probe_error"))
        stats["level_1_2_flags"]+=leakage(text,levels[k])
        for tag,body in [("before",old),("after",text)]:
            if levels[k]==3:
                stats["level3_with_line_"+tag]+=bool(re.search(r"\bdòng \d+",body))
            if levels[k]==2:
                stats["generic_compile_"+tag]+="có lỗi cú pháp hoặc khai báo chưa hợp lệ" in body
    for task,out in outputs.items():
        validate(out,set(public),task,{},names)
    for task,out in outputs.items():
        path=OUT/f"task{task}"/"predictions.json"
        write(path,out)
        validate(read(path),set(public),task,{},names)
    stats["label_mismatch_after"]=sum(a["output"]["taxonomy_error"]!=b["output"]["taxonomy_error"]
                                       for a,b in zip(outputs[2],outputs[3]))
    require(not stats["label_mismatch_after"],"Inconsistent labels")
    report["public"]=dict(stats)
    report["public_counts"]={name:{v:sum(i in r[v] for r in public.values()) for v in ("v2","v3")}
                             for i,name in enumerate(names,1)}
    write(OUT/"report.json",report)
    for v in ("v2","v3"):
        print(v,report[v]["macro"],report[v]["micro"])
    print(report["public_levels"],report["public"])


if __name__=="__main__":
    main()
