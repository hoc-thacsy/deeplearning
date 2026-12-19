"""Independent read-only audit of splits and course predictions. Export aggregates only."""
from collections import Counter
from hashlib import sha256
from statistics import median
from itertools import combinations
import re

from src.experiments.eda_v9 import constraint_audit
from src.experiments.evaluate_v5 import metrics
from src.experiments.task2_protocol import NEAR, grams, similarity
from src.experiments import task2_v12
from src.experiments.task3_v16a import QUOTE
from src.verify_submissions import current_files, CURRENT, check_bundle
from src.grading.evidence import features
from src.grading.feedback_audit import audit
from src.grading.guided_feedback import leakage
from src.grading.refined import write
from src.grading.task2_v5 import LABELS
from src.models.joint_llm import clean, csv_for, KINDS, PRIVATE
from src.paths import LEVELS_FILE, RELEASE, RUNS, SAMPLE
from src.probes.round13_multi import OUT as DIAGNOSTICS, key as csv_key
from src.quickcheck import audit_levels, grading, load, read, require, validate
from src.reproduce_best import feedback_level
from src.submission_archive import digest

ROOT = RUNS / "experiments"
OUT = ROOT / "course_audit/report_2021.json"
VERSIONS = {1: "task1_v15", 2: "task2_v13", 3: "task3_v15b"}
GCC11 = ROOT / "gcc11"


def ids_of(labels):
    return {1 + LABELS.index(x) for x in labels}


def check_export(value, forbidden):
    """Reject raw rows, identifiers, free text and any unplanned string payloads."""
    if isinstance(value, dict):
        for key, sub in value.items():
            require(key not in forbidden and key not in ("sample_id", "code_file", "feedback", "source"),
                    "Unredacted key")
            require(key in LABELS or key == "abs>=3" or re.fullmatch(r"[a-z0-9_]+|-\d+",str(key)),
                    "Unexpected aggregate key")
            check_export(sub,forbidden)
    else:
        require(value is None or type(value) in (int,float) or value in ("gcc11_replay","sample_file"),
                "Unredacted content")


def evidence_stamp(*datasets):
    """Recompute the input fingerprint from reproduce_best.preflight without modifying caches."""
    stamp = sha256()
    for exams, _, _, tables, files in datasets:
        for k, code in files.items():
            exam = exams[tables[0][k]["input"]["exam_id"]]
            stamp.update(sha256(repr((k,exam["exam_id"],code)).encode()).digest())
            if exam["exam_type"] == "multi_problem":
                stamp.update(sha256(csv_for(exam).read_bytes()).digest())
    return stamp.hexdigest()


def sensitivity(gold):
    """Drop one positive occurrence from perfect predictions. No test labels needed."""
    full = metrics(gold, gold)
    deltas = {}
    for i, label in enumerate(LABELS, 1):
        index = next((j for j, tags in enumerate(gold) if i in tags), None)
        if index is None:
            continue
        trial = list(gold)
        trial[index] = trial[index] - {i}
        m = metrics(gold, trial)
        deltas[label] = dict(macro=m["macro"], micro=m["micro"])
    return dict(support={name: row["support"] for name,row in full["per_label"].items()},
                total=sum(map(len, gold)), cardinality=Counter(map(len, gold)),
                perfect_macro=full["macro"], perfect_micro=full["micro"],
                perfect_minus_one=deltas)


def split_info(dataset):
    exams, _, space, (a,b,c), files = dataset
    require(space["taxonomy_error"] == LABELS, "Label order mismatch")
    kinds = {k:KINDS[r["input"]["exam_id"]] for k,r in a.items()}
    levels = {k:feedback_level(r["input"]["target_feedback_level"],space) for k,r in c.items()}
    nonempty = [text for text in files.values() if text.strip()]
    affected = {}
    for family in sorted(set(kinds.values())):
        group = {k:a[k] for k in a if kinds[k] == family}
        item = constraint_audit(exams, group)
        if item["ranges_without_operators"]:
            affected[family] = item
    result = dict(n=len(a), by_kind=Counter(kinds.values()), levels=Counter(levels.values()),
                  empty=len(a)-len(nonempty), comment_only=sum(not clean(text) for text in nonempty),
                  duplicate_nonempty_excess=len(nonempty)-len(set(nonempty)),
                  median_lines=median(len(text.splitlines()) for text in files.values()),
                  task1_missing={f:sum(not r["input"].get(f) for r in a.values())
                                 for f in ("compile_log","test_report")},
                  task2_missing={f:sum(not r["input"].get(f) for r in b.values())
                                 for f in ("compile_log","test_report")},
                  task3_labels_supplied=sum("taxonomy_error" in row["input"] for row in c.values()),
                  constraints=constraint_audit(exams, a), affected_kinds=affected)
    return result, kinds, levels


