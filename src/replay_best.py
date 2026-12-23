"""Recompute the best public decision stages in a fresh Linux workspace."""
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

from src.paths import LEVELS_FILE, PROJECT_ROOT, RELEASE, RESULTS_DIR, RUNS, SAMPLE
from src.quickcheck import read, require
from src.submission_archive import digest
from src.verify_submissions import CURRENT


def task2_records(before, public):
    from src.experiments import task2_v12 as decision
    records = []
    for key, old in before.items():
        tags = public[key]["V13"]
        output = old if tags == public[key]["v11"] else {
            "taxonomy_error": [decision.NAMES[i - 1] for i in sorted(tags)]}
        records.append(dict(sample_id=key, output=output))
    decision.audit(before, records, "V13")
    return records


def recompute():
    # This function runs only in the throwaway copy created by main().
    require(os.environ.get("BEST_REPLAY_ROOT") == str(PROJECT_ROOT), "Use python -m src.replay_best")
    from src.portable_results import check_or_restore
    from src.experiments import task1_v15, task2_v12, task3_v16a, task3_v18
    from src.grading.refined import write
    from src.probes import task1_recheck, task3_v18 as probes
    from src.probes.probe_cpp import sandbox

    check_or_restore(RESULTS_DIR, True)
    with TemporaryDirectory(dir="/tmp") as tmp:
        rc, version = sandbox(Path(tmp), ["g++", "-dumpfullversion"], compile=True)
        require(rc == 0, "Sandbox check failed")
        print("Sandbox GCC", version.strip(), flush=True)
    outputs = [task1_v15.OUT / "predictions.json", task2_v12.OUT / "V13/predictions.json",
               task3_v18.OUT / "V18b/predictions.json"]
    for path in [*outputs, task3_v16a.OUT / "predictions.json"]:
        path.unlink(missing_ok=True)

    # Reject accidental reuse of Task 3 inputs during grading and taxonomy inference.
    def deny_task3(event, args):
        if event == "open" and isinstance(args[0], (str, bytes, os.PathLike)):
            name = Path(os.fsdecode(args[0])).name
            if restrict and name in ("task3_feedback.json", "task3_requested_levels.json"):
                raise PermissionError("Task 3 input during Task 1/2 replay")
    restrict = True
    sys.addaudithook(deny_task3)
    task1_v15.run(RELEASE)
    before = task2_v12.base_rows()
    both = []
    for root in (task1_v15.GCC11, RUNS):
        public = task2_v12.sources(root, "public", before)
        task2_v12.proposals(public)
        both.append(task2_records(before, public))
    require(both[0] == both[1], "Task 2 disagreement")
    write(outputs[1], both[0], prediction=True)
    for i in (0, 1):
        require(digest(outputs[i]) == CURRENT[i][-1], f"Task {i+1} drift")
        print("Rebuilt", CURRENT[i][0], flush=True)

    # Use the newly computed V16a, never the archived V18b output.
    restrict = False
    result = task3_v16a.run(RELEASE)
    require(result["sha256"] == task3_v16a.FILE_SHA, "V16a drift")
    base = task3_v16a.OUT / "predictions.json"
    ids = set(task3_v18.inputs(RELEASE)[0])
    jobs = [job for job in probes.jobs() if job[0] in ids and job[3] is not None]
    blocked = {job[0] for job in jobs}
    checks = [j for j in task1_recheck.jobs() if j[0] in blocked]
    with ThreadPoolExecutor(max_workers=4) as pool:
        observations = dict(pool.map(probes.confirmed_probe, jobs))
        gates = dict(pool.map(task1_recheck.exercise, checks))
    require(len(jobs) == len(observations) and gates.keys() == observations.keys(), "Missing P1 probes")
    info = task3_v18.generate(RELEASE, observations, gates, public_base=base)["V18b"]
    print("V18b changed", info["changed"], "of", len(ids), flush=True)
    for path, (name, _, _, expected) in zip(outputs, CURRENT, strict=True):
        check(path, expected, ids)
        shutil.copyfile(path, PROJECT_ROOT / (name + ".json"))


def check(path, expected, ids):
    rows = read(path)
    require(len(rows) == len(ids) == 328 and {r["sample_id"] for r in rows} == ids,
            "Expected 328 unique public IDs")
    require(digest(path) == expected, f"SHA-256 mismatch for {path.name}: {digest(path)}")


def main():
    require(sys.platform.startswith("linux") and shutil.which("g++"), "Use Linux/WSL with GCC and Bubblewrap")
    require(all(p.exists() for p in (RELEASE, SAMPLE, LEVELS_FILE)), "Missing course data")
    start = perf_counter()
    with TemporaryDirectory(prefix="course_best_") as folder:
        root = Path(folder).resolve()
        shutil.copytree(PROJECT_ROOT / "src", root / "src", ignore=shutil.ignore_patterns("__pycache__"))
        (root / "data").symlink_to(PROJECT_ROOT / "data", target_is_directory=True)
        for name in ("portable", "NOP_BAI"):
            shutil.copytree(RESULTS_DIR / name, root / "results" / name)
        env = dict(os.environ, BEST_REPLAY_ROOT=str(root), COURSE_PRIVATE="0",
                   OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
        subprocess.run([sys.executable, "-u", "-c", "from src.replay_best import recompute; recompute()"],
                       env=env, cwd=root, check=True)
        ids = {r["sample_id"] for r in read(RELEASE / "task1_grading.json")["samples"]}
        pairs = []
        for name, _, _, expected in CURRENT:
            source = root / (name + ".json")
            check(source, expected, ids)
            dest = RUNS / "best_public" / name / "predictions.json"
            require(not dest.exists() or digest(dest) == expected, "Existing output differs")
            pairs.append((source, dest, expected))
        for source, dest, expected in pairs:
            dest.parent.mkdir(parents=True, exist_ok=True)
            if not dest.exists():
                with dest.open("xb") as f:
                    f.write(source.read_bytes())
            check(dest, expected, ids)
            print("OK", dest.relative_to(PROJECT_ROOT), expected)
    print("Elapsed seconds", round(perf_counter() - start, 2))


if __name__ == "__main__":
    main()
