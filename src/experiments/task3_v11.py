"""Task 3 V11. Diagnose the first verified failure without claiming unexecuted faults."""
from collections import Counter
import re
from unittest.mock import patch

from src.experiments.evaluate_v5 import fit_predict, metrics
from src.experiments.package_trials import publish
from src.experiments.task1_v6 import GCC11, STABLE
from src.experiments.task1_v8 import consistent, supplement
from src.experiments.task3_label_study import labels, focused
from src.experiments.task3_v10 import revised_text
from src.grading import refined, task2_v5
from src.grading.evidence import features
from src.grading.feedback_audit import audit
from src.grading.guided_feedback import leakage, COMPILE
from src.grading.task2_v5 import LABELS
from src.grading.task3_v4 import compiler_quote
from src.models.joint_llm import PRIVATE, csv_for
from src.paths import LEVELS_FILE, RUNS, RELEASE, SAMPLE, RESULTS_DIR
from src.probes.round13 import OUT as EVIDENCE, panel
from src.probes.round13_holdout import disjoint
from src.probes.round13_multi import key as diagnostic_key
from src.quickcheck import audit_levels, read, load, validate, require
from src.reproduce_best import feedback_level
from src.submission_archive import digest
from src.tasks.task3_v6 import render
from src.verify_submissions import BASE_1105, files_1105

OUT=RUNS/"experiments/task3_v11"
DEST=RESULTS_DIR/"NOP_BAI/02_THU_NGHIEM/Task3_V11"
CONVERSIONS={"stoi","stof","stol","stod"}


def source_rows(cache):
    with patch.multiple(refined, WORK=cache/"rl",OUT=cache/"refined",ROOT=cache/"task2_v2"), \
            patch.object(task2_v5,"SYN",cache/"v5/synthetic"):
        real=task2_v5.real_rows(SAMPLE,True)
        synthetic=task2_v5.synthetic_rows()
        public=task2_v5.real_rows(RELEASE,False)
    data=read(cache/"v5/synthetic/dataset.json")["rows"]
    for r,s in zip(synthetic,data,strict=True):
        require(r["id"]==s["id"],"Synthetic order changed")
        ev=s["evidence"]
        src=(cache/"v5/synthetic/programs"/(s["id"]+".cpp")).read_text(encoding="utf8")
        r.update(x=features(src,ev["probe"],None),detail=ev["detail"])
    return real,synthetic,public


def evidence_flags(row, old):
    """Use the same selectors for public, development and held-out synthetic programs."""
    x,d=row["x"],row["detail"]
    if not x["compiled"]:
        if x["multi"] and x["raw"].get("line") and 1 in old:
            err=x["raw"].get("err","")
            tags={1}
            if ".csv" in err and "No such file" in err:
                tags.add(9)
            if 6 in old and re.search(r"no matching function|too (?:few|many) arguments",err):
                tags.add(6)
            return "compile",tags
        return None,old
    if x["multi"]:
        issues=d.get("issues",{})
        if x["blocked"] and any(issues.get(i,[None])[0]=="conversion" for i in ("1","6")):
            return "conversion",{6} | (old & {9} if x["hard"] else set())
        return None,old
    checks=[issue for issue,_ in d.get("checks",[])]
    if not checks or len(checks)<12:
        return None,old
    if x["counts"] and set(x["counts"])=={"silent"} and set(checks)=={"silent"}:
        return "silent",{2,3}
    if (x["f"]==1 and set(checks)=={"ok"} and not x["pow"] and not x["hard"]
            and old and old<={8}):
        return "verified",set()
    return None,old


def proposed(a,b,old,other):
    if old!=other:
        return None,old
    left,right=evidence_flags(a,old),evidence_flags(b,other)
    return left if left==right else (None,old)


def select(a,b,left,right,v12):
    primary,secondary=(a["rule"],left),(b["rule"],right)
    old,other=labels(*primary,.8),labels(*secondary,.8)
    branch,new=proposed(a,b,old,other)
    if v12:
        if branch=="conversion":
            new=old
        elif branch is None:
            pruned=focused(primary,secondary,.95)
            if pruned!=old:
                branch,new="secondary",pruned
    return old,branch,new


def evaluate(data,v12=False):
    real,synthetic,_=data[0]
    groups=[("exam",s["kind"]) for s in real]+[("seed",s["group"]) for s in synthetic]
    rows=[r+s for r,s,_ in data]
    require([r["id"] for r in rows[0]]==[r["id"] for r in rows[1]],"Pair alignment")
    cases={"exam":[],"seed":[]}
    sample={}
    for group in sorted(set(groups)):
        xs=[i for i,g in enumerate(groups) if g==group]
        ys=[i for i,g in enumerate(groups) if g!=group]
        probs=[fit_predict([rr[i] for i in ys],[rr[i] for i in xs]) for rr in rows]
        for j,i in enumerate(xs):
            a,b=[rr[i] for rr in rows]
            old,branch,new=select(a,b,probs[0][j],probs[1][j],v12)
            cases[group[0]].append((group[1],a["y"],old,new,branch))
            if group[0]=="exam":
                sample[a["id"]]=(old,branch,new)
    report={}
    for name,items in cases.items():
        gold=[r[1] for r in items]
        def score(target):
            return {version:metrics([r[1] for r in target],[r[n] for r in target])
                    for version,n in (("baseline",2),("trial",3))}
        report[name]=dict(n=len(gold), **score(items),
            changed=Counter(branch for _,_,old,new,branch in items if old!=new),
            groups={g: {k:v["sample_f1"] for k,v in score([r for r in items if r[0]==g]).items()}
                    for g in sorted({r[0] for r in items})})
    return report,sample


