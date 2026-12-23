"""Replay the separate development trials from the project root."""
import argparse
import subprocess
import sys

from src.paths import RUNS
from src.quickcheck import read, require
from src.submission_archive import digest
from src.contrast_archive import HASHES, scored_result


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--probe", action="store_true",help="Run the C++ panels in WSL/Linux")
    ap.add_argument("--refresh-models",action="store_true",help="Ask the two local Ollama models again")
    args=ap.parse_args()

    def run(module,*flags):
        subprocess.run([sys.executable,"-m","src."+module,*flags],check=True)

    if args.probe:
        run("probes.contrast23")
        run("probes.uniq_contrast23")
    run("experiments.task2_contrast23")
    run("experiments.task3_contrast23")
    for options in ([],["--mistral"]):
        run("experiments.task3_style23",*options,*(["--refresh"] if args.refresh_models else []))
    root=RUNS/"experiments/contrast23"
    for task,expected in HASHES.items():
        trial=f"Task{task}_contrast"
        report=read(root/trial/"report.json")
        require(report["sha256"]==digest(root/trial/"predictions.json")==expected,trial+" changed")
        require(report["public_score"]==scored_result(task,root/trial/"predictions.json")["public_score"],"Score drift")
        print("Reproduced",trial,expected)


if __name__=="__main__":
    main()