def overlap(train, test):
    """Screen only. Similar code can arise from a common exam template."""
    left = {k:grams(s) for k,s in train.items() if clean(s)}
    right = {k:grams(s) for k,s in test.items() if clean(s)}
    sims = {k:max((similarity(a,b) for b in right.values()),default=0.) for k,a in left.items()}
    exact = {clean(t) for t in test.values() if clean(t)}
    flagged = {k for k in left if clean(train[k]) in exact or sims[k]>=NEAR}
    return dict(exact_clean=sum(clean(train[k]) in exact for k in left),
                near_threshold=NEAR, flagged_sample_rows=len(flagged),
                max_cross_jaccard=round(max(sims.values(),default=0.),5),
                near_sample_pairs=sum(similarity(a,b)>=NEAR for a,b in combinations(left.values(),2))), flagged


def grade_stats(gold, pred, dims):
    require(len(gold) == len(pred) and len(gold)>0, "Wrong grade counts")
    y,p = [[r["total_score"] for r in rows] for rows in (gold,pred)]
    errors = [b-a for a,b in zip(y,p)]
    return dict(n=len(y), **grading(y,p), exact=errors.count(0),
                under=sum(e<0 for e in errors), over=sum(e>0 for e in errors),
                abs_sum=sum(map(abs,errors)), squared_sum=sum(e**2 for e in errors),
                error_histogram=Counter(errors),
                exact_dimensions={d:sum(g["rubric"][d] == q["rubric"][d] for g,q in zip(gold,pred))
                                  for d in dims})


def gate_stats(gold, pred, blocked):
    require(blocked <= gold.keys() and gold.keys() == pred.keys(), "Gate IDs differ")
    errors = [pred[k]["total_score"] - gold[k]["total_score"] for k in blocked]
    return dict(n=len(errors), above_one_gold=sum(gold[k]["total_score"]>1 for k in blocked),
                above_one_pred=sum(pred[k]["total_score"]>1 for k in blocked),
                pred_is_one=sum(pred[k]["total_score"]==1 for k in blocked),
                abs_sum=sum(map(abs,errors)), squared_sum=sum(e**2 for e in errors),
                abs_ge3=sum(abs(e)>=3 for e in errors))


def gates(files, kinds):
    traces = []
    report = {}
    for name, root in (("gcc11",GCC11), ("gcc15",RUNS)):
        states = {}
        for k,source in files.items():
            probe = read(root/"rl/tests"/(k+".json"))
            require(probe["kind"] == kinds[k], "Unexpected exercise in evidence")
            x = features(source,probe,[0]*7)
            if x["multi"]:
                states[k] = ("compile_failed" if not x["compiled"] else "blocked" if x["blocked"]
                             else "passed" if x["pass1"] else "unknown")
        report[name] = Counter(states.values())
        traces.append(states)
    a,b = traces
    report["different_status"] = sum(a[k]!=b[k] for k in a)
    return report, {k for k in a if a[k] == b[k] == "blocked"}


def csv_pattern(csv):
    """Two initial counts on each of three files. Check only count, name and order."""
    if not csv:
        return "unavailable"
    require(set(csv) == {"source","short","reverse"} and all(len(v)==2 for v in csv.values()),
            "Need three paired CSV diagnostics")
    if any(pair != csv["source"] for pair in csv.values()):
        return "mixed"
    a,b = csv["source"]
    if a == b == "ok":
        return "both_ok"
    if b == "ok":
        return "prefilled_only"
    if a == "ok":
        return "zero_only"
    if "unmeasured" in (a,b):
        return "unmeasured"
    if a in ("stof","stoi","stod","stol") and a == b:
        return "conversion"
    if a == "count" and b == "count":
        return "count"
    if a == "count" and b == "crash":
        return "count_crash"
    return "other_failures"


def csv_ablation(split, blocked, kinds):
    exams, _, _, (table,_,_), sources = split
    counts = Counter()
    for k in sorted(blocked):
        if kinds[k] == "tree":  # prob1 has no count argument here
            counts["no_count_parameter"] += 1
            continue
        exam = exams[table[k]["input"]["exam_id"]]
        tag = csv_key(kinds[k], sources[k], csv_for(exam))
        saved = read(DIAGNOSTICS/"diagnostics"/(tag+".json"))
        require(saved["key"] == tag, "Mismatched CSV input")
        counts[csv_pattern(saved.get("csv"))] += 1
    return dict(n=len(blocked), prefilled_only=counts["prefilled_only"], counts=counts)