def compiler_message(x, where, tags):
    err=x["raw"].get("err","")
    if not where or where.get("line")!=x["raw"].get("line"):
        return None
    line, col=where["line"],where["column"]
    context=" ở P"+str(where["part"]) if where.get("part") else ""
    reason=next((text for pattern,text in COMPILE if pattern in err),None)
    if "return-statement with no value" in err:
        reason="hàm có kiểu trả về khác void nhưng một nhánh kết thúc mà không trả lại giá trị"
    elif "no matching function" in err:
        reason="đối số của lời gọi hàm không khớp với khai báo nào"
    elif "does not name a type" in err:
        reason="tên dùng làm kiểu dữ liệu chưa được nhận diện tại vị trí khai báo"
    elif "was not declared in this scope" in err:
        reason="tên được sử dụng nằm ngoài phạm vi khai báo hoặc chưa được khai báo"
    elif 9 in tags:
        reason="tên tệp dữ liệu xuất hiện trong chỉ thị nạp thư viện nhưng trình biên dịch không tìm thấy tệp đó"
    elif "cannot convert" in err or "could not convert" in err:
        reason="kiểu giá trị không tương thích với kiểu dữ liệu được yêu cầu"
    elif "expected ',' or ';'" in err:
        reason="khai báo trước đó chưa được phân cách hoặc kết thúc hợp lệ"
    if not reason:
        return None
    # Quote only a short complete diagnostic, never suggestions or program lines.
    quoted=compiler_quote(x)
    match=re.search(r"“error: (.+)”",quoted)
    detail=""
    if match and len(match[1])<90 and not re.search(r"[()<>/\\]|dấu |\b(?:did you mean|suggestion)\b",match[1],re.I):
        detail=" GCC báo “"+match[1]+"”."
    return f"Lỗi biên dịch{context} tại dòng {line}, cột {col}. {reason[0].upper()+reason[1:]}.{detail}"


def uncertain_names(a,b,previous):
    # Report only the shared observation when the full probes disagree on names.
    pair=(a["x"],b["x"])
    return ("tên hoặc thứ tự không khớp" in previous and
            all(x["multi"] and x["compiled"] and not x["parts"].get("limited")
                and isinstance(x["data"],list) and len(x["data"])==3
                and x["data"][0] and x["data"][2]<1 for x in pair)
            and pair[0]["data"][1]!=pair[1]["data"][1])


def revise(level, old, tags, branch, new, r, auxiliary, runs, extra, v12=True):
    # Unknown or ambiguous data never produces a correction.
    if branch=="secondary":
        text=revised_text(old,level,tags,new)
    elif branch=="compile" and level==2:
        text=compiler_message(r["x"],auxiliary.get("location"),new)
    elif branch in ("conversion","names") and level==2:
        evidence=auxiliary.get("csv",{})
        modes=("source","reverse","short")
        if not all(evidence.get(mode) for mode in modes):
            return old,tags,None
        errors={err for mode in modes for err in evidence[mode]}
        if branch=="names" and errors=={"ok"} and tags==new:
            text=("Ở P1, khi chỉ kiểm tra số lượng, tên và thứ tự trên tệp gốc, hàm đọc cho kết quả đúng. "
                  "Khi kiểm tra thêm các trường chi tiết trên bản CSV ghi lại, kết quả chưa khớp "
                  "và số tên đọc đúng thay đổi giữa các lần chạy. ")
        elif branch=="conversion" and len(errors)==1 and errors<=CONVERSIONS and 9 not in new:
            text=(f"P1 sai khi đọc tệp CSV. Hàm {next(iter(errors))} báo lỗi chuyển dữ liệu sang số "
                  "trên cả tệp gốc và tệp rút gọn. ")
        else:
            return old,tags,None
        text+=("P1 là câu tiên quyết để chấm P2–P4." if v12
               else "P1 là câu tiên quyết nên P2–P4 không được chấm.")
    elif branch in ("verified","silent"):
        kind=r["kind"]
        observed=consistent(runs)
        if len(observed)!=len(list(panel(kind))):
            return old,tags,None
        if branch=="verified":
            if set(observed)!={"ok"} or extra!=["ok"]*len(list(disjoint(kind))) or level!=1:
                return old,tags,None
            text="Bài làm của em đạt các ca đã thử. Em tiếp tục phát huy nhé!"
        else:
            if set(observed)!={"silent"} or level==1:
                return old,tags,None
            text=("Chương trình kết thúc nhưng đầu ra trống ở tất cả các ca đã chạy. "
                  "Kết quả chưa đúng vì không có dữ liệu để đối chiếu với yêu cầu của đề.")
            if level==3:
                text+=" Em thử lần theo đường chạy từ lúc đọc dữ liệu đến khi chương trình kết thúc."
    else:
        return old,tags,None
    if not text or audit(text,level,sorted(new)) or leakage(text,level):
        return old,tags,None
    return text,new,branch


