"""Audit the published V11 files without changing predictions or assigning test labels."""

from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import csv
from pathlib import Path
from tempfile import TemporaryDirectory

from src.experiments.task1_v6 import GCC11
from src.grading.evidence import features
from src.grading.refined import write
from src.models.joint_llm import KINDS, PRIVATE, csv_for
from src.paths import RELEASE, RUNS, SAMPLE
from src.probes.probe_cpp import sandbox
from src.probes.probe_task1_v4 import adapt_driver
from src.probes.task1_v10 import csv_driver, expected_record
from src.quickcheck import load, read, require, validate
from src.submission_archive import digest
from src.verify_submissions import BASE_1201, files_1201

OUT = RUNS / "experiments/audit_v11_policy"
MODES = ("-O0", "-O2")


def fields(kind, row):
    # Nested items must stay separate, even when a student's string contains '|'.
    values = expected_record(kind, row)[3:].split("|")
    split = 4 if kind == "battle" else 10
    return values[:split] + [str(len(values) - split)] + values[split:]


def match(kind, targets, rc, raw):
    if rc == 72 and "@bad-count" in raw:
        return "nested_list"
    if rc == 71 and "@bad-size" in raw:
        return "record_count"
    if rc:
        return "timeout" if rc in (124, -9, -24, 137, 152) else "runtime"
    lines = [s for s in raw.split("\n") if s.startswith(("@V ", "@N "))]
    if not lines or lines[0] != f"@N {len(targets)}" or len(lines) != len(targets) + 1:
        return "record_count"
    errors = set()
    for obs, goal in zip(lines[1:], targets, strict=True):
        got = [v.strip() for v in obs[3:].split("\t")]
        if got[0] != goal[0]:
            errors.add("order_or_name")
        if got[1:2] != goal[1:2]:
            errors.add("location" if kind == "battle" else "nationality")
        split = 4 if kind == "battle" else 10
        if got[2:split] != goal[2:split]:
            errors.add("dates")
        if got[split:] != goal[split:]:
            errors.add("nested_list")
    return "+".join(sorted(errors)) or "ok"


def exercise(job):
    key, kind, src, path = job
    # Transform only the examiner's driver, never the submitted source.
    prefix, marker, harness = csv_driver(kind, src).rpartition("\n#undef main\n")
    require(marker and prefix.endswith(src), "Unexpected driver")
    harness = harness.replace('"records.csv"', '"' + path.name + '"')
    harness = harness.replace("if(count<0", 'cout<<"|"<<count;if(count<0').replace('<<"|"', '<<"\\t"')
    harness = harness.replace(
        "if(count<0||count>100)return 2;", 'if(count<0||count>100){cout<<"@bad-count"<<endl;return 72;}'
    )
    harness = harness.replace("if(n<1||n>20)return 1;", 'if(n<1||n>20){cout<<"@bad-size"<<endl;return 71;}')
    require("@bad-count" in harness and "@bad-size" in harness, "Unexpected bounds checks")
    data = path.read_bytes()
    targets = [fields(kind, row) for row in list(csv.reader(data.decode("utf-8-sig").splitlines()))[1:]]
    require(len(targets) == 20, "Wrong CSV")
    results = {}
    with TemporaryDirectory(dir="/tmp") as temp:
        folder = Path(temp)
        for option in MODES:
            driver = prefix + marker + harness
            runs = results[option] = {}
            for attempt in range(3):
                require(driver.startswith(prefix + marker), "Student code changed")
                (folder / "main.cpp").write_text(driver, encoding="utf8")
                rc, msg = sandbox(
                    folder,
                    ["g++", "-std=c++11", option, "-w", "-fmax-errors=3", "main.cpp", "-o", "main"],
                    compile=True,
                )
                require(rc in (0, 1), "Compiler error")
                if not rc:
                    break
                changed = adapt_driver(driver, msg)
                require(changed != driver and attempt < 2, "Unresolved driver compilation failure")
                driver = changed
            runs["interface"] = "adapted" if attempt else "standard"
            for fmt, buf in (("original", data), ("lf", data.replace(b"\r\n", b"\n"))):
                (folder / path.name).write_bytes(buf)
                for initial in (["0"] if kind == "tree" else ["0", str(len(targets))]):
                    rc, raw = sandbox(folder, ["./main", initial])
                    runs[fmt + "_" + initial] = match(kind, targets, rc, raw)
    return key, results