def feedback_checks(rows, levels):
    def checks(keys):
        audit_hits = sum(bool(audit(rows[k]["feedback"],levels[k],sorted(ids_of(rows[k]["taxonomy_error"]))))
                         for k in keys)
        leak_hits = sum(bool(leakage(rows[k]["feedback"], levels[k])) for k in keys)
        return dict(n=len(keys), audit_flags=audit_hits, leakage_flags=leak_hits,
                    median_words=median(len(rows[k]["feedback"].split()) for k in keys))
    return {level:checks([k for k in levels if levels[k]==level]) for level in sorted(set(levels.values()))}


def predictions(task, split, ids, limits):
    if split == "public":
        file = current_files()[task - 1]
        require(CURRENT[task - 1][0].lower() == VERSIONS[task], "Unexpected release")
        require(digest(file) == CURRENT[task - 1][-1], "Prediction is not the frozen submission")
    elif task == 2:
        # Use the exact V13 rule, with no public annotations and no ground truth in its decisions.
        rows = task2_v12.sources(GCC11, "sample", {})
        task2_v12.proposals(rows)
        require(rows.keys() == ids, "Unexpected sample replay")
        return {k:dict(taxonomy_error=[LABELS[i-1] for i in sorted(r["V13"])]) for k,r in rows.items()}
    else:
        path = ROOT / VERSIONS[task]
        file = path / "sample.json"
        require(digest(file) == read(path/"report.json")["sample"]["sha256"], "Sample checksum failed")
    return validate(read(file), ids, task, limits, LABELS)


def label_comparison(second, third, kinds, levels, truth=None):
    """Compare unordered label sets. Only the labeled sample can tell which branch is right."""
    require(second.keys() == third.keys() == kinds.keys() == levels.keys(), "Mismatched split")
    a = {k:ids_of(row["taxonomy_error"]) for k,row in second.items()}
    b = {k:ids_of(row["taxonomy_error"]) for k,row in third.items()}
    def subset(keys):
        differing = [k for k in keys if a[k] != b[k]]
        result = dict(n=len(keys), different=len(differing),
                      only_task2_nonempty=sum(not b[k] for k in differing),
                      only_task3_nonempty=sum(not a[k] for k in differing),
                      both_nonempty=sum(bool(a[k] and b[k]) for k in differing))
        if truth is not None:
            result.update(task2_exact=sum(a[k]==truth[k] for k in differing),
                          task3_exact=sum(b[k]==truth[k] for k in differing),
                          neither_exact=sum(a[k]!=truth[k] and b[k]!=truth[k] for k in differing),
                          agree_but_wrong=sum(a[k]==b[k]!=truth[k] for k in keys))
        return result
    def groups(mapping):
        return {key:subset([k for k in a if mapping[k]==key]) for key in sorted(set(mapping.values()))}
    return dict(all=subset(list(a)), by_kind=groups(kinds), by_level=groups(levels),
                differences={label:sum((i in a[k]) != (i in b[k]) for k in a)
                             for i,label in enumerate(LABELS,1)})


def output_counts(rows):
    return dict(empty=sum(not r["taxonomy_error"] for r in rows.values()),
                total=sum(len(r["taxonomy_error"]) for r in rows.values()),
                labels=Counter(t for row in rows.values() for t in row["taxonomy_error"]))


def compact(m):
    return {k:v for k,v in m.items() if k!="per_label"}


