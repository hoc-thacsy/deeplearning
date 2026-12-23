"""Conservative Task 3 diagnostic additions independent of the rejected Task 2 trial."""
import re
from collections import Counter

from src.experiments import task3_hybrid2 as base
from src.experiments.task2_hybrid2 import P, guards
from src.experiments.task2_v17 import masked
from src.experiments.task3_hybrid2 import ids, inputs, audit, leakage, per_example_f1
from src.grading.refined import write
from src.paths import SAMPLE, RELEASE
from src.probes.synthetic_data_generator import NAMES
from src.probes.task1_recheck import grading_inputs
from src.quickcheck import require, read, validate
from src.replay_hybrid import scored_file, check
from src.submission_archive import digest

OUT = P / "Task3_Hybrid3"
P1 = re.compile(r"\bprob1\s*\([^(){};]*\bstring\b[^(){};]*\)\s*\{")
STREAM = re.compile(r"(?:\b(?:i?fstream)\s+\w+|\.\s*open)\s*\(")
CSV = re.compile(r'\s*"[^"\n]+\.csv"\s*[,)]', re.I)


def fixed_filename(source):
    code = masked(source)
    for match in P1.finditer(code):
        depth = 1
        for i in range(match.end(), len(code)):
            depth += (code[i] == "{") - (code[i] == "}")
            if depth == 0:
                for call in STREAM.finditer(code, match.end(), i):
                    if CSV.match(source, call.end(), i):
                        return True
                break
    return False


def revise(row, level, t2, source, loop):
    tags = ids(row)
    if level not in (2, 3) or 1 not in tags:
        return row
    text = row["feedback"]
    if level == 2 and 9 in t2 - tags and fixed_filename(source):
        tags.add(9)
        text += " Ở P1, lệnh mở tệp dùng tên cố định nên đường dẫn truyền vào hàm không được dùng trong lần mở này."
    if loop and 4 not in tags:
        tags.add(4)
        text = "Trong điều kiện vòng lặp, một tên được dùng khi chưa được khai báo trong phạm vi đó. " + text
    if tags == ids(row):
        return row
    require(not audit(text, level, sorted(tags)) and not leakage(text, level), "Invalid edit")
    return dict(taxonomy_error=[NAMES[i-1] for i in sorted(tags)], feedback=text)


def run():
    require(not base.PRIVATE, "Development only")
    check()
    loop = guards()
    report = dict(base_sha256=base.SHA, public_score=None)
    for split, root in (("sample", SAMPLE), ("public", RELEASE)):
        _, levels, _ = inputs(root)
        sources = {k:src for k, _, src in grading_inputs(root)}
        require(sources.keys() == levels.keys(), "Misaligned sources")
        if split == "sample":
            sample = validate(read(base.RUNS/"experiments/task3_v16a/sample.json"),set(levels),3,{},NAMES)
            for cc in (11,15):
                data = {r["key"]:r for r in read(P/f"gcc{cc}.json") if r["split"]=="sample"}
                before, after = [], []
                for k,row in sample.items():
                    proposal = set(data[k]["rule"])
                    old = base.choose(row, levels[k], proposal, "logic")
                    new = revise(old,levels[k],proposal,sources[k],k in loop)
                    for scores, pred in ((before,old),(after,new)):
                        scores.append(per_example_f1(set(data[k]["y"]),ids(pred)))
                report[f"sample_gcc{cc}"] = dict(
                    mean_f1=[round(sum(v)/len(v),5) for v in (before,after)],
                    exact=[v.count(1) for v in (before,after)],
                    wins=sum(a>b for a,b in zip(after,before)),losses=sum(a<b for a,b in zip(after,before)),
                    fixed_p1=sum(fixed_filename(s) for s in sources.values()))
            continue
        tags = validate(read(scored_file(2)),set(levels),2,{},NAMES)
        before = validate(read(base.BEST),set(levels),3,{},NAMES)
        after = {k:revise(r,levels[k],ids(tags[k]),sources[k],k in loop) for k,r in before.items()}
        changed = [k for k in after if before[k]!=after[k]]
        require(changed and all(ids(before[k]) < ids(after[k]) for k in changed), "Unexpected delta")
        require(all(not audit(r["feedback"],levels[k],sorted(ids(r))) and
                    not leakage(r["feedback"],levels[k]) for k,r in after.items()), "Feedback check failed")
        records = [dict(sample_id=k,output=r) for k,r in after.items()]
        validate(records,set(levels),3,{},NAMES)
        path = OUT/"predictions.KHONG_NOP.json"
        if not path.exists():
            write(path,records,prediction=True)
        require(read(path)==records, "Conflicting local trial")
        report.update(sha256=digest(path), public=dict(audited=len(after), changed=len(changed),
            added=Counter(i for k in changed for i in ids(after[k])-ids(before[k])),
            levels=Counter(levels[k] for k in changed),
            disagreements=[sum(ids(r)!=ids(tags[k]) for k,r in v.items()) for v in (before,after)]))
    from src.experiments.hybrid_regression import result
    report.update(result(3, path))
    write(OUT/"report.json",report)
    print(report)


if __name__ == "__main__":
    run()
