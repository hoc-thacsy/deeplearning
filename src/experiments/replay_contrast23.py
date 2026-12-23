"""Replay the separate development trials from the project root."""
import argparse
import subprocess
import sys

from src.paths import RUNS
from src.quickcheck import read, require
from src.submission_archive import digest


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
    for trial,expected in (
            ("Task2_contrast","f9384a26fad36eae3384c4c4737bc9185218f7e4b907dfc431d5abe945839dd7"),
            ("Task3_contrast","d81f27a3fdb1ebf7d35a3d18846cdebb5b17d418f1ef36de7a1e94d48feaf165")):
        report=read(root/trial/"report.json")
        require(report["sha256"]==digest(root/trial/"predictions.json")==expected,trial+" changed")
        print("Reproduced",trial,expected)


if __name__=="__main__":
    main()
