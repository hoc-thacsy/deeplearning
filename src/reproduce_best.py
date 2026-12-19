"""Recompute all three submissions directly from evidence, without saved predictions."""
import argparse
from hashlib import sha256
import re

from src.paths import LEVELS_FILE
from src.grading.feedback_audit import audit
from src.grading.guided_feedback import leakage
from src.grading.improve_task13 import grade, load_rows, DIMS
from src.models.joint_llm import WORK, PRIVATE, RUN, PINNED, KINDS, make_prompt, csv_for
from src.quickcheck import audit_levels, load, read, require, validate
from src.grading.refined import PUBLIC, SAMPLE, write
from src.models.review_failures import review
from src.submission_archive import EXPECTED, digest
from src.grading.task2_v5 import real_rows, synthetic_rows, predict_public
from src.grading.task2_v7 import variants
from src.tasks.task3_v6 import render


def feedback_level(value, space):
    match = re.match(r"Level ([123])\b", value)
    require(match and value in {v["level"] for v in space["feedback_level"]},
            "No validated template for this level")
    return int(match[1])


def preflight(cached):
    require((PUBLIC/"exams.json").is_file(), f"Missing release under {PUBLIC}")
    seen = set()
    inputs = sha256()
    for root in (SAMPLE,PUBLIC):
        exams, limits, space, tables, files = load(root)
        require(not seen.intersection(files), "Sample and test IDs collide")
        seen.update(files)
        for k,src in files.items():
            require(re.fullmatch(r"[\w.-]+", k) and k not in (".",".."), "Invalid ID")
            exam = exams[tables[0][k]["input"]["exam_id"]]
            inputs.update(sha256(repr((k,exam["exam_id"],src)).encode()).digest())
            require(exam["exam_id"] in KINDS, "Unsupported exam. Check its specification before inference.")
            if exam["exam_type"]=="multi_problem":
                require(csv_for(exam).is_file(), "Missing CSV")
                inputs.update(sha256(csv_for(exam).read_bytes()).digest())
            if cached:
                record = read(WORK/"llm"/(k+".json"))
                expected = sha256((PINNED + make_prompt(exam, src)).encode()).hexdigest()
                require(record["digest"]==PINNED and record["key"]==expected, "Stale LLM response")
        require(list(limits)==list(DIMS), "Unsupported rubric")
        if root == SAMPLE:
            reference = (limits, space["taxonomy_error"])
        else:
            require(reference == (limits, space["taxonomy_error"]), "Test and sample label definitions differ")
            for row in tables[2].values():
                feedback_level(row["input"]["target_feedback_level"], space)
    stamp = RUN / "evidence_inputs.sha256"
    if stamp.exists():
        require(stamp.read_text().strip()==inputs.hexdigest(), "Inputs changed. Use a fresh cache.")
    elif not cached:
        stamp.parent.mkdir(parents=True,exist_ok=True)
        stamp.write_text(inputs.hexdigest(),encoding="ascii")
    if not PRIVATE:
        audit_levels(read(LEVELS_FILE),tables[2],space["feedback_level"])
    if cached:
        review(cache_only=True)
    return limits,space,tables


def score_first_two(rows,retries,names):
    first, second = [], []
    for k,r in rows.items():
        pts = grade(r,retries.get(k,{}))[0]
        require(not r["x"]["blocked"] or sum(pts)<=1, "Prerequisite failed")
        first.append(dict(sample_id=k,output=dict(rubric=dict(zip(DIMS,pts)),total_score=sum(pts))))
        tags = variants(r["x"],r["detail"],r["v3"])["v7"]
        second.append(dict(sample_id=k,output=dict(taxonomy_error=[names[i-1] for i in sorted(tags)])))
    return first, second


def score_third(tables, space, names):
    # Only Task 3 uses requested levels and the Task 3-specific label model.
    data = dict(sample=real_rows(SAMPLE,True), synthetic=synthetic_rows(), public=real_rows(PUBLIC,False))
    tags = predict_public(data,0.5,0.4)[0]
    third = []
    for r,y in zip(data["public"],tags):
        k = r["id"]
        level = feedback_level(tables[2][k]["input"]["target_feedback_level"], space)
        y = set(y)-{7}
        text = render(r,y,level)[1]
        require(not audit(text,level,sorted(y)) and not leakage(text,level), "Feedback audit failed")
        third.append(dict(sample_id=k,output=dict(taxonomy_error=[names[i-1] for i in sorted(y)],feedback=text)))
    return third


def run():
    limits, space, tables = preflight(True)
    rows,names,retries = load_rows(PUBLIC)
    first, second = score_first_two(rows,retries,names)
    third = score_third(tables, space, names)
    folder = RUN / ("submission" if PRIVATE else "reproduced")
    for task,items in enumerate((first,second,third),1):
        validate(items,set(tables[task-1]),task,limits,names)
    for task,items in enumerate((first,second,third),1):
        path = folder / f"task{task}/predictions.json"
        if path.exists():
            require(read(path)==items, f"Refusing to replace a different output at {path}")
        else:
            write(path,items)
        print(path, len(items),digest(path))
        if not PRIVATE:
            require(digest(path)==EXPECTED[task-1], "Recomputed file differs from scored release")


def best_public():
    """Replay all three scored versions from the transferred evidence cache."""
    from src.tasks import task1_v4, task2_v9
    from src.verify_submissions import restore_v6, verify

    require(not PRIVATE, "Public replay requires COURSE_PRIVATE=0")
    run()
    task2_v9.main()
    task1_v4.main()
    restore_v6()
    verify()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check-input", action="store_true", help="Check the input files and record their digest")
    mode.add_argument("--best-public", action="store_true", help="Replay and verify V4/V9/V6 using results/runs")
    args = parser.parse_args()
    try:
        if args.check_input:
            preflight(False)
        elif args.best_public:
            best_public()
        else:
            run()
    except (OSError, ValueError) as error:
        raise SystemExit(str(error)) from error
