"""Re-run the file reader separately from P2–P4. C++ only runs inside Bubblewrap."""

from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256

from src.grading.refined import write
from src.models.joint_llm import PRIVATE
from src.paths import RUNS, SYNTHETIC
from src.probes.task1_recheck import exercise, jobs
from src.quickcheck import require, read
from src.probes.synthetic_data_generator import evidence, seed_ok, apply

OUT = RUNS / "experiments/research24/readers.json"


def probe(job):
    key, record = exercise(job)
    record["source"] = sha256(job[2].encode()).hexdigest()
    record["csv"] = sha256(job[3].read_bytes()).hexdigest()
    return key, record


REPAIRED = OUT.parent / "listB_fixed.json"


def complete_dates(source):
    """Only for our synthetic listB template. Its CSV uses DD-MM-YYYY and eras."""
    original = "arr[i].born.year=readYear("
    fields = """arr[i].born.day=stoi(cell[2].substr(0,2));
        arr[i].born.month=stoi(cell[2].substr(3,2));
        arr[i].death.day=stoi(cell[3].substr(0,2));
        arr[i].death.month=stoi(cell[3].substr(3,2));
        """
    return apply(source, [(original, fields + original)])


def repaired_row(row):
    require(row["seed"] == "listB", "Synthetic listB only")
    raw = (SYNTHETIC / "programs" / (row["id"] + ".cpp")).read_bytes()
    require(sha256(raw).hexdigest() == row["sha256"], "Stale training cache")
    src = complete_dates(raw.decode("utf8"))
    ev = evidence(dict(kind="list", code=src))
    return row["id"], dict(old=row["sha256"], fixed=sha256(src.encode()).hexdigest(), evidence=ev)


def repair():
    require(not PRIVATE, "Training controls only")
    rows = [r for r in read(SYNTHETIC / "dataset.json")["rows"] if r["seed"] == "listB"]
    require(len(rows) == 40, "Unexpected training controls")
    control = next(j for j in jobs() if j[0] == "listB" and j[4] == "control")
    key, kind, source, path, group, p2 = control
    _, check = probe((key, kind, complete_dates(source), path, group, p2))
    require(
        all(len(v) == 12 and all(x == [True, "ok"] for x in v.values()) for v in check["runs"].values()),
        "Repaired control must pass full driver",
    )
    with ThreadPoolExecutor(max_workers=5) as workers:
        data = dict(workers.map(repaired_row, rows))
    require(seed_ok("list", data["listB"]["evidence"]), "Corrected base failed")
    write(REPAIRED, dict(control=check, rows=data))
    print("Rebuilt", len(data), "synthetic listB controls")


def run():
    require(not PRIVATE, "Public experiment only")
    todo = list(jobs())
    require(len({r[0] for r in todo}) == len(todo) == 79, "Unexpected reader cohort")
    with ThreadPoolExecutor(max_workers=5) as workers:
        data = dict(workers.map(probe, todo))
    write(OUT, data)
    print("Checked", len(data), "programs")


if __name__ == "__main__":
    run()
    repair()
