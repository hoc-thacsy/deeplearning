"""Build offline trials for 20 December, or verify the three archived files with Python alone."""

import argparse
from collections import Counter
from zipfile import ZipFile

from src.paths import RUNS, RESULTS_DIR, SAMPLE, RELEASE, LEVELS_FILE
from src.quickcheck import read, require, validate
from src.submission_archive import digest
from src.verify_submissions import CURRENT, check_bundle, current_files

OUT = RUNS / "experiments/round20"
REPORT = OUT / "report.json"
TRIAL = RESULTS_DIR / "NOP_BAI/02_THU_NGHIEM"
BUNDLE = TRIAL / "V16_V14_V17.zip"
VERSIONS = ("Task1_V16", "Task2_V14", "Task3_V17")
FILES = tuple(TRIAL / name / "predictions.json" for name in VERSIONS)


def rubric(row, runs, votes):
    """Two independent input panels must support the same one-point edit."""
    x, t = row["x"], row["v5"]
    if (
        x["multi"]
        or not x["compiled"]
        or x["hard"]
        or x["pow"]
        or x["counts"]["time"]
        or len(runs) != 2
        or not votes
    ):
        return None
    logic = min(v[1] for v in votes)

    def decide(test):
        obs = Counter(sum(test.values(), []))
        if x["kind"] == "name":
            if obs["crash"] or x["counts"]["crash"]:
                return None
            if t[2] == 2 and t[1] and set(obs) <= {"prefix", "ok"} and obs["ok"] >= 20 and logic >= 2:
                return "mostly_minimal", {2: 3}
            if t[2] == 1 and t[1] and set(obs) <= {"prefix", "ok"} and obs["ok"] >= 4:
                return "valid_prefix", {2: 2}
            if t[2] == 1 and logic >= 2 and obs["prefix"] + obs["left"] + obs["right"] + obs["ok"] >= 8:
                return "partial_prefix", {2: 2}
            if not t[2] and logic >= 1 and obs["ok"] + obs["prefix"] + obs["right"] >= 5:
                return "some_components", {2: 1}
            if t[2] == 2 and not t[3] and obs["prompt"] >= 6 and logic >= 2 and min(v[2] for v in votes):
                return "answer_after_prompt", {3: 1}
        if x["kind"] == "uniq":
            normal = test["ordinary"]
            boundary = test["boundary"]
            large = test["large"]
            if t[3] == 2 and normal == ["ok"] * 5 and large == ["ok"] * 5 and boundary.count("ok") < 9:
                return "boundary_miss", {3: 1}
            if not t[2] and logic and (obs["missing_count"] >= 3 or obs["prompt"] + obs["compact"] >= 2):
                return "values_without_layout", {2: 1}
            if (
                not t[4]
                and set(large) <= {"ok", "wrong", "compact", "prompt", "bad_count"}
                and not obs["crash"]
                and not obs["empty"]
                and obs["prompt"] >= 1
                and x["loop"]
            ):
                return "completed_large", {4: 1}
            if t[2] == 1 and t[1] and obs["ok"] >= 2 and logic >= 2:
                return "partial_array", {2: 2}
        return None

    a, b = map(decide, runs)
    return a if a == b else None


def grade(root, samples, base, panels):
    from src.experiments.task1_v6 import GCC11, load_evidence, metrics
    from src.experiments.task1_v8 import apply
    from src.experiments.round17_judge import score
    from src.experiments.task1_v15_bounds import check_margin, F
    from src.probes import robust20

    evidence = [load_evidence(cc, root, samples, base) for cc in (GCC11, RUNS)]
    votes = score(root)
    out = base.copy()
    rules = Counter()
    multi = 0
    for k, old in base.items():
        if evidence[0][k]["x"]["multi"]:
            multi += 1
            if not all(e[k]["x"]["pass1"] for e in evidence):
                require(old["total_score"] <= 1, "Check P1")
            continue
        a, b = [rubric(e[k], panels.get(k, []), votes.get(k)) for e in evidence]
        if a and a == b:
            out[k] = apply(old, a)
            require(abs(out[k]["total_score"] - old["total_score"]) == 1, "One point only")
            rules[a[0]] += 1
    stats = dict(
        by_rule=rules,
        unchanged_multi=multi,
        program_rows=len(panels),
        stable_rows=sum(map(bool, panels.values())),
    )
    if root == SAMPLE:
        stats.update(before=metrics(samples, base), after=metrics(samples, out))
    else:
        before, after = [[pred[k]["total_score"] for k in base] for pred in (base, out)]
        # Upper/lower bounds from the V15 aggregate only. Do not use them to edit any prediction.
        bounds = {}
        for sign, target, weights in ((1, "0.93034", (0, 101289, 13214)), (-1, "0.90935", (99304, 0, 8255))):
            margin = check_margin([before, after], [(F("0.9180"), F("0.8323"))], sign, F(target), [weights])
            require(margin < 0, "Unverified aggregate interval")
            bounds["upper" if sign == 1 else "lower"] = target
        # Re-run the same families with fresh parameters after freezing decisions.
        confirmed = 0
        for job in robust20.jobs(root):
            k = job[0]
            if out[k] == base[k]:
                continue
            other = robust20.collect(job, repeat=True)
            confirmed += int(all(apply(base[k], rubric(e[k], other, votes[k])) == out[k] for e in evidence))
        stats.update(
            replicated=confirmed,
            conditional_qwk_bounds=bounds,
            delta=Counter(y - x for x, y in zip(before, after) if x != y),
        )
    return out, stats