def main():
    require(not PRIVATE, "The course audit only analyses the provided sample and public release")
    check_bundle()
    train, test = load(SAMPLE), load(RELEASE)
    sample, kinds, levels = split_info(train)
    public, pkinds, plevels = split_info(test)
    _, limits, _, (a,b,c), train_src = train
    _, other_limits, space, public_tables, test_src = test
    require(train_src.keys().isdisjoint(test_src) and limits == other_limits, "Split overlap or rubric mismatch")
    require(all("output" not in r for table in public_tables for r in table.values()), "Unexpected public labels")
    requests = audit_levels(read(LEVELS_FILE),public_tables[2],space["feedback_level"])
    require((sample["n"],public["n"],requests["requested"]) == (32,328,700), "Unexpected release")
    stamp = evidence_stamp(train,test)
    require(all((root/"evidence_inputs.sha256").read_text().strip() == stamp for root in (GCC11,RUNS)),
            "Evidence inputs differ from current sources")
    report = dict(sample=sample, public=public, requests=requests)
    report["overlap"], flagged = overlap(train_src,test_src)
    public["unseen_kind"] = sum(n for k,n in public["by_kind"].items() if k not in sample["by_kind"])
    sample["p1"], blocked = gates(train_src,kinds)
    public["p1"], public_blocked = gates(test_src,pkinds)
    sample["blocked_csv"] = csv_ablation(train, blocked, kinds)
    public["blocked_csv"] = csv_ablation(test, public_blocked, pkinds)
    for task,table in enumerate((a,b),1):
        validate([{"sample_id":k,"output":r["output"]} for k,r in table.items()],set(a),task,limits,LABELS)
    grades = {k:r["output"] for k,r in a.items()}
    truth = {k:ids_of(r["output"]["taxonomy_error"]) for k,r in b.items()}
    sample["sensitivity"] = sensitivity(list(truth.values()))
    sample["third_matches_second"] = sum("taxonomy_error" in c[k]["input"] and
        set(c[k]["input"]["taxonomy_error"]) == set(b[k]["output"]["taxonomy_error"]) for k in a)
    sample["scores"] = Counter(v["total_score"] for v in grades.values())
    failed = [v for v in grades.values() if not v["rubric"]["compilable"]]
    sample["cross_checks"] = dict(zero_compilable=len(failed),
        zero_compilable_quality_only=sum(r["total_score"]==r["rubric"]["code_quality"]==1 for r in failed),
        full_score_with_style=sum(grades[k]["total_score"]==10 and 10 in truth[k] for k in a))
    p1,p2,p3 = [predictions(t,"sample",set(a),limits) for t in VERSIONS]
    q1,q2,q3 = [predictions(t,"public",set(test_src),limits) for t in VERSIONS]
    public["prediction_rows"] = {task:len(table) for task,table in zip(VERSIONS.values(),(q1,q2,q3))}
    public["label_disagreements_t2_t3"] = sum(set(q2[k]["taxonomy_error"])!=set(q3[k]["taxonomy_error"]) for k in q2)
    public["label_comparison"] = label_comparison(q2,q3,pkinds,plevels)
    sample["label_comparison"] = label_comparison(p2,p3,kinds,levels,truth)
    public["task2_output"] = output_counts(q2)
    public["task3_output"] = output_counts(q3)
    public["blocked_above_one"] = sum(q1[k]["total_score"] > 1 for k in public_blocked)
    public["level2_gcc_quotes"] = Counter(pkinds[k] for k in q3
                                          if plevels[k] == 2 and QUOTE.search(q3[k]["feedback"]))
    public["level_by_kind"] = {kind:Counter(plevels[k] for k in pkinds if pkinds[k]==kind)
                               for kind in sorted(set(pkinds.values()))}
    sample["feedback_checks"] = feedback_checks(p3,levels)
    public["feedback_checks"] = feedback_checks(q3,plevels)
    sample["blocked_errors"] = gate_stats(grades,p1,blocked)
    sample["task2_source"] = "gcc11_replay"
    sample["evaluation"] = {}
    groups = dict(all=list(a), without_near=[k for k in a if k not in flagged])
    for kind in sorted(set(kinds.values())):
        groups[kind] = [k for k in a if kinds[k]==kind]
    for name, ids in groups.items():
        m = {VERSIONS[1]:grade_stats([grades[k] for k in ids],[p1[k] for k in ids],limits)}
        for task, table in ((2,p2),(3,p3)):
            scores = metrics([truth[k] for k in ids],[ids_of(table[k]["taxonomy_error"]) for k in ids])
            if name=="all":
                reference = read(task2_v12.REPORT if task == 2 else ROOT/VERSIONS[task]/"report.json")
                target = (reference["gcc11_cache"]["sample"]["scores"]["V13"] if task==2
                          else reference["sample"]["v15b"])
                require(all(scores[key]==target[key] for key in ("macro","micro")), "Label metrics differ")
            m[VERSIONS[task]] = scores if name=="all" else compact(scores)
        sample["evaluation"][name] = m
    check_export(report, set(train_src) | set(test_src))
    write(OUT, report)
    print("Saved aggregates", OUT.name, sample["n"], public["n"], requests["requested"])


if __name__ == "__main__":
    main()
