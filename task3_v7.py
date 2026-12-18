"""Ablate Level 2 compiler messages while preserving V6 labels and all other feedback."""
from collections import Counter
from pathlib import Path
import re
from statistics import mean

from evaluate_v5 import as_sets, fit_predict
from feedback_audit import audit
from guided_feedback import compilation, leakage
from quickcheck import audit_levels, read, require, validate
from refined import PUBLIC, SAMPLE, write
from run_bandit import lexical
from submission_archive import EXPECTED, V7_LOW, V7_LOW_SHA, digest
from task2_v5 import real_rows, synthetic_rows, fuse, rules_matrix, predict_public
from task2_v7 import save_candidate
from task3_v4 import compiler_quote
from task3_v6 import render

BASE = Path("NOP_BAI/01_TOT_NHAT/Task3_V6_0.4802/predictions.json")
DEST = V7_LOW
OUT = Path("runs/v10/task3_v7.json")
PARTS = {
    "list": ("đọc tệp", "tạo danh sách", "tìm tướng lớn tuổi nhất", "xóa theo quốc tịch"),
    "tree": ("đọc tệp", "tạo cây tìm kiếm", "đếm theo năm sinh", "xóa theo trận đánh"),
    "battle": ("đọc tệp", "tạo danh sách", "đếm theo khoảng năm", "xóa theo tên tướng"),
}


def part_at(code, line, kind):
    """Require an opening brace, preserve physical lines and skip strings and comments."""
    if kind not in PARTS or not line or not 1 <= line <= len(code.splitlines()):
        return ""
    before = "\n".join(code.splitlines()[:line])
    masked = re.sub(r"""//[^\n]*|/\*[\s\S]*?(?:\*/|\Z)|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'""",
                    lambda m: " "*len(m[0]), before)
    matches = list(re.finditer(r"\bprob([1-4])\s*\([^;{}]*\)\s*\{", masked))
    if not matches:
        return ""
    last = matches[-1]
    depth = 1
    for char in masked[last.end():]:
        depth += int(char == "{") - int(char == "}")
        if not depth:
            return ""
    part = int(last[1])
    return f"P{part} ({PARTS[kind][part-1]})"


def diagnose(old, x, tags, level, code, quote=True):
    if level != 2 or x["compiled"] or x["blank"] or 1 not in tags:
        return old
    line = x["raw"].get("line")
    note = compiler_quote(x)
    if not note or not line:
        return old
    description = compilation(x,2)
    prefix = note+" "+description
    if not old.startswith(prefix):
        return old
    where = part_at(code, line, x["kind"])
    reason = description.split(f"gần dòng {line}",1)[-1]
    reason = reason.removeprefix(" vì ").removeprefix(", ")
    if not reason or reason == description or "có lỗi cú pháp hoặc khai báo" in reason:
        return old
    location = f" ở {where}" if where else ""
    text = f"Lỗi biên dịch{location} gần dòng {line} vì {reason}"
    if quote:
        # Keep only the pre-audited diagnostic. No code context or suggested repair.
        text += " " + note[note.index("“"):]
    text += old[len(prefix):]
    if audit(text,2,sorted(tags)) or leakage(text,2):
        return old
    return text


def evaluate(root, rows, labels):
    names = read(root/"label_space.json")["taxonomy_error"]
    data = read(root/"task3_feedback.json")["samples"]
    items = {r["sample_id"]:r for r in data}
    require(len(rows)==len(labels)==len(items)==len(data), "Task 3 row count")
    if root == PUBLIC:
        audit_levels(read(Path("t3-feedback/task3_requested_levels.json")),items,
                     read(root/"label_space.json")["feedback_level"])
        base = BASE if BASE.is_file() else Path("runs/reproduced/task3/predictions.json")
        require(digest(base)==EXPECTED[2], "Task 3 baseline hash")
        saved = validate(read(base),set(items),3,{},names)
    counts = Counter()
    measures = {v:[] for v in ("v6","compact","vietnamese")}
    texts = {v:[] for v in measures}
    output = []
    for row,y in zip(rows,labels):
        k = row["id"]
        inp = items[k]["input"]
        level = int(inp["target_feedback_level"].split()[1])
        tags = set(y)-{7}
        names_y = [names[i-1] for i in sorted(tags)]
        code = (root/inp["code_file"]).read_text(encoding="utf-8-sig")
        old = render(row,tags,level)[1]
        if root==PUBLIC:
            require(saved[k]==dict(taxonomy_error=names_y,feedback=old), "V6 mismatch")
        variants = dict(v6=old,compact=diagnose(old,row["x"],tags,level,code),
                        vietnamese=diagnose(old,row["x"],tags,level,code,False))
        if level==2:
            for label,t in variants.items():
                texts[label].append(t)
                if root==SAMPLE:
                    measures[label].append(lexical(t,items[k]["output"]["feedback"]))
        new = variants["compact"]
        if new != old:
            require(level==2 and not row["x"]["compiled"] and 1 in tags, "Unexpected scope")
            counts["changed"] += 1
            counts["with_part"] += bool(part_at(code,row["x"]["raw"]["line"],row["x"]["kind"]))
        require(not leakage(new,level) and not audit(new,level,sorted(tags)), "Feedback audit failed")
        output.append(dict(sample_id=k,output=dict(taxonomy_error=names_y, feedback=new)))
    report = dict(n=len(output),level2=len(texts["v6"]),changes=dict(counts),variants={})
    for v,group in texts.items():
        report["variants"][v] = dict(mean_words=round(mean(len(t.split()) for t in group),3),
            repeated_line=sum(bool(re.search(r"dòng (\d+)\b.*dòng \1\b",t)) for t in group),
            lexical=round(mean(measures[v]),5) if measures[v] else None)
    if root==PUBLIC:
        report["sha256"] = save_candidate(DEST,output,set(items),3,{},names)
        require(report["sha256"]==V7_LOW_SHA,"Archived Task 3 V7 hash mismatch")
    return report


def main():
    real, synth, public = real_rows(SAMPLE,True), synthetic_rows(), real_rows(PUBLIC,False)
    # Keep both exercise types separate, fit labels on the other type and synthetic data only.
    held = {}
    for kind in sorted({r["x"]["kind"] for r in real}):
        train = [r for r in real if r["x"]["kind"]!=kind]
        test = [r for r in real if r["x"]["kind"]==kind]
        tags = as_sets(fuse(fit_predict(train+synth,test),rules_matrix(test),0.5,0.4))
        held.update({r["id"]:t for r,t in zip(test,tags)})
    labels = predict_public(dict(sample=real,synthetic=synth,public=public),0.5,0.4)[0]
    result = dict(sample=evaluate(SAMPLE,real,[held[r["id"]] for r in real]),
                  public=evaluate(PUBLIC,public,labels))
    write(OUT,result)
    print(result)


if __name__=="__main__":
    main()
