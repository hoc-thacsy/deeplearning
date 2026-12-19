"""Blind V12 versus V13 text audit. Report both orderings and separate label-only edits."""
import argparse
from collections import Counter
from unittest.mock import patch

from src.experiments import feedback_pairs as pairs
from src.experiments.review_round13 import observations, SPEC, source_rows, GCC11
from src.paths import RELEASE, RUNS
from src.quickcheck import load, read, require, validate
from src.reproduce_best import feedback_level
from src.submission_archive import digest
from src.verify_submissions import BASE_1140, files_1140, CURRENT, current_files

OUT = RUNS / "experiments/round14"
MODEL_HASH = "845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e"


def prepare(trial, latest=False):
    prev = (current_files() if latest else files_1140())[2]
    require(digest(prev) == (CURRENT if latest else BASE_1140)[2][3], "Wrong comparison")
    exams, _, space, tables, files = load(RELEASE)
    old, new = [validate(read(p), set(files), 3, {}, space["taxonomy_error"]) for p in (prev,trial)]
    inputs = list(pairs.controls())
    skipped = Counter()
    for row in source_rows(GCC11)[2]:
        k = row["id"]
        if new[k] == old[k]:
            continue
        inp = tables[2][k]["input"]
        level = feedback_level(inp["target_feedback_level"],space)
        texts = [r[k]["feedback"] for r in (old,new)]
        if texts[0] == texts[1]:
            skipped["labels_only"] += 1
            continue
        if level == 1:
            skipped["level_1"] += 1
            continue
        obs = observations(row,files[k],exams[inp["exam_id"]])
        x = row["x"]
        if not x["compiled"]:
            obs.update(compiler_error=x["raw"].get("err","").split("; did you mean")[0][:150],
                       line=x["raw"].get("line"))
        if x["multi"]:
            obs.update(parts=x["parts"])
        context = dict(level=level, problem=SPEC[row["kind"]], observation=obs)
        inputs.append(dict(context=context, texts=texts, control=None))
    require(len(inputs) > 3, "Missing changed texts")
    return dict(pairs=inputs, digest=MODEL_HASH), dict(previous=digest(prev), candidate=digest(trial),
                                                       excluded=skipped)


def main(port,draft,latest=False):
    trial = (OUT/"draft" if draft else OUT.parent/"task3_v13")/"predictions.json"
    if latest:
        require(not draft, "V14 has no draft comparison")
        trial = OUT.parent/"task3_v14/predictions.json"
    data, manifest = prepare(trial, latest)
    prompt = pairs.SYSTEM.replace("Hai phản hồi A và B có cùng nhãn dự đoán.",
                                  "Chỉ so sánh lời nhận xét A và B, không đánh giá nhãn.")
    for teaching in ([False] if draft else [False,True]):
        out = (OUT.with_name("round15") if latest else OUT)/("draft_review" if draft else "teaching" if teaching else "review")
        out.mkdir(exist_ok=True, parents=True)
        with patch.object(pairs, "SYSTEM", prompt):
            pairs.evaluate(port,dict(data,teaching=teaching),out)
        pairs.save(out/"comparison.json",dict(manifest,teaching=teaching))
        print(out.name, read(out/"metrics.json"), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=11583)
    parser.add_argument("--draft", action="store_true")
    parser.add_argument("--v14",action="store_true",help="Compare V13 and V14")
    args = parser.parse_args()
    main(args.port,args.draft,args.v14)