def loop_rules(rows):
    from src.probes import digit_loop
    from src.probes.synthetic_data_generator import LOOP
    from src.experiments.task2_v12 import proposals

    proposed = proposals(rows)
    tests = []
    for k, row in rows.items():
        old = row["V13"]
        # Ablate a separate bound error on strings. Never import the V12 array label.
        row["terminator_only"] = old | {LOOP} if ("V12", k) in proposed else old
        row["V14"] = old
        p = row["probe"]
        if p["kind"] != "arm" or LOOP in old or not p["compile"] or not digit_loop.variant(row["src"]):
            continue
        result = digit_loop.collect(row["src"])
        tests.append(result)
        if result["pass_test"]:
            row["V14"] = old | {LOOP}
    return tests


def diagnose(split, base=None):
    from src.experiments import task2_v12
    from src.experiments.task1_v6 import GCC11
    from src.experiments.evaluate_v5 import metrics
    from src.experiments.course_audit import ids_of
    from src.probes.synthetic_data_generator import LOOP, NAMES

    report = {}
    consensus = None
    # The scored sample baseline uses GCC 11. Compare only incremental edits across caches.
    for cc, branch in ((RUNS, "gcc15_cache"), (GCC11, "gcc11_cache")):
        rows = task2_v12.sources(cc, split, task2_v12.base_rows())
        report[branch] = dict(controls_checked=loop_rules(rows), n=len(rows))
        for name in ("V13", "terminator_only", "V14"):
            values = list(rows.values())
            summary = dict(added=sum(r[name] != r["V13"] for r in values))
            if split != "public":
                m = metrics([r["gold"] for r in values], [r[name] for r in values])
                summary.update({a: m[a] for a in ("macro", "micro", "exact", "sample_f1")})
            report[branch][name] = summary
        changes = {k for k, r in rows.items() if r["V13"] != r["V14"]}
        require(consensus is None or consensus == changes, "Cache disagreement")
        consensus = changes
    if base is None:
        return report
    require(
        rows.keys() == base.keys()
        and all(ids_of(base[k]["taxonomy_error"]) == v["V13"] for k, v in rows.items()),
        "V13 changed",
    )
    out = base.copy()
    for k in consensus:
        out[k] = dict(taxonomy_error=[NAMES[i - 1] for i in sorted(rows[k]["V14"])])
    counts = sum(LOOP in r["V13"] for r in rows.values())
    if consensus:
        loss = task2_v12.loss_bound(counts, len(consensus))
        report.update(previous_loop_count=counts, conditional_loss_bound=str(loss))
    return out, report


def revise(old, level, observations, runs):
    """Remove unsupported diagnoses. Keep independently observed defects if needed by a label."""
    from src.experiments.course_audit import ids_of
    from src.probes.synthetic_data_generator import NAMES

    tags = ids_of(old["taxonomy_error"])
    text = old["feedback"]
    if (
        level == 2
        and tags == {3}
        and all(x["blocked"] for x in observations)
        and "P1 là câu tiên quyết" in text
    ):
        head, sep, rest = text.partition(" Kiểm tra riêng (không tính điểm): ")
        if sep and rest:
            return "prerequisite", dict(old, feedback=head)
    if (
        level in (2, 3)
        and tags == {2, 3}
        and len(runs) == 2
        and all(x["compiled"] and set(x["counts"]) == {"silent"} for x in observations)
        and all(set(sum(batch.values(), [])) == {"empty"} for batch in runs)
    ):
        text = "Ở bước xuất kết quả, chương trình kết thúc nhưng không in dữ liệu ở tất cả các ca đã thử. Vì đầu ra trống nên chưa thể kiểm tra giá trị tính được."
        if level == 3:
            text += " Em thử theo dõi luồng thực thi từ lúc đọc dữ liệu đến bước xuất kết quả."
        return "empty_output", dict(taxonomy_error=[NAMES[1]], feedback=text)
    return None, old


