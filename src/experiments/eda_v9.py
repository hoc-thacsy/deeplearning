"""Offline diagnostic only. Aggregates never feed the grader or classifier."""
from collections import Counter
from hashlib import sha256
import re
from statistics import median

from src.paths import LEVELS_FILE, RUNS
from src.grading.improve_task13 import grade, load_rows
from src.models.joint_llm import KINDS, WORK, clean, make_prompt
from src.quickcheck import load, read, require, grading, validate, audit_levels
from src.grading.refined import PUBLIC, SAMPLE, write
from src.models.run_bandit import f1
from src.grading.task2_v7 import variants


def constraint_audit(exams, rows):
    # Detect only a plain numeric bound, variable and bound separated by blanks.
    number = r"-?\d+(?:\^\d+)?"
    broken = re.compile(rf"\$[ \t]*{number}[ \t]+[a-zA-Z]\w*[ \t]+{number}[ \t]*\$")
    counts = Counter(r["input"]["exam_id"] for r in rows.values())
    missing = Counter()
    explicit = 0
    for exam_id in counts:
        statement = exams[exam_id]["statement"]
        matches = broken.findall(statement)
        if matches:
            missing[exam_id] = len(matches)
        if re.search(r"1\s*<=\s*n\s*<=\s*10\^9\b", statement):
            explicit += counts[exam_id]
    return dict(exams=len(counts), affected_exams=len(missing),
                ranges_without_operators=sum(missing.values()),
                affected_programs=sum(counts[k] for k in missing),
                explicit_armstrong_bounds=explicit)


def analyze(root):
    exams, limits, space, tables, sources = load(root)
    a,b,c = tables
    names = space["taxonomy_error"]
    kinds = {k:KINDS[r["input"]["exam_id"]] for k,r in a.items()}
    digests = Counter(sha256(src.encode()).hexdigest() for src in sources.values() if src.strip())
    empty = sum(not src.strip() for src in sources.values())
    info = dict(n=len(a), by_type=Counter(kinds.values()), empty=empty,
                comment_only=sum(bool(s.strip()) and not clean(s) for s in sources.values()),
                nonempty_duplicates=sum(v-1 for v in digests.values()),
                median_lines=median(len(s.splitlines()) for s in sources.values()),
                missing={key:sum(not r["input"].get(key) for r in b.values())
                         for key in ("compile_log","test_report")},
                level=Counter(int(r["input"]["target_feedback_level"][6]) for r in c.values()),
                third_input_with_labels=sum("taxonomy_error" in r["input"] for r in c.values()))
    info["constraints"] = constraint_audit(exams,a)
    model = Counter()
    for k,code in sources.items():
        record = read(WORK/"llm"/(k+".json"))
        prompt = make_prompt(exams[a[k]["input"]["exam_id"]],code)
        require(sha256((record["digest"]+prompt).encode()).hexdigest()==record["key"], "Stale LLM")
        model[record["digest"]] += 1
    info["prompt_model"] = model
    if root == PUBLIC:
        info["levels_file"] = audit_levels(read(LEVELS_FILE),
                                           c, space["feedback_level"])
    else:
        for t, table in enumerate((a,b),1):
            validate([dict(sample_id=k, output=r["output"]) for k,r in table.items()], set(a),t,limits,names)
        info["third_matches_second"] = sum(set(c[k]["input"]["taxonomy_error"]) ==
                                           set(b[k]["output"]["taxonomy_error"]) for k in b)
        info["scores"] = Counter(r["output"]["total_score"] for r in a.values())
        info["cardinality"] = Counter(len(r["output"]["taxonomy_error"]) for r in b.values())
        rows, _, retries = load_rows(root)
        gold = {k:{names.index(v)+1 for v in b[k]["output"]["taxonomy_error"]} for k in b}
        pred = {k:variants(r["x"],r["detail"],r["v3"])["v7"] for k,r in rows.items()}
        info["support"] = {name:sum(i in tags for tags in gold.values()) for i,name in enumerate(names,1)}
        info["perfect_prediction"] = f1(list(gold.values()),list(gold.values()))
        info["perfect_minus_one"] = {}
        for i,name in enumerate(names,1):
            key = next((k for k,y in gold.items() if i in y),None)
            if key is not None:
                changed = [y-{i} if k==key else y for k,y in gold.items()]
                info["perfect_minus_one"][name] = f1(list(gold.values()),changed)
        points = {k:grade(r,retries.get(k,{}))[0] for k,r in rows.items()}
        breakdown = {}
        for group in ["all", *sorted(set(kinds.values()))]:
            ids = [k for k in a if group=="all" or kinds[k]==group]
            actual = [a[k]["output"]["total_score"] for k in ids]
            llm = [rows[k]["x"]["model"] for k in ids]
            blocked = [k for k in ids if rows[k]["x"]["blocked"]]
            breakdown[group] = dict(n=len(ids), blocked=len(blocked),
                blocked_gold_above_one=sum(a[k]["output"]["total_score"]>1 for k in blocked),
                raw_prompt=grading(actual,[sum(y[:6]) for y in llm]),
                task1=grading(actual,[sum(points[k]) for k in ids]),
                task2=f1([gold[k] for k in ids],[pred[k] for k in ids]),
                task2_exact=sum(gold[k]==pred[k] for k in ids),
                task2_fp=sum(len(pred[k]-gold[k]) for k in ids),
                task2_fn=sum(len(gold[k]-pred[k]) for k in ids),
                task2_fp_by_label=Counter(names[i-1] for k in ids for i in pred[k]-gold[k]),
                task2_fn_by_label=Counter(names[i-1] for k in ids for i in gold[k]-pred[k]))
        info["breakdown"] = breakdown
    return info,set(digests)


def main():
    sample,s = analyze(SAMPLE)
    public,p = analyze(PUBLIC)
    result = dict(sample=sample, public=public, overlapping_nonempty=len(s&p),
                  public_unseen_type=sum(n for t,n in public["by_type"].items() if t not in sample["by_type"]))
    write(RUNS / "v9/eda.json", result)
    print(result)


if __name__ == "__main__":
    main()
