"""V13 compares the V12 artifact against diagnosis changes supported by both GCC caches."""
from collections import Counter
import re

from src.experiments.evaluate_v5 import fit_predict, metrics
from src.experiments.package_trials import publish
from src.experiments.task1_v6 import GCC11, STABLE
from src.experiments.task3_v11 import compiler_message, select, source_rows
from src.grading.feedback_audit import CODE, FIX, audit
from src.grading.guided_feedback import leakage
from src.grading.refined import write
from src.grading.task2_v5 import LABELS
from src.grading.v4 import LABEL_SENTENCE
from src.models.joint_llm import PRIVATE, csv_for
from src.paths import LEVELS_FILE, RELEASE, RESULTS_DIR, RUNS, SAMPLE
from src.probes.round13 import OUT as DIAGNOSTICS
from src.probes.round13_multi import key
from src.probes.probe_task1_v4 import ORDERS, jobs
from src.quickcheck import audit_levels, load, read, require, validate
from src.reproduce_best import feedback_level
from src.submission_archive import digest

OUT = RUNS / "experiments/task3_v13"
V12 = OUT.with_name("task3_v12")
DEST = RESULTS_DIR / "NOP_BAI/02_THU_NGHIEM/Task3_V13"
PUBLIC_BASE = DEST.with_name("Task3_V12") / "predictions.json"
V12_SHA = "7f3c24e7ef2f443a2f8ff1ccd7cbab1c7c506b6ca664a16983f84f3dbd09c5ee"


def supported(row, old):
    """Prune only secondary predictions. A measured symptom overrides absence from rules."""
    x, d, rule = row["x"], row["detail"], row["rule"]
    if not x["compiled"] or not rule or len(old) < 2:
        return set(old)
    z = set(old)
    weak = old - rule
    if x["multi"]:
        issues = d.get("issues", {})
        errors = {b for b,_ in issues.values()}
        if x["blocked"] and 6 in old and all(issues.get(p,[None])[0]=="conversion" for p in ("1","5")):
            if "timeout" not in errors:
                z -= weak & {3, 8}
        if not errors & {"return","conversion"}:
            z -= weak & {6}
        if not x["hard"]:
            z -= weak & {9}
        z -= weak & {8}
    else:
        checks = {b for b,_ in d.get("checks", [])}
        if not checks or checks <= {"wrong", "crash"}:
            return z
        if "timeout" not in checks and not (x["kind"]=="arm" and old & {6,8,9}):
            z -= weak & {4}
        if "return" not in checks:
            z -= weak & {6}
        if not checks & {"bounds","pointer","null"}:
            z -= weak & {5}
        if not checks & {"format","missing_count","silent","other_output","count_only"}:
            z -= weak & {2}
        if not x["hard"]:
            z -= weak & {9}
        if not x["pow"] and not checks & {"excess_prefix","nonminimal"}:
            z -= weak & {8}
        if 6 in rule and 6 in z:
            z -= weak & {3}
    return z or set(old)


def consensus(first, second, old):
    a, b = supported(first,old), supported(second,old)
    return a if a == b else set(old)


def clean_text(text, level, old, new):
    if level == 1:
        return text
    for tag in old-new:
        if tag in LABEL_SENTENCE:
            for part in LABEL_SENTENCE[tag]:
                text = text.replace(part,"")
        if tag == 9:
            text = text.replace("Phần đọc dữ liệu có dấu hiệu phụ thuộc vào tên tệp hoặc kích thước cố định.", "")
    return " ".join(text.split())


