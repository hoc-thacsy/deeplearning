"""Task 3 only. Compare tag pruning on labelled samples before producing any trial."""
from collections import Counter
from src.paths import RUNS, RELEASE, SAMPLE, RESULTS_DIR
from src.grading.feedback_audit import audit
from src.grading.guided_feedback import leakage
from src.grading.refined import write
from src.quickcheck import read, validate, require
from src.experiments.task3_v18 import inputs
from src.experiments.compare_claude import per_example_f1, GCC11, PRIVATE
from src.probes.synthetic_data_generator import NAMES, LOGIC
from src.replay_hybrid import scored_file, check
from src.submission_archive import digest

OUT = RUNS / "experiments/task3_hybrid2"
from src.replay_hybrid import LATEST as BEST, LATEST_SHA as SHA, LATEST_SCORE as SCORE
VARIANTS = ("base", "logic", "single", "subset", "replace")


def ids(row):
    return {NAMES.index(t)+1 for t in row["taxonomy_error"]}


def choose(row, level, proposal, version):
    """Preserve diagnosis if the other branch abstains or the text contradicts the result."""
    old = ids(row)
    if version == "base" or not proposal or not old or old == proposal:
        return row
    if version != "replace" and not proposal < old:
        return row
    if version == "logic" and old-proposal != {LOGIC}:
        return row
    if version == "single" and len(old-proposal) != 1:
        return row
    if audit(row["feedback"], level, sorted(proposal)) or leakage(row["feedback"], level):
        return row
    return dict(row, taxonomy_error=[NAMES[i-1] for i in sorted(proposal)])


def evaluate(base, levels, proposals, gold, groups):
    require(base.keys() == levels.keys() == proposals.keys() == gold.keys() == groups.keys(), "Bad IDs")
    summary = {}
    for version in VARIANTS:
        pred = {k:ids(choose(row, levels[k], proposals[k], version)) for k,row in base.items()}
        score = {k:per_example_f1(gold[k], p) for k,p in pred.items()}
        delta = {k:val-per_example_f1(gold[k], ids(base[k])) for k,val in score.items()}
        summary[version] = dict(f1=round(sum(score.values())/len(score),5),
            exact=sum(p == gold[k] for k,p in pred.items()),
            changes=sum(p != ids(base[k]) for k,p in pred.items()),
            wins=sum(d>0 for d in delta.values()), losses=sum(d<0 for d in delta.values()),
            by_kind={kind:round(sum(delta[k] for k in delta if groups[k]==kind) /
                                 list(groups.values()).count(kind),5) for kind in sorted(set(groups.values()))})
    return summary


def experiment():
    from src.experiments import task2_v12 as v
    require(not PRIVATE, "Public trial only")
    check()
    _, levels, _ = inputs(SAMPLE)
    sample = validate(read(RUNS/"experiments/task3_v16a/sample.json"), set(levels), 3, {}, NAMES)
    report = {}
    # V18b retained all V16a tags and changed wording for Level 2. Sample uses V16a text.
    for name, root in (("gcc11", GCC11), ("gcc15", RUNS)):
        rows = v.sources(root, "sample", v.base_rows())
        v.proposals(rows)
        require(not any(r["kind"]=="uniq" for r in rows.values()), "Apply Hybrid filter for new kinds")
        report[name] = evaluate(sample, levels, {k:r["V13"] for k,r in rows.items()},
                                {k:r["gold"] for k,r in rows.items()}, {k:r["kind"] for k,r in rows.items()})
        print(name, report[name], flush=True)
    _, levels, _ = inputs(RELEASE)
    t2, t3 = [validate(read(scored_file(t)), set(levels), t, {}, NAMES) for t in (2,3)]
    report["public"] = {}
    for vname in VARIANTS:
        new = {k:choose(row, levels[k], ids(t2[k]), vname) for k,row in t3.items()}
        changed = [k for k in new if new[k] != t3[k]]
        report["public"][vname] = dict(rows=len(changed), levels=Counter(levels[k] for k in changed),
            removed=Counter(i for k in changed for i in ids(t3[k])-ids(new[k])),
            added=Counter(i for k in changed for i in ids(new[k])-ids(t3[k])))
        if vname == "logic" and all(report[cc][vname]["wins"] > 0 and not report[cc][vname]["losses"]
                                     for cc in ("gcc11", "gcc15")):
            require(changed and all(new[k]["feedback"] == t3[k]["feedback"]
                                   and ids(t3[k])-ids(new[k]) == {LOGIC}
                                   and ids(t2[k]) == ids(new[k]) for k in changed), "Unexpected edits")
            records = [dict(sample_id=k, output=r) for k,r in new.items()]
            validate(records,set(t3),3,{},NAMES)
            path = OUT/"predictions.json"
            if not path.exists():
                write(path, records, prediction=True)
            require(read(path)==records, "Trial differs, do not overwrite it")
            require(digest(path) == SHA, "Scored Hybrid 2 mismatch")
            report["public"][vname].update(sha256=SHA,public_score=SCORE)
    write(OUT/"report.json",report)
    print(report["public"])


if __name__ == "__main__":
    experiment()