def process(root, data, saved=None, v12=False):
    directory=OUT.with_name("task3_v12") if v12 else OUT
    public=root==RELEASE
    exams,_,space,tables,files=load(root)
    require(space["taxonomy_error"]==LABELS,"Taxonomy changed")
    if public:
        path=files_1105()[2]
        require(digest(path)==BASE_1105[2][3],"Wrong V9b")
        base=validate(read(path),set(files),3,{},LABELS)
        audit_levels(read(LEVELS_FILE),tables[2],space["feedback_level"])
        predictions=[]
        for real,syn,rows in data:
            proba=fit_predict(syn+real,rows)
            predictions.append({r["id"]:p for r,p in zip(rows,proba,strict=True)})
    idx=2 if public else 0
    primary,secondary=[{r["id"]:r for r in d[idx]} for d in data]
    unstable={k for cc in ("gcc11","gcc15") for k,items in read(STABLE/(cc+"_checks.json")).items() if not all(items)}
    changes,by_level=Counter(),Counter()
    output,old_all,new_all,truth=[],[],[],[]
    text_changes=tag_changes=0
    for k,row in primary.items():
        inp=tables[2][k]["input"]
        level=feedback_level(inp["target_feedback_level"],space)
        if public:
            old,branch,new=select(row,secondary[k],predictions[0][k],predictions[1][k],v12)
            require(set(base[k]["taxonomy_error"])=={LABELS[i-1] for i in old},"Wrong baseline labels")
            previous=base[k]["feedback"]
        else:
            old,branch,new=saved[k]
            previous=render(row,old,level)[1]
        x=row["x"]
        src=files[k]
        if branch=="compile" and x["raw"].get("err")!=secondary[k]["x"]["raw"].get("err"):
            branch=None
        if k in unstable:
            branch=None
        if v12 and uncertain_names(row,secondary[k],previous):
            branch,new="names",old
        aux={}
        if branch in ("compile","conversion","names"):
            path=csv_for(exams[inp["exam_id"]])
            h=diagnostic_key(row["kind"],src,path)
            rec=EVIDENCE/"diagnostics"/(h+".json")
            if rec.exists():
                aux=read(rec)
                require(aux["key"]==h, "Diagnostic changed")
        runs,extra=supplement(row["kind"],src)
        text,actual,branch=revise(level,previous,old,branch,new,row,aux,runs,extra,v12)
        if branch and (actual!=old or text!=previous):
            changes[branch]+=1
            by_level[level]+=1
            text_changes+=int(text!=previous)
            tag_changes+=int(actual!=old)
        require(not audit(text,level,sorted(actual)) and not leakage(text,level),"Invalid feedback")
        output.append(dict(sample_id=k,output=dict(taxonomy_error=[LABELS[t-1] for t in sorted(actual)],feedback=text)))
        if not public:
            old_all.append(old)
            new_all.append(actual)
            truth.append(row["y"])
    validate(output,set(files),3,{},LABELS)
    dest=directory/("predictions.json" if public else "sample.json")
    require(not dest.exists() or read(dest)==output,"Different output exists for this version")
    refined.write(dest,output,prediction=True)
    summary=dict(n=len(output),changes=changes,changed=sum(changes.values()),by_level=by_level,
                 text_changes=text_changes,label_changes=tag_changes,sha256=digest(dest))
    if public:
        summary.update(baseline_sha256=BASE_1105[2][3],public_score=None)
    else:
        summary.update(baseline=metrics(truth,old_all),trial=metrics(truth,new_all))
    return summary


def main(v12=False):
    require(not PRIVATE,"Public only")
    directory=OUT.with_name("task3_v12") if v12 else OUT
    data=[source_rows(cc) for cc in (GCC11,RUNS)]
    evaluation,saved=evaluate(data,v12)
    sample=process(SAMPLE,data,saved,v12)
    public=process(RELEASE,data,v12=v12)
    refined.write(directory/"report.json",dict(sample=sample,public=public,label_ablation=evaluation))
    for item in [*evaluation.values(),sample]:
        print(item["n"],item.get("changed"),item["baseline"]["sample_f1"],item["trial"]["sample_f1"])
    print(public)
    if v12:
        publish(DEST.with_name("Task3_V12"),{"predictions.json":(directory/"predictions.json").read_bytes()})


if __name__=="__main__":
    import argparse
    ap=argparse.ArgumentParser()
    ap.add_argument("--v12",action="store_true",help="Preserve other P1 diagnoses and filter weak labels")
    main(ap.parse_args().v12)