def compiler_detail(x, tags, loc, level):
    raw = x["raw"]
    if not loc or loc.get("line") != raw.get("line") or 1 not in tags or not loc.get("column"):
        return None
    err = raw.get("err", "")
    location = f"tại dòng {loc['line']}, cột {loc['column']}"
    reason = None
    hint = "đối chiếu khai báo với vị trí đầu tiên trình biên dịch báo lỗi"
    if "must return" in err and "main" in err:
        reason = "Kiểu trả về của hàm chính chưa đúng quy định của C++11."
        hint = "đối chiếu kiểu trả về trong khai báo hàm chính với quy định của C++11"
    elif "was not declared" in err:
        hint = "kiểm tra phạm vi khai báo của tên được báo lỗi ở vị trí này"
    elif "variable or field" in err and "declared void" in err:
        reason = "Trình biên dịch không nhận diện được khai báo hàm tại vị trí này."
    elif "size of array" in err and "constant" in err:
        reason = "Kích thước mảng tại vị trí khai báo không phải biểu thức hằng nguyên theo yêu cầu."
    elif "expected ')'" in err:
        reason = "Biểu thức còn thiếu dấu đóng ngoặc tròn trước khi câu lệnh kết thúc."
    elif "No such file or directory" in err:
        reason = "Trình biên dịch không tìm thấy tệp được chỉ định trong phần nạp thư viện."
    elif "cannot convert" in err and "in return" in err:
        reason = "Kiểu giá trị được trả về không khớp với kiểu trả về đã khai báo của hàm."
    if reason:
        part = f" ở P{loc['part']}" if loc.get("part") else ""
        text = f"Lỗi biên dịch{part} {location}. {reason}"
    else:
        text = compiler_message(x,loc,tags)
    if not text:
        return None
    if level == 3:
        text += " Em thử " + hint + "."
    return text


def revise(level, old, previous, a, b, aux):
    x, other = a["x"], b["x"]
    if x["compiled"] != other["compiled"] or not old:
        return previous, old, None
    new = consensus(a,b,old)
    text = clean_text(previous,level,old,new) if old!=new else previous
    reason = "secondary"
    if not x["compiled"] and level >= 2 and not previous.startswith("Lỗi biên dịch"):
        if x["raw"].get("err") != other["raw"].get("err") or x["raw"].get("line") != other["raw"].get("line"):
            return previous,old,None
        err = x["raw"].get("err","")
        if x["multi"] and 1 in old:
            new = {1}
            if 9 in old and ".csv" in err:
                new.add(9)
            if 6 in old and re.search(r"return|no matching function|too (?:few|many) arguments|void value", err):
                new.add(6)
        text = compiler_detail(x,new,aux.get("location"),level)
        reason = "compiler"
    elif (level==2 and x["compiled"] and x["multi"] and 6 in new and new <= {3,6}
          and all("1" in ex["missing"] and ex["blocked"] for ex in (x,other))):
        if all(ex["data"]=="absent" for ex in (x,other)):
            text = "P1 chưa có phần cài đặt hàm đọc tệp theo giao diện đề bài."
        elif all(r["detail"].get("issues", {}).get("1",[None])[0]=="return" for r in (a,b)):
            text = "Hàm đọc tệp ở P1 chưa được cài đặt đầy đủ và kết thúc mà không trả về giá trị."
        else:
            return previous,old,None
        text += " P1 là câu tiên quyết nên P2–P4 không được chấm."
        reason = "missing_p1"
    if not text or (text == previous and new == old):
        return previous,old,None
    if (audit(text,level,sorted(new)) or leakage(text,level)
            or (level==3 and (not re.search(r"Em thử|Em có thể thử",text) or CODE.search(text) or FIX.search(text)))):
        return previous,old,None
    return text, new, reason


def contrast(part, checks, kind):
    """Describe only the exact tested contrast. No assumption about its cause."""
    if part in ("2","3") and len(checks)==len(ORDERS):
        small=[value for value,order in zip(checks,ORDERS) if len(order)==1]
        rest=[value for value,order in zip(checks,ORDERS) if len(order)>1]
        if small==["ok"] and rest==["wrong"]*4:
            return "Khi thử riêng, kết quả đúng ở ca một bản ghi nhưng sai ở cả bốn ca nhiều bản ghi."
        if set(checks)=={"wrong"}:
            return "Khi thử riêng, kết quả vẫn sai ngay cả với một bản ghi."
    if part=="4" and len(checks)==10:
        # The five final scenarios preserve the data structure. Only deletion positions change.
        intact,head,middle,tail,_pair=checks[5:]
        if kind!="tree" and intact=="ok" and middle=="crash" and head=="ok":
            return "Thử riêng cho thấy hàm xử lý được nút đầu nhưng dừng bất thường khi chỉ cần xóa một nút ở giữa."
        if kind!="tree" and intact=="ok" and (head,middle,tail)==("crash",)*3:
            return "Khi thử riêng, hàm chạy đúng nếu không cần xóa nhưng dừng bất thường khi xóa một nút ở đầu, giữa hoặc cuối."
        if intact=="wrong" and set(checks)=={"wrong"}:
            return "Khi thử riêng, kết quả vẫn sai ngay cả khi không cần xóa nút nào."
    return None


