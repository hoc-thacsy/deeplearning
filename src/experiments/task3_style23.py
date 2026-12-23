"""Paired retrieval and wording experiment. Never changes diagnostic labels."""
import argparse
from collections import Counter
from hashlib import sha256
import json
import re
from urllib.request import Request, urlopen

from src.experiments.task3_hybrid2 import BEST, SHA, choose, ids, inputs, audit, leakage
from src.experiments.task2_v17 import masked
from src.grading.refined import write
from src.models.joint_llm import PRIVATE
from src.paths import SAMPLE, RELEASE, RUNS
from src.probes.synthetic_data_generator import NAMES
from src.quickcheck import read, require, validate
from src.submission_archive import digest

OUT = RUNS/"experiments/contrast23/Task3_style"
MODEL = "qwen2.5-coder:1.5b"
REV = "d7372fd828518a4d38b1eb196c673c31a85f2ed302b3d1e406c4c2d1b64a0668"
URL = "http://127.0.0.1:11434/api/"
OPTIONS = dict(temperature=0,seed=42,num_ctx=1536,num_predict=12,num_gpu=0,num_thread=4)


def retrieve(pool, key, level, category):
    # Only anonymised style examples. No sample ID or actual program sent to the model.
    matches = []
    for k,(lvl,text) in pool.items():
        if k==key or lvl!=level:
            continue
        if category=="conversion" and re.search(r"\bP1\b",text) and re.search(r"\bsto[ifdl]\b",text):
            matches.append(re.sub(r"\bsto[ifdl]\b","[hàm]",text))
        if category=="praise" and re.fullmatch(r"\w+[.!]",text.strip()):
            matches.append(text.strip())
    return matches[:3]


def phrasing(category, func=None):
    if category=="conversion":
        return f"P1 sai vì hàm {func} gặp lỗi khi chuyển chuỗi sang số. P1 là câu tiên quyết nên P2–P4 không được chấm."
    if category=="praise":
        return "Tốt. Bài làm đạt các ca đã thử."
    raise ValueError(category)


def prompt(level, evidence, choices, examples):
    context = "\n".join(examples) if examples else "Không có."
    return (f"Chọn lời nhận xét tiếng Việt phù hợp cho học viên ở mức {level}. "
            "Mức 1 chỉ khen ngắn gọn hoặc nhắc nhẹ, không chỉ lỗi. Mức 2 nêu vị trí và nguyên nhân. "
            "Không hướng dẫn sửa, không đưa mã. Giữ đúng bằng chứng. Ưu tiên lời ngắn gọn gần với "
            "phong cách của giảng viên, không sao chép chi tiết của bài khác.\n"
            f"Ví dụ cùng mức\n{context}\nBằng chứng\n{evidence}\nA. {choices[0]}\nB. {choices[1]}\n"
            "Chỉ chọn A hoặc B.")


def select(requests, infer):
    selected = []
    for order,text in enumerate(requests):
        answer = infer(text)
        require(answer in ("A","B"), "Invalid selection")
        selected.append(("AB".index(answer)+order)%2)
    return "new" if selected==[1,1] else "old" if selected==[0,0] else "unstable"


def judge(cache, refresh):
    if refresh:
        with urlopen(URL+"tags",timeout=10) as reply:
            require(any(m["digest"]==REV and m["name"]==MODEL for m in json.load(reply)["models"]),
                    "Model revision mismatch")

    def infer(text):
        key = sha256(json.dumps([MODEL,REV,OPTIONS,text],sort_keys=True).encode()).hexdigest()
        if key not in cache:
            require(refresh, "Run with --refresh to obtain missing local responses")
            payload = dict(model=MODEL,prompt=text,stream=False,options=OPTIONS,keep_alive="2m",
                           format={"type":"string","enum":["A","B"]})
            with urlopen(Request(URL+"generate",json.dumps(payload).encode(),
                                 {"Content-Type":"application/json"}),timeout=120) as reply:
                response=json.load(reply)
            require(response.get("done"),"Incomplete generation")
            cache[key]=json.loads(response["response"])
            write(OUT/"votes.json",cache)
        return cache[key]
    return infer