def baseline(task):
    path = files_1201()[task - 1]
    require(digest(path) == BASE_1201[task - 1][-1], "Changed scored file")
    data = read(RELEASE / ("task1_grading.json" if task == 1 else "task2_error_taxonomy.json"))
    table = {r["sample_id"]: r["input"] for r in data["samples"]}
    require(len(table) == len(data["samples"]) == data["n_samples"] == 328, "Wrong public IDs")
    spec = read(RELEASE / "label_space.json")
    limits = {d["name"]: d["range"][1] for d in spec["rubric"]["dimensions"]}
    return table, validate(read(path), set(table), task, limits, spec["taxonomy_error"])


def status(x):
    if not x["compiled"]:
        return "uncompiled"
    return "blocked" if x["blocked"] else "passed" if x["pass1"] else "unknown"


def audit_gates():
    table, predictions = baseline(1)
    exams = {r["exam_id"]: r for r in read(RELEASE / "exams.json")["exams"]}
    stats = defaultdict(Counter)
    jobs = []
    for key, item in table.items():
        if item["exam_type"] != "multi_problem":
            continue
        exam = exams[item["exam_id"]]
        parts = exam["problems"]
        require(
            [p["pid"] for p in parts] == ["P1", "P2", "P3", "P4"]
            and set(parts[0]["is_prerequisite_for"]) == {"P2", "P3", "P4"}
            and [p["max_score"] for p in parts] == [1, 4, 2, 3],
            "Unexpected policy",
        )
        src = (RELEASE / item["code_file"]).read_text(encoding="utf-8-sig")
        kind = KINDS[item["exam_id"]]
        result = predictions[key]
        probes = [read(root / "rl/tests" / (key + ".json")) for root in (GCC11, RUNS)]
        require(all(p["kind"] == kind and p["revision"] == 4 for p in probes), "Wrong evidence")
        runs = [features(src, p, None) for p in probes]
        flags = [status(x) for x in runs]
        counts = stats[kind]
        counts["n"] += 1
        counts.setdefault("legacy_gate_violation", 0)
        counts["_".join(flags)] += 1
        if flags != ["passed", "passed"]:
            allowed = int("uncompiled" not in flags)
            if result["total_score"] == allowed == result["rubric"]["compilable"]:
                counts["compile_point_only" if allowed else "all_zero"] += 1
            else:
                counts["legacy_gate_violation"] += 1
        elif result["total_score"] > 1:
            counts["above_one"] += 1
            if any(x["data"][2] < 1 for x in runs):
                counts["legacy_incomplete_fields"] += 1
            jobs.append((key, kind, src, csv_for(exam)))
    with ThreadPoolExecutor(max_workers=4) as pool:
        measurements = dict(pool.map(exercise, jobs))
    for k, kind, _, _ in jobs:
        stats[kind][verdict(measurements[k])] += 1
    require(sum(c["n"] for c in stats.values()) == 124, "Unexpected multi-problem release")
    return stats, measurements


def verdict(modes):
    results = [modes[mode] for mode in MODES]
    if any(r["interface"] != "standard" for r in results):
        return "nonstandard_interface"
    ok = [{key for key, x in r.items() if x == "ok"} for r in results]
    if ok[0] != ok[1]:
        return "inconsistent"
    common = ok[0]
    require(
        set(results[0]) == set(results[1]) and "original_0" in results[0] and "lf_0" in results[0],
        "Incomplete probe",
    )
    if not common:
        return "no_full_match"
    if common != set(results[0]) - {"interface"}:
        return "depends_on_input"
    return "full_match"