def part_observations(root, paired):
    notes={}
    for k,part,_,expected,h in jobs(root,paired[0]):
        a,b=[p[k]["x"] for p in paired]
        if not all(x["pass1"] and not x["blocked"] and part not in x["missing"] for x in (a,b)):
            continue
        paths=[cache/"v10/functions"/(h+".json") for cache in (GCC11,RUNS)]
        if not all(p.exists() for p in paths):
            continue
        entries=[read(p) for p in paths]
        require(all(r["key"]==h and r["part"]==part for r in entries), "Wrong function evidence")
        checks=entries[0]["checks"]
        if entries[1]["checks"]!=checks or len(checks)!=len(expected):
            continue
        note=contrast(part,checks,a["kind"])
        if note:
            notes.setdefault(k, {})[part]=note
    return notes


def insert_contrast(text, notes):
    sentences=text.split(". ")
    for p,note in sorted(notes.items()):
        for i, sentence in enumerate(sentences):
            if not re.search(rf"\bP{p}\b", sentence) or not re.search(
                    r"khác kết quả|chưa khớp|dừng bất thường|con trỏ rỗng", sentence):
                continue
            if sentence.startswith("Khi thử riêng"):
                note = note.replace("Khi thử riêng, kết quả", "Kết quả")
            sentences[i]=sentence.rstrip(".") + ". " + note.removesuffix(".")
            return ". ".join(sentences).rstrip(".") + "."
    return text


def process(root,data):
    public = root == RELEASE
    exams,_,space,tables,files=load(root)
    require(space["taxonomy_error"]==LABELS,"Changed labels")
    path = PUBLIC_BASE if public else V12/"sample.json"
    part = "public" if public else "sample"
    require(digest(path)==read(V12/"report.json")[part]["sha256"],"Wrong V12 reference")
    if public:
        require(digest(path)==V12_SHA, "Expected the scored V12 artifact")
        audit_levels(read(LEVELS_FILE),tables[2],space["feedback_level"])
    saved = validate(read(path),set(files),3,{},LABELS)
    paired=[{r["id"]:r for r in source[2 if public else 0]} for source in data]
    notes=part_observations(root,paired)
    unstable={k for gcc in ("gcc11","gcc15") for k,states in read(STABLE/(gcc+"_checks.json")).items() if not all(states)}
    changes,levels,removed = Counter(),Counter(),Counter()
    output=[]
    details={}
    for k,row in saved.items():
        inp=tables[2][k]["input"]
        level=feedback_level(inp["target_feedback_level"],space)
        a,b = [side[k] for side in paired]
        prev = row["feedback"]
        old = {LABELS.index(t)+1 for t in row["taxonomy_error"]}
        aux={}
        if not a["x"]["compiled"]:
            code_key=key(a["kind"], files[k], csv_for(exams[inp["exam_id"]]))
            rec=DIAGNOSTICS/"diagnostics"/(code_key+".json")
            if rec.exists():
                aux=read(rec)
                require(aux["key"]==code_key, "Stale diagnostic")
        text,new,branch = (prev,old,None) if k in unstable else revise(level,old,prev,a,b,aux)
        if level==2 and not branch and k in notes and k not in unstable:
            text=insert_contrast(text,notes[k])
            if text!=prev:
                branch="part_contrast"
        require(new <= old and bool(new)==bool(old), "Lost primary diagnosis")
        require(not leakage(text,level) and not audit(text,level,sorted(new)), "Unsafe output")
        require(level!=1 or prev==text, "Level 1 text changed")
        if branch:
            changes[branch]+=1
            levels[level]+=1
            removed.update(old-new)
            details[k]=dict(branch=branch,level=level,kind=a["kind"],removed=sorted(old-new),text_change=text!=prev)
        output.append(dict(sample_id=k, output=dict(taxonomy_error=[LABELS[t-1] for t in sorted(new)],feedback=text)))
    actual=validate(output,set(saved),3,{},LABELS)
    require({k for k in saved if actual[k]!=saved[k]}==set(details),"Mismatch in changed IDs")
    dest=OUT/("predictions.json" if public else "sample.json")
    write(dest,output,prediction=True)
    write(OUT/(part+"_changes.json"),details)
    summary=dict(n=len(saved),changes=changes,by_level=levels,removed=removed,changed=len(details),
                 label_changes=sum(bool(d["removed"]) for d in details.values()),
                 text_changes=sum(d["text_change"] for d in details.values()),baseline_sha256=digest(path),
                 sha256=digest(dest),audit_hits=0,leakage_hits=0)
    if public:
        summary["public_score"]=None
    else:
        sample=paired[0]
        summary.update(compare([(sample[k]["kind"],sample[k]["y"],{LABELS.index(t)+1 for t in saved[k]["taxonomy_error"]},
                                {LABELS.index(t)+1 for t in actual[k]["taxonomy_error"]}) for k in saved]))
    return summary