def feedback(root, table, space, base, panels):
    from src.experiments.course_audit import feedback_checks, ids_of
    from src.experiments.task1_v6 import GCC11
    from src.grading.evidence import features
    from src.reproduce_best import feedback_level
    from src.experiments.evaluate_v5 import metrics

    out = {}
    changes = Counter()
    levels = {}
    for k, old in base.items():
        inp = table[k]["input"]
        levels[k] = feedback_level(inp["target_feedback_level"], space)
        code = (root / inp["code_file"]).read_text(encoding="utf-8-sig")
        obs = [features(code, read(cc / "rl/tests" / (k + ".json")), None) for cc in (GCC11, RUNS)]
        rule, out[k] = revise(old, levels[k], obs, panels.get(k, []))
        if rule:
            changes[rule] += 1
    checks = feedback_checks(out, levels)
    require(not any(v["audit_flags"] or v["leakage_flags"] for v in checks.values()), "Feedback audit failed")
    stats = dict(
        by_rule=changes,
        checks=checks,
        changed_labels=sum(out[k]["taxonomy_error"] != base[k]["taxonomy_error"] for k in out),
        by_level=Counter(levels[k] for k in out if out[k] != base[k]),
    )
    if root == SAMPLE:
        reference = read(root / "task2_error_taxonomy.json")["samples"]
        truth_by_id = {r["sample_id"]: ids_of(r["output"]["taxonomy_error"]) for r in reference}
        truth = [truth_by_id[k] for k in base]
        for name, rows in (("before", base), ("after", out)):
            scores = metrics(truth, [ids_of(r["taxonomy_error"]) for r in rows.values()])
            stats[name] = {a: scores[a] for a in ("macro", "micro", "exact", "sample_f1")}
    return out, stats


def build():
    from src.experiments.course_audit import predictions, evidence_stamp, GCC11
    from src.experiments.package_trials import archive, publish
    from src.grading.refined import write
    from src.models.joint_llm import PRIVATE
    from src.probes import robust20, digit_loop
    from src.quickcheck import audit_levels, load

    require(not PRIVATE, "Public only")
    check_bundle()
    inputs = load(SAMPLE), load(RELEASE)
    stamp = evidence_stamp(*inputs)
    require(
        all((p / "evidence_inputs.sha256").read_text().strip() == stamp for p in (RUNS, GCC11)),
        "Input mismatch",
    )
    report = dict(controls=digit_loop.controls(), synthetic=diagnose("synthetic"))
    bundle = {}
    for root, (_, limits, space, tables, files) in zip((SAMPLE, RELEASE), inputs, strict=True):
        split = "sample" if root == SAMPLE else "public"
        if root == RELEASE:
            audit_levels(read(LEVELS_FILE), tables[2], space["feedback_level"])
        panels = {job[0]: robust20.collect(job) for job in robust20.jobs(root)}
        report[split] = {}
        for task, name in enumerate(VERSIONS, 1):
            base = predictions(task, split, set(files), limits)
            if task == 1:
                out, stats = grade(root, list(tables[0].values()), base, panels)
            elif task == 2:
                out, stats = diagnose(split, base)
            else:
                out, stats = feedback(root, tables[2], space, base, panels)
            records = [dict(sample_id=k, output=r) for k, r in out.items()]
            require(
                validate(records, set(files), task, limits, space["taxonomy_error"]) == out, "Invalid records"
            )
            stats.update(changed=sum(base[k] != row for k, row in out.items()))
            report[split][name] = stats
            if root == RELEASE:
                dest = OUT / name / "predictions.json"
                write(dest, records, prediction=True)
                stats.update(baseline=CURRENT[task - 1][-1], sha256=digest(dest), public_score=None)
                bundle[name + "/predictions.json"] = dest.read_bytes()
            print(split, name, stats["changed"], flush=True)
    bundle[BUNDLE.name] = archive(bundle)
    publish(TRIAL, bundle)
    write(REPORT, report)


def check():
    check_bundle()
    report = read(REPORT)["public"]
    with ZipFile(BUNDLE) as z:
        require(sorted(z.namelist()) == sorted(n + "/predictions.json" for n in VERSIONS), "Wrong bundle")
        for name, file, original, entry in zip(VERSIONS, FILES, current_files(), CURRENT, strict=True):
            result = report[name]
            require(
                digest(original) == entry[-1] == result["baseline"]
                and digest(file) == result["sha256"]
                and file.read_bytes() == z.read(name + "/predictions.json"),
                "Checksum mismatch",
            )
            a, b = [{r["sample_id"]: r["output"] for r in read(p)} for p in (original, file)]
            require(len(a) == len(b) == len(read(file)) == 328 and a.keys() == b.keys(), "ID mismatch")
            require(
                sum(a[k] != b[k] for k in a) == result["changed"] > 0 and result["public_score"] is None,
                "Changed trial",
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", action="store_true")
    if parser.parse_args().build:
        build()
    check()
    for file in FILES:
        print("OK", file, digest(file)[:12])