def category(level, row, features, source):
    labels=ids(row)
    if level==1 and not labels and all(f["t_ok"]==1 and f["d_ok"]==1 and not f["d_overflow"]
                                        and not f["t_any_fail"] for f in features):
        return "praise",None,"Tất cả ca đã kiểm tra đều đạt. Chưa kiểm tra mọi đầu vào."
    if level==2 and labels in ({6},{3,6}) and "P1" in row["feedback"] and all(
            f["multi"] and f["p1_conversion"] and not f["p1_pass"] for f in features):
        calls=set(re.findall(r"\b(sto[ifdl])\s*\(",masked(source)))
        if len(calls)==1:
            func=calls.pop()
            return "conversion",func,f"P1 dừng khi chuyển chuỗi sang số bằng {func}. P1 là điều kiện chấm P2–P4."
    return None


def overlap(a,b):
    """Token F1 is a style proxy only, not a leaderboard score."""
    x,y=[Counter(re.findall(r"\w+",s.lower())) for s in (a,b)]
    return 2*sum((x&y).values())/max(1,sum(x.values())+sum(y.values()))


def run(refresh=False):
    require(not PRIVATE and digest(BEST)==SHA,"Public trial only")
    path=OUT/"votes.json"
    cache=read(path) if path.exists() and not refresh else {}
    infer=judge(cache,refresh)
    refs=read(SAMPLE/"task3_feedback.json")["samples"]
    sl=inputs(SAMPLE)[1]
    pool={r["sample_id"]:(sl[r["sample_id"]],r["output"]["feedback"]) for r in refs}
    tables=[{r["key"]:r for r in read(RUNS/f"experiments/hybrid23plus/gcc{cc}.json")} for cc in (11,15)]
    report=dict(model=MODEL,revision=REV,options=OPTIONS,base=SHA,public_score=None)
    supported=set()
    for split,folder in (("sample",SAMPLE),("public",RELEASE)):
        samples,levels,_=inputs(folder)
        base=validate(read(BEST if split=="public" else RUNS/"experiments/task3_v16a/sample.json"),
                      set(levels),3,{},NAMES)
        if split=="sample":
            base={k:choose(row,levels[k],set(tables[0][k]["rule"]),"logic") for k,row in base.items()}
        new=base.copy()
        stats={}
        for k,row in base.items():
            level=levels[k]
            source=(folder/samples[k]["code_file"]).read_text(encoding="utf-8-sig")
            scope=category(level,row,[t[k]["f"] for t in tables],source)
            if not scope:
                continue
            kind,func,evidence=scope
            refs=retrieve(pool,k,level,kind)
            if not refs:
                continue
            old=row["feedback"]
            proposal=phrasing(kind,func)
            require(not audit(proposal,level,sorted(ids(row))) and not leakage(proposal,level),"Invalid wording")
            results={}
            for mode,examples in (("zero",[]),("rag",refs)):
                requests=[prompt(level,evidence,pair,examples) for pair in ((old,proposal),(proposal,old))]
                results[mode]=select(requests,infer)
            s=stats.setdefault(kind,dict(zero=Counter(),rag=Counter(),n=0,changed=0))
            s["n"]+=1
            for mode in results:
                s[mode][results[mode]]+=1
            if split=="sample":
                # Score only after generation. A held-out reference cannot enter its prompt.
                s.setdefault("token_f1",[]).append([round(overlap(v,pool[k][1]),5) for v in (old,proposal)])
            if results["rag"]=="new" and (split=="sample" or kind in supported):
                new[k]=dict(row,feedback=proposal)
                s["changed"]+=1
        report[split]=stats
        if split=="sample":
            for kind,s in stats.items():
                if s["n"]>=2 and s["changed"]==s["n"] and all(b>a for a,b in s["token_f1"]):
                    supported.add(kind)
            continue
        require(all(ids(new[k])==ids(r) and not audit(new[k]["feedback"],levels[k],sorted(ids(r)))
                    and not leakage(new[k]["feedback"],levels[k]) for k,r in base.items()),"Unexpected edit")
        if new!=base:
            records=[dict(sample_id=k,output=r) for k,r in new.items()]
            validate(records,set(base),3,{},NAMES)
            dest=OUT/"predictions.json"
            require(not dest.exists() or read(dest)==records,"Local result differs")
            write(dest,records,prediction=True)
            report["sha256"]=digest(dest)
    report.update(calls=len(cache),supported=sorted(supported),votes_sha256=digest(path))
    write(OUT/"report.json",report)
    print(report)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--refresh",action="store_true")
    parser.add_argument("--mistral",action="store_true")
    args=parser.parse_args()
    if args.mistral:
        MODEL="mistral:latest"
        REV="f974a74358d62a017b37c6f424fcdf2744ca02926c4f952513ddf474b2fa5091"
        OUT=OUT.parent/"Task3_mistral"
    run(args.refresh)