def label_metrics(rows, names):
    from sklearn.metrics import f1_score
    from src.experiments.evaluate_v5 import metrics

    gold = [r["gold"] for r in rows.values()]
    pred = [r["v11"] for r in rows.values()]
    data = metrics(gold, pred)

    def indicator(sets):
        return [[int(i in tags) for i in range(1, len(names) + 1)] for tags in sets]

    for mode in ("macro", "micro"):
        check = f1_score(indicator(gold), indicator(pred), average=mode, zero_division=0)
        require(round(float(check), 5) == data[mode], "F1 mismatch")
    return dict(n=len(rows), macro=data["macro"], micro=data["micro"], per_label=data["per_label"])


def seed_checks():
    # Use the frozen synthetic inputs, so future fixes to the generator cannot change the audit.
    folder = GCC11 / "v5/synthetic"
    paths = {
        KINDS[e["exam_id"]]: csv_for(e)
        for e in read(RELEASE / "exams.json")["exams"]
        if e["exam_type"] == "multi_problem"
    }
    jobs = []
    for row in read(folder / "dataset.json")["rows"]:
        if not row["mutations"] and row["kind"] in paths:
            path = folder / "programs" / (row["id"] + ".cpp")
            require(digest(path) == row["sha256"], "Wrong seed file")
            jobs.append((row["seed"], row["kind"], path.read_text(encoding="utf8"), paths[row["kind"]]))
    require(len(jobs) == 6, "Missing multi-problem control")
    with ThreadPoolExecutor(max_workers=4) as pool:
        return {seed: verdict(evidence) for seed, evidence in pool.map(exercise, jobs)}


def audit_labels(controls):
    from src.experiments.task2_v11 import generated, real, NAMES

    _, pred = baseline(2)
    labels = read(RELEASE / "label_space.json")["taxonomy_error"]
    require(labels == NAMES and len(labels) == 10, "Changed labels")
    counts = Counter(t for v in pred.values() for t in v["taxonomy_error"])
    report = dict(
        public_counts={t: counts[t] for t in labels},
        public_cardinality=Counter(len(v["taxonomy_error"]) for v in pred.values()),
    )
    reference = read(RUNS / "experiments/task2_v11/report.json")["gcc11_cache"]
    for key, rows in (("sample", real(GCC11, SAMPLE)), ("synthetic", generated(GCC11))):
        stats = label_metrics(rows, labels)
        prior = reference[key]["scores"]["v11"]
        require(all(stats[k] == prior[k] for k in ("macro", "micro")), "Different replayed metrics")
        report[key] = stats
        if key == "synthetic":
            filtered = {
                k: r for k, r in rows.items() if controls.get(r["seed"], "full_match") == "full_match"
            }
            report["synthetic_excluding_flagged_seeds"] = label_metrics(filtered, labels)
        else:
            # Counterfactual: retain only the two most common predicted labels.
            common = {labels.index(t) + 1 for t, _ in counts.most_common(2)}
            limited = {k: dict(r, v11=r["v11"] & common) for k, r in rows.items()}
            report["sample_top_two_only"] = label_metrics(limited, labels)["macro"]
    return report


def main():
    require(not PRIVATE, "Only the public release")
    from src.experiments.course_audit import evidence_stamp

    stamp = evidence_stamp(load(SAMPLE), load(RELEASE))
    require(
        all((root / "evidence_inputs.sha256").read_text().strip() == stamp for root in (GCC11, RUNS)),
        "Stale probes",
    )
    stats, measurements = audit_gates()
    controls = seed_checks()
    labels = audit_labels(controls)
    report = dict(
        scored_sha256=[v[-1] for v in BASE_1201[:2]],
        task1=stats,
        synthetic_p1_controls=controls,
        task2=labels,
        input_sha256=stamp,
    )
    write(OUT / "report.json", report)
    write(OUT / "diagnostics.json", measurements)
    print(stats, labels["public_counts"])
    for part in ("sample", "synthetic"):
        print(part, labels[part]["macro"], labels[part]["micro"])


if __name__ == "__main__":
    main()
