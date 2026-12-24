"""Investigate rejected P1 readers. Record aggregates only, never use an altered CSV to grade."""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from src.experiments.next25 import READERS, REPORT, blocked, PRIVATE, SAMPLE
from src.probes.task1_recheck import jobs, driver, variants, compile_driver, MODES, sandbox
from src.grading.refined import write
from src.quickcheck import require, read


def observe(rc, raw, expected):
    if rc and rc != 71:
        return "runtime"
    n = [line[3:].strip() for line in raw.splitlines() if line.startswith("@N ")]
    if len(n) != 1:
        return "unobserved"
    if n[0] != str(len(expected)):
        return {"0": "zero", "19": "short_one", "21": "extra_one"}.get(n[0], "other_count")
    names = [line[3:].strip() for line in raw.splitlines() if line.startswith("@K ")]
    if names == expected:
        return "ordered"
    if sorted(names) == sorted(expected):
        return "permuted"
    if names[1:] == expected[:-1] and len(names) > 1:
        return "shifted"
    return "other_names"


def audit(job):
    key, kind, src, path, group, _ = job
    _, _, data, rows = next(variants(kind, path))
    alias = "battles.csv" if kind == "battle" else "generals.csv"
    expected = [v[0] for v in rows]
    cases = dict(
        original=(path.name, data),
        alias=(alias, data),
        no_header=(path.name, data.split(b"\n", 1)[1]),
        alias_lf=(alias, data.replace(b"\r\n", b"\n")),
        alias_trim=(alias, data.rstrip(b"\r\n")),
    )
    evidence = {}
    with TemporaryDirectory(dir="/tmp") as tmp:
        folder = Path(tmp)
        for mode in MODES:
            require(compile_driver(folder, driver(kind, src, True), mode), "Failed isolated reader")
            for label, (filename, raw) in cases.items():
                (folder / filename).write_bytes(raw)
                for n in [0] if kind == "tree" else [0, len(rows)]:
                    rc, stdout = sandbox(folder, ["./main", filename, str(n), str(len(rows))])
                    evidence.setdefault((label, n), []).append(observe(rc, stdout, expected))
                (folder / filename).unlink()

    def summary(label):
        pairs = [v for (case, n), v in evidence.items() if case == label]
        for outcome in (
            "ordered",
            "permuted",
            "shifted",
            "other_names",
            "short_one",
            "extra_one",
            "zero",
            "other_count",
            "runtime",
        ):
            if [outcome, outcome] in pairs:
                return outcome
        return "unstable_or_unknown"

    return key, group.split("_")[0], {label: summary(label) for label in cases}


def run():
    require(not PRIVATE, "Development only")
    prior = read(READERS)
    cohort = [job for job in jobs() if job[4] != "control" and blocked(prior[job[0]])]
    require(len(cohort) == 39, "Unexpected cohort")
    gold = {
        r["sample_id"]: r["output"]["total_score"] for r in read(SAMPLE / "task1_grading.json")["samples"]
    }
    with ThreadPoolExecutor(5) as pool:
        results = list(pool.map(audit, cohort))
    summary = {}
    for name in ("sample", "public", "sample_score_above_one"):
        part = [
            r
            for k, g, r in results
            if g == name or (name == "sample_score_above_one" and g == "sample" and gold[k] > 1)
        ]
        summary[name] = dict(
            n=len(part),
            observations={key: Counter(r[key] for r in part) for key in part[0]},
            recovered=sum("ordered" in r.values() for r in part),
        )
    write(REPORT / "reader.json", summary)
    print(summary)


if __name__ == "__main__":
    run()
