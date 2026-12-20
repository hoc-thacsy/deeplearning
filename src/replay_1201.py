"""Recompute the last decision stages from frozen earlier baselines in a fresh folder."""

from hashlib import sha256
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

from src.paths import PROJECT_ROOT, RELEASE, SAMPLE, LEVELS_FILE, RESULTS_DIR
from src.quickcheck import require
from src.verify_submissions import BASE_0700, BASE_1201, check_bundle


def main(current=False):
    targets = BASE_0700 if current else BASE_1201
    check_bundle()
    require(all(p.exists() for p in (RELEASE, SAMPLE, LEVELS_FILE)), "Supply the course inputs first")
    require(shutil.which("g++") and shutil.which("bwrap"), "C++11 and Bubblewrap required")
    start = perf_counter()
    with TemporaryDirectory(prefix="replay_1201_") as tmp:
        root = Path(tmp)
        env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", COURSE_PRIVATE="0")
        env.pop("PYTHONPATH", None)
        shutil.copytree(PROJECT_ROOT / "src", root / "src", ignore=shutil.ignore_patterns("__pycache__"))
        (root / "data").symlink_to(PROJECT_ROOT / "data", target_is_directory=True)
        for folder in ("portable", "NOP_BAI"):
            shutil.copytree(RESULTS_DIR / folder, root / "results" / folder)

        def call(module, *args):
            t = perf_counter()
            proc = subprocess.run(
                [sys.executable, "-m", "src." + module, *args],
                cwd=root,
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
            )
            if proc.returncode:
                raise RuntimeError(module + " failed\n" + proc.stdout[-1800:])
            print(module, round(perf_counter() - t, 2), "s", flush=True)

        call("portable_results", "restore")
        runs = root / "results/runs/experiments"
        # Discard only the temporary copies of the outputs under test.
        modules = ["task1_v9", "task1_v10", "task1_v11", "task2_v11", "task3_v13"]
        if current:
            modules.extend(["task1_v15", "task3_v14", "task3_v15"])
        for name in modules + (["task3_v15b"] if current else []):
            (runs / name / "predictions.json").unlink()
        for name, *_ in targets:
            (root / "results/NOP_BAI/02_THU_NGHIEM" / name / "predictions.json").unlink()
        for name in modules:
            call("experiments." + name)
        if current:
            # Task 2 V12 and V13 are independent outputs of the same experiment.
            for version in ("V12", "V13"):
                (runs / "task2_v12" / version / "predictions.json").unlink()
            call("experiments.task2_v12", "--build")
            (runs / "task3_v16a/predictions.json").unlink()
            call("experiments.task3_v16a", "--build")
        for name, _, _, expected in targets:
            output = runs / "task2_v12/V13" if name == "Task2_V13" else runs / name.lower()
            payload = (output / "predictions.json").read_bytes()
            require(
                len(json.loads(payload)) == 328 and sha256(payload).hexdigest() == expected,
                "Mismatched result " + name,
            )
            print("OK", name, expected)
    print("Total elapsed", round(perf_counter() - start, 2), "s")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--current", action="store_true", help="Replay V15, V13 and V16a as of 07:00")
    main(parser.parse_args().current)