def compare(rows):
    def score(subset, idx):
        return metrics([r[1] for r in subset],[r[idx] for r in subset])
    groups={}
    for family in sorted({r[0] for r in rows}):
        items=[r for r in rows if r[0]==family]
        groups[family]=dict(v12=score(items,2)["sample_f1"],v13=score(items,3)["sample_f1"])
    def f1(g,p):
        return 2*len(g&p)/(len(g)+len(p)) if g or p else 1.
    delta=[f1(g,new)-f1(g,old) for _,g,old,new in rows]
    return dict(v12=score(rows,2),v13=score(rows,3),groups=groups,
                improved=sum(v>0 for v in delta),worse=sum(v<0 for v in delta),
                tied=sum(v==0 for v in delta))


def label_study(data):
    """Same group splits as V12. Assess the label selector before text-specific gates."""
    groups=[("exam",r["kind"]) for r in data[0][0]] + [("seed",r["group"]) for r in data[0][1]]
    paired=[real+syn for real,syn,_ in data]
    require([r["id"] for r in paired[0]]==[r["id"] for r in paired[1]],"Different group ordering")
    report={}
    for part in ("exam","seed"):
        details=[]
        for grp in sorted({item for item in groups if item[0]==part}):
            train=[i for i,g in enumerate(groups) if g!=grp]
            held=[i for i,g in enumerate(groups) if g==grp]
            prob=[fit_predict([rows[i] for i in train],[rows[i] for i in held]) for rows in paired]
            for j,i in enumerate(held):
                a,b = [rows[i] for rows in paired]
                _,_,base = select(a,b,prob[0][j],prob[1][j],True)
                details.append((grp[1],a["y"],base,consensus(a,b,base)))
        report[part]=dict(n=len(details),changed=sum(y!=z for _,_,y,z in details),**compare(details))
    return report


def main():
    require(not PRIVATE, "Public only")
    require((GCC11/"evidence_inputs.sha256").read_bytes()==(RUNS/"evidence_inputs.sha256").read_bytes(),
            "Different source data in the two caches")
    data = [source_rows(cc) for cc in (GCC11,RUNS)]
    sample = process(SAMPLE,data)
    public = process(RELEASE,data)
    study = label_study(data)
    reference=read(V12/"report.json")
    require(sample["v12"]==reference["sample"]["trial"],"V12 sample reference mismatch")
    for part in ("exam","seed"):
        require(study[part]["v12"]==reference["label_ablation"][part]["trial"],"V12 group mismatch")
    write(OUT/"report.json",dict(sample=sample,public=public,label_ablation=study))
    for item in (sample, study["seed"]):
        print(item["n"], item["v12"]["sample_f1"],item["v13"]["sample_f1"],item["improved"],item["worse"])
    print(public)
    publish(DEST, {"predictions.json":(OUT/"predictions.json").read_bytes()})


if __name__=="__main__":
    main()
