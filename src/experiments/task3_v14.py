"""V14. Cross-check types, parameter dependence and candidate redundant diagnoses."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import re

from src.experiments.evaluate_v5 import fit_predict
from src.experiments.package_trials import publish
from src.experiments.task1_v6 import GCC11, STABLE
from src.experiments.task1_v8 import consistent, supplement
from src.experiments.task3_v11 import source_rows, select
from src.experiments.task3_v13 import clean_text, compare, consensus, DEST as SCORED
from src.experiments.task3_v14_probes import controls, diagnostics, fresh_arrays
from src.grading.feedback_audit import CODE, FIX, audit
from src.grading.guided_feedback import leakage
from src.grading.refined import write
from src.grading.task2_v5 import LABELS
from src.models.joint_llm import PRIVATE, clean, csv_for
from src.paths import LEVELS_FILE, RUNS, RELEASE, SAMPLE
from src.probes.round13 import panel, OUT as EVIDENCE
from src.probes.round13_holdout import disjoint
from src.probes.round13_multi import key
from src.probes.synthetic_data_generator import function_span
from src.quickcheck import audit_levels, load, read, require, validate
from src.reproduce_best import feedback_level
from src.submission_archive import digest

BASE = SCORED / "predictions.json"
SHA = "bf531176d2f1df462735a29f0881b83ced002a4758ea1c5ad20d5b6c11569291"
V13 = RUNS / "experiments/task3_v13"
OUT = V13.with_name("task3_v14")
DEST = SCORED.with_name("Task3_V14")
TYPES = {"General":"một bản ghi tướng", "Battle":"một bản ghi trận đánh",
         "General*":"con trỏ tới bản ghi tướng", "Battle*":"con trỏ tới bản ghi trận đánh",
         "Node*":"con trỏ tới nút", "int":"số nguyên", "int*":"con trỏ tới số nguyên",
         "std::string":"chuỗi", "std::string*":"con trỏ tới chuỗi",
         "std::vector<General>":"danh sách các bản ghi tướng"}


def specific_error(err, category, src, line):
    """Only map a small set of compiler terms. Do not echo untrusted names or fixes."""
    if category == "bare_return":
        match = re.search(r"return-statement with no value, in function returning '([^']+)'",err)
        if match and match[1] in TYPES:
            return f"Hàm được khai báo trả về {TYPES[match[1]]} nhưng lệnh trả về ở vị trí này không có giá trị."
    elif category == "conversion":
        err = re.sub(r" \{aka '[^']+'\}", "", err)
        match = re.search(r"(?:cannot convert|from) '([^']+)' to '([^']+)'",err)
        if match and match[1] in TYPES and match[2] in TYPES:
            return f"Kiểu dữ liệu không khớp vì giá trị là {TYPES[match[1]]} nhưng vị trí này yêu cầu {TYPES[match[2]]}."
    elif category == "signature":
        if "getline(" in err and "const char [2]" in err:
            return "Lời gọi hàm getline không khớp với khai báo vì đối số phân cách được truyền dưới dạng chuỗi."
        if "getline(" in err and "int)" in err:
            return "Lời gọi hàm getline không khớp với khai báo vì đối số thứ ba có kiểu số nguyên."
        if "Node::Node(Battle&, std::nullptr_t)" in err:
            return "Không có hàm khởi tạo nút nào phù hợp với cặp đối số gồm bản ghi trận đánh và con trỏ rỗng."
    elif category == "struct_end":
        snippet=clean("\n".join(src.splitlines()[:line]))
        m=re.search(r"\bstruct\s+(General|Battle|Node|Date)\s*\{[^{}]*\}\s*$",snippet)
        if m:
            return f"Khai báo cấu trúc {m[1]} thiếu dấu kết thúc sau phần định nghĩa."
    elif category == "type":
        m=re.match(r"'(General|Battle|string)' does not name a type",err)
        if m:
            return f"Trình biên dịch chưa nhận diện được {m[1]} là tên kiểu dữ liệu tại điểm sử dụng."
    return None


def compilation_note(a,b,src,previous,diagnostic):
    errors=diagnostic.get("compiler",[])
    primary=a["x"]["raw"]
    if not errors or primary["compile"] or primary!=b["x"]["raw"]:
        return None
    first=errors[0]
    line=first["line"]
    anchor=f"dòng {line}, cột {first['column']}."
    if line!=primary.get("line") or anchor not in previous:
        return None
    reason=specific_error(primary.get("err",""),first["category"],src,line)
    if not reason:
        return None
    location,_,tail=previous.partition(anchor)
    # Preserve short sanitized compiler evidence, not unfiltered stderr.
    quote=tail[tail.index(" GCC báo "):] if " GCC báo " in tail else ""
    text=location+anchor+" "+reason+quote
    if first["category"]=="bare_return" and first["part"]:
        for item in errors[1:]:
            if (item["category"]=="bare_return" and item["part"]
                    and item["part"]!=first["part"] and item["line"]!=line):
                text += f" GCC cũng báo lỗi trả về thiếu giá trị ở {item['part']}, dòng {item['line']}."
                break
    return text


def reader_style(src):
    source=clean(src)
    try:
        start,end=function_span(source,"prob1")
    except (ValueError,IndexError):
        return None
    header=source[:start].split("prob1")[-1]
    body=source[start:end]
    literal=re.search(r'(?:\.\s*open|\bi?fstream\s+\w+)\s*\(\s*"[^"]+"',body)
    if literal:
        return "path"
    count=re.search(r"\bint\s*&\s*(\w+)\s*\)",header)
    if count:
        n=re.escape(count[1])
        allocation=re.search(r"new\s+(?:General|Battle)\s*\[\s*"+n+r"\s*\]",body)
        if (allocation and not re.search(r"\b"+n+r"\b",re.sub(r'"(?:\\.|[^"\\])*"',"",body[:allocation.start()]))
                and not re.search(r'\b(?:20|21)\b|\.csv"',body)):
            return "initial"
    return None


def classify(a,b,tags,style):
    xs=[r["x"] for r in (a,b)]
    if not tags or not all(x["compiled"] for x in xs):
        return None
    if all(x["multi"] for x in xs):
        if 9 in tags and style=="path":
            return "literal_path"
        if style=="initial" and tags=={3,9} and all(x["blocked"] and isinstance(x["data"],list) for x in xs):
            return "initial_count"
        if tags=={6,9} and all(x["data"]=="absent" for x in xs) and not style:
            return "missing_reader"
        return None
    if not all(x["kind"]==a["kind"] and not x["hard"] and not x["pow"] for x in xs):
        return None
    probes=[r["detail"].get("checks",[]) for r in (a,b)]
    if not probes[0] or probes[0]!=probes[1]:
        return None
    checks=Counter(bug for bug,_ in probes[0])
    if (tags=={8} and set(checks)=={"ok"} and all(x["f"]==1 for x in xs)):
        return "clean"
    if (tags=={3,8} and a["kind"]=="name" and set(checks)<={"ok","nonminimal","excess_prefix"}
            and checks["ok"]>=2 and checks["nonminimal"]+checks["excess_prefix"]>=2):
        return "prefix"
    return None


def filter_tags(old,branch):
    if branch=="clean":
        return set()
    if branch=="prefix":
        return old-{8}
    if branch in ("initial_count","missing_reader"):
        return old-{9}
    return old


def confirmed_clean(a,src):
    runs,extra=supplement(a["kind"],src)
    return (a["kind"]=="uniq" and consistent(runs)==["ok"]*len(list(panel("uniq")))
            and extra==["ok"]*len(list(disjoint("uniq"))))


def count_note(csv, old):
    """Require the same pair on the actual CSV, reversed rows and the shorter file."""
    if sorted(csv)!=["reverse","short","source"] or not all(v==csv["source"] for v in csv.values()):
        return None
    pattern=csv["source"]
    prefix="Kết quả đọc tệp của P1 thay đổi theo giá trị ban đầu của tham số số lượng."
    if pattern==["count","ok"] and prefix in old:
        return old.replace(prefix, "P1 trả sai số bản ghi khi tham số số lượng ban đầu bằng không. "
                            "Khi được truyền sẵn số dòng dữ liệu, hàm trả đúng số lượng, tên và thứ tự trên ba tệp thử.")
    if pattern==["count","crash"] and "số bản ghi trả về" in old:
        first,sep,rest=old.partition(" P1 là câu tiên quyết")
        if sep:
            return ("P1 sai trên cả ba tệp thử. Với số lượng ban đầu bằng không, hàm trả sai số bản ghi. "
                    "Khi được truyền sẵn số dòng dữ liệu, hàm dừng bất thường."+sep+rest)
    if pattern==["crash","ok"] and "Ở P1, chương trình dừng bất thường trước khi trả đủ kết quả." in old:
        return old.replace("Ở P1, chương trình dừng bất thường trước khi trả đủ kết quả.",
                           "Trên ba tệp thử, P1 dừng bất thường khi số lượng ban đầu bằng không. "
                           "Khi được truyền sẵn số dòng dữ liệu, hàm trả đúng số lượng, tên và thứ tự.")
    return None


def refine(old,tags,level,branch,extra,first,second,src,csv):
    kind=first["kind"]
    text=None
    new=set(tags)
    if not first["x"]["compiled"] and level==2 and 1 in tags:
        text=compilation_note(first,second,src,old,extra)
        branch="compiler"
    elif branch=="clean" and extra.get("extra_pass") and level in (2,3):
        text="Chương trình trả đúng số lượng và các giá trị phân biệt theo thứ tự xuất hiện đầu tiên trên các ca đã thử."
        if level==3:
            text+=" Em thử giải thích vì sao thứ tự này vẫn được giữ khi một giá trị lặp lại nhiều lần."
        new=set()
    elif branch=="prefix":
        tests=consistent(supplement(kind,src)[0])
        if (len(tests)==len(list(panel("name"))) and set(tests)=={"ok","nonminimal"}
                and tests.count("nonminimal")>=2):
            new=filter_tags(tags,branch)
            text=clean_text(old,level,tags,new)
    elif level==2 and first["x"]["multi"] and first["x"]["compiled"] and second["x"]["compiled"]:
        generic="Phần đọc dữ liệu có dấu hiệu phụ thuộc vào tên tệp hoặc kích thước cố định."
        if branch=="literal_path" and generic in old:
            text=old.replace(generic,"Trong P1 có thao tác mở tệp bằng tên cố định, không lấy tên từ tham số ở lần mở này.")
        elif branch=="initial_count" and generic in old:
            text=old.replace(generic,"P1 dùng ngay giá trị ban đầu của tham số số lượng để cấp phát mảng trước khi đếm các bản ghi.")
            new=filter_tags(tags,branch)
        elif branch=="missing_reader":
            text="Hàm đọc tệp ở P1 chưa được cài đặt theo giao diện đề bài. P1 là câu tiên quyết nên P2–P4 không được chấm."
            new=filter_tags(tags,branch)
        elif kind!="tree":
            text=count_note(csv,old)
            branch="input_count"
    if (not text or (old==text and tags==new) or audit(text,level,sorted(new)) or leakage(text,level)
            or (level==3 and (CODE.search(text) or FIX.search(text)))):
        return old,tags,None
    return text,new,branch


def evaluate(root, data):
    public=root==RELEASE
    part="public" if public else "sample"
    path=BASE if public else V13/"sample.json"
    require(digest(path)==read(V13/"report.json")[part]["sha256"],"Not V13")
    exams,_,space,tables,sources=load(root)
    require(space["taxonomy_error"]==LABELS,"Unexpected labels")
    if public:
        audit_levels(read(LEVELS_FILE),tables[2],space["feedback_level"])
    saved=validate(read(path),set(sources),3,{},LABELS)
    initial=[{r["id"]:r for r in cache[2 if public else 0]} for cache in data]
    unavailable={k for cc in ("gcc11","gcc15") for k,states in read(STABLE/(cc+"_checks.json")).items()
                 if not all(states)}
    queue={}
    planned={}
    for k,r in saved.items():
        a,b=[side[k] for side in initial]
        tags={LABELS.index(name)+1 for name in r["taxonomy_error"]}
        src=sources[k]
        level=feedback_level(tables[2][k]["input"]["target_feedback_level"],space)
        branch=classify(a,b,tags,reader_style(src) if a["x"]["multi"] and a["x"]["compiled"] else None)
        planned[k]=a,b,tags,level,branch
        if k in unavailable:
            continue
        if not a["x"]["compiled"] and 1 in tags and level==2:
            queue[k]=(a["kind"],src,True)
        elif branch=="clean" and level in (2,3) and confirmed_clean(a,src):
            queue[k]=(a["kind"],src,False)
    with ThreadPoolExecutor(max_workers=3) as pool:
        evidence=dict(zip(queue,pool.map(diagnostics,queue.values()),strict=True))
    output,changes,scores=[],{},[]
    for k,r in saved.items():
        a,b,tags,level,branch=planned[k]
        src=sources[k]
        csv={}
        if a["x"]["multi"] and a["x"]["compiled"]:
            exam=exams[tables[2][k]["input"]["exam_id"]]
            h=key(a["kind"],src,csv_for(exam))
            aux=read(EVIDENCE/"diagnostics"/(h+".json"))
            require(aux["key"]==h,"Wrong CSV diagnostic")
            csv=aux.get("csv",{})
        prev=r["feedback"]
        text,new,reason=(prev,tags,None) if k in unavailable else refine(
            prev,tags,level,branch,evidence.get(k,{}),a,b,src,csv)
        require(not leakage(text,level) and not audit(text,level,sorted(new)), "Invalid output")
        require(new<=tags and (tags==new or new or reason=="clean"), "Unsafe label edit")
        require(level!=1 or prev==text, "Level 1 text changed")
        if reason:
            changes[k]=dict(level=level,branch=reason,kind=a["kind"],text_change=text!=prev,removed=sorted(tags-new))
        output.append(dict(sample_id=k,output=dict(taxonomy_error=[LABELS[i-1] for i in sorted(new)],feedback=text)))
        if not public:
            scores.append((a["kind"],a["y"],tags,new))
    by_id=validate(output,set(saved),3,{},LABELS)
    require({k for k in saved if by_id[k]!=saved[k]}==changes.keys(),"Change set mismatch")
    dest=OUT/("predictions.json" if public else "sample.json")
    write(dest,output,prediction=True)
    write(OUT/(part+"_changes.json"),changes)
    write(OUT/(part+"_probes.json"),evidence)
    report=dict(n=len(saved),changed=len(changes),by_level=Counter(c["level"] for c in changes.values()),
                changes=Counter(c["branch"] for c in changes.values()),
                text_changes=sum(c["text_change"] for c in changes.values()),
                label_changes=sum(bool(c["removed"]) for c in changes.values()),
                audit_hits=0,leakage_hits=0,baseline_sha256=digest(path),sha256=digest(dest))
    if public:
        report["public_score"]=None
    else:
        report.update(score(scores))
    return report


def score(rows):
    result=compare(rows)
    result["v14"]=result.pop("v13")
    result["v13"]=result.pop("v12")
    result["groups"]={k:dict(v13=v["v12"],v14=v["v13"]) for k,v in result["groups"].items()}
    return result


def synthetic(data):
    rows=[real+syn for real,syn,_ in data]
    require([r["id"] for r in rows[0]]==[r["id"] for r in rows[1]],"Mismatched IDs")
    scores=[]
    for family in sorted({r["group"] for r in data[0][1]}):
        held=[i for i,r in enumerate(rows[0]) if r["group"]==family]
        prob=[fit_predict([r for r in side if r["group"]!=family],[side[i] for i in held]) for side in rows]
        for j,i in enumerate(held):
            a,b=[side[i] for side in rows]
            _,_,prior=select(a,b,prob[0][j],prob[1][j],True)
            old=consensus(a,b,prior)
            src=(GCC11/"v5/synthetic/programs"/(a["id"]+".cpp")).read_text(encoding="utf-8-sig")
            branch=classify(a,b,old,reader_style(src) if a["x"]["multi"] else None)
            # No supplementary panels are cached for synthetic submissions.
            new=filter_tags(old,branch) if branch!="clean" else old
            scores.append((family,a["y"],old,new))
    return dict(n=len(scores),changed=sum(old!=new for _,_,old,new in scores),**score(scores))


def run():
    require(not PRIVATE and digest(BASE)==SHA,"Expected public V13")
    require((GCC11/"evidence_inputs.sha256").read_bytes()==(RUNS/"evidence_inputs.sha256").read_bytes(),
            "Input stamp mismatch")
    checks=controls()
    require(all(checks.values()),"Failed paired probe controls")
    data=[source_rows(cc) for cc in (GCC11,RUNS)]
    sample=evaluate(SAMPLE,data)
    public=evaluate(RELEASE,data)
    print(public,flush=True)
    syn=synthetic(data)
    baseline=read(V13/"report.json")
    for before,after in ((baseline["sample"],sample),(baseline["label_ablation"]["seed"],syn)):
        require(before["v13"]==after["v13"],"V13 baseline changed")
        print(after["n"],after["v13"]["sample_f1"],after["v14"]["sample_f1"],after["improved"],after["worse"])
    report=dict(public=public,sample=sample,synthetic=syn,fresh_arrays=len(list(fresh_arrays())),controls=checks)
    write(OUT/"report.json",report)
    if all(row["v14"]["sample_f1"]>=row["v13"]["sample_f1"] for row in (sample,syn)):
        publish(DEST, {"predictions.json":(OUT/"predictions.json").read_bytes()})
    return report


if __name__=="__main__":
    run()
