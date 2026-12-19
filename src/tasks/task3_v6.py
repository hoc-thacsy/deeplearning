"""Task 3 v6. Preserve v4 labels and diagnostic sentences, focus Level 3 on one hint."""
from collections import Counter
from hashlib import sha256

from src.paths import LEVELS_FILE, RUNS
from src.grading.feedback_audit import audit
from src.grading.guided_feedback import leakage, single
from src.grading.improve_task13 import tags_for
from src.quickcheck import audit_levels, read, require, validate
from src.grading.refined import PUBLIC, SAMPLE, infer, write
from src.models.run_bandit import lexical
from src.grading.task2_v7 import EXPERIMENTS, REPORTS, save_candidate
from src.grading.task3_v4 import feedback_v4
from src.grading.v4 import LABEL_SENTENCE


def one_hint(text, primary, level):
    if level != 3 or not primary or not text.startswith(primary) or text.count("Em thử") < 2:
        return text
    diagnosis, sep, hint = primary.partition(" Em thử ")
    if not sep:
        return text
    more = text[len(primary):]
    for _, generic_hint in LABEL_SENTENCE.values():
        more = more.replace(" " + generic_hint, "")
    return diagnosis + more + sep + hint


def render(r, tags, level):
    old = feedback_v4(r["x"], tags, r["detail"], level)
    if level != 3 or old.count("Em thử") < 2 or r["x"]["multi"] or not r["x"]["compiled"]:
        return old, old
    primary = single(r["x"], tags, r["detail"], 3)
    new = one_hint(old, primary, level)
    return old, new


def evaluate(root):
    rows, names = infer(root)
    data = read(root / "task3_feedback.json")
    items = {r["sample_id"]:r for r in data["samples"]}
    require(len(items) == len(data["samples"]) and items.keys() == rows.keys(), "Task 3 IDs")
    if root == PUBLIC:
        requests = read(LEVELS_FILE)
        audit_levels(requests, items, read(root / "label_space.json")["feedback_level"])
        path = RUNS / "v5/task3/predictions.json"
        require(sha256(path.read_bytes()).hexdigest() == read(RUNS / "v5/public_summary.json")["stats"]["sha256_task3"],
                "Expected original Task 3 V4")
        saved = validate(read(path), set(items), 3, {}, names)
    output, changed, levels = [], Counter(), Counter()
    words, repeated, overlap = [0,0], [0,0], [0,0]
    for k, item in items.items():
        level = int(item["input"]["target_feedback_level"][6])
        levels[level] += 1
        if root == PUBLIC:
            labels = saved[k]["taxonomy_error"]
            tags = {names.index(t)+1 for t in labels}
        else:
            tags = tags_for(rows[k])
            labels = [names[i-1] for i in sorted(tags)]
        before, after = render(rows[k], tags, level)
        if root == PUBLIC:
            require(saved[k]["feedback"] == before, "V4 text mismatch")
        if after != before:
            require(level == 3 and after.count("Em thử") == 1, "Unexpected edit")
            changed[level] += 1
        if level == 3:
            for i, t in enumerate((before, after)):
                words[i] += len(t.split())
                repeated[i] += t.count("Em thử") > 1
                if root == SAMPLE:
                    overlap[i] += lexical(item["output"]["feedback"], t)
        require(not audit(after, level, sorted(tags)) and not leakage(after, level), "Feedback audit " + k)
        output.append(dict(sample_id=k, output=dict(taxonomy_error=labels, feedback=after)))
    report = dict(levels=levels, changed=changed, repeated_hints=repeated,
                  words_level3=[round(n / levels[3], 2) for n in words])
    if root == PUBLIC:
        report["sha256"] = save_candidate(EXPERIMENTS / "Task3_V6/predictions.json", output, set(items), 3, {}, names)
    else:
        report["level3_word_overlap_same_rule_labels"] = [round(t / levels[3], 5) for t in overlap]
    return report


if __name__ == "__main__":
    report = dict(sample=evaluate(SAMPLE), public=evaluate(PUBLIC))
    write(REPORTS / "task3_v6.json", report)
    print(report)
