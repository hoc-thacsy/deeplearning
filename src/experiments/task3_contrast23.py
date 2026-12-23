"""Text-only Level 3 hints from directly observed duplicate-removal behavior."""
from collections import Counter

from src.experiments.task3_hybrid2 import BEST, SHA, ids, inputs, audit, leakage
from src.experiments.task2_contrast23 import confirmed, crossfit
from src.grading.refined import write
from src.models.joint_llm import PRIVATE
from src.paths import RELEASE
from src.probes.contrast23 import OUT, panel
from src.probes.synthetic_data_generator import NAMES, ARRAY, LOGIC
from src.quickcheck import read, require, validate
from src.submission_archive import digest

TARGET = OUT/"Task3_contrast"


def hint(row,level,method,states):
    tags=ids(row)
    if level!=3 or LOGIC not in tags or method not in ("adjacent","sorted"):
        return row
    if method=="adjacent":
        case=(3,1,3,2)
        diagnosis="Với mảng 3, 1, 3, 2, số phần tử sau khi lọc bị sai vì kết quả vẫn giữ cả hai số 3."
        direction="Em thử theo dõi vòng lặp ở lần gặp số 3 thứ hai. Chương trình đã so sánh nó với những giá trị nào?"
    else:
        case=(3,1,2)
        diagnosis="Với mảng 3, 1, 2, chương trình in các giá trị theo thứ tự tăng dần. Thứ tự này sai so với thứ tự xuất hiện ban đầu."
        direction="Em thử theo dõi thứ tự của ba giá trị sau từng vòng lặp để tìm lúc thứ tự thay đổi."
    if states[list(panel("uniq")).index(case)]!=method:
        return row
    old=row["feedback"]
    if ARRAY in tags:
        # Keep the independently observed location and the bounds hint intact.
        if "chỉ số" not in old or "dòng" not in old:
            return row
        text=old+" "+diagnosis+" "+("Em thử xem lại vòng lặp lọc trùng." if method=="adjacent" else direction)
    elif tags=={3,4}:
        text=diagnosis+" "+direction
    else:
        return row
    require(not audit(text,level,sorted(tags)) and not leakage(text,level),"Review proposed feedback")
    return dict(row,feedback=text)


def run():
    require(not PRIVATE and digest(BEST)==SHA,"Expected public Hybrid 2")
    _,levels,_=inputs(RELEASE)
    base=validate(read(BEST),set(levels),3,{},NAMES)
    obs=read(OUT/"observations.json")
    hold=read(OUT/"holdout.json")
    pred=crossfit(obs)
    new=base.copy()
    changed=Counter()
    for k,row in base.items():
        if k not in obs:
            continue
        method=confirmed(obs[k],hold.get(k),pred.get(k))
        new[k]=hint(row,levels[k],method,obs[k]["runs"][0])
        if new[k]!=row:
            changed[method]+=1
    require(changed and all(base[k]["taxonomy_error"]==row["taxonomy_error"]
            and (base[k]==row or levels[k]==3)
            and not audit(row["feedback"],levels[k],sorted(ids(row)))
            and not leakage(row["feedback"],levels[k]) for k,row in new.items()),"Text-only check failed")
    records=[dict(sample_id=k,output=r) for k,r in new.items()]
    validate(records,set(levels),3,{},NAMES)
    dest=TARGET/"predictions.json"
    require(not dest.exists() or read(dest)==records,"Local trial differs")
    write(dest,records,prediction=True)
    report=dict(base=SHA,sha256=digest(dest),changed=changed,level=3,audited=len(new),
                public_score=None,labels_changed=0)
    from src.contrast_archive import scored_result
    report.update(scored_result(3,dest))
    write(TARGET/"report.json",report)
    print(report)


if __name__=="__main__":
    run()
