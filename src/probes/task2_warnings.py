"""Collect GCC warning categories in the existing WSL sandbox. No student binaries run."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
import tempfile

from src.models.joint_llm import PUBLIC, SAMPLE, RUN
from src.probes.probe_cpp import BWRAP, sandbox
from src.quickcheck import load, require

ROOT = RUN / "task2_v2"
FLAGS = ["-std=c++11", "-O2", "-Wall", "-Wextra", "-Wpedantic", "-Wshadow",
         "-Warray-bounds=2", "-Wduplicated-cond", "-Wduplicated-branches",
         "-Wlogical-op", "-Wmisleading-indentation", "-fmax-errors=5", "-c"]


def digest(code):
    return hashlib.sha256((str(FLAGS) + code).encode()).hexdigest()


def collect(code):
    with tempfile.TemporaryDirectory(dir="/tmp") as tmp:
        folder = Path(tmp)
        (folder/"main.cpp").write_text(code, encoding="utf-8")
        rc, msg = sandbox(folder, ["g++", *FLAGS, "main.cpp", "-o", "main.o"], compile=True)
        require(rc in (0, 1) and "Killed signal" not in msg, "GCC sandbox failure")
        return {"key": digest(code), "rc": rc, "warnings": re.findall(r"\[-W([a-zA-Z0-9-]+)(?:=[^]]*)?\]", msg)}


def probe(item):
    k, code = item
    path = ROOT/"warnings"/(k+".json")
    if path.exists() and json.loads(path.read_text())["key"] == digest(code):
        return
    path.write_text(json.dumps(collect(code)))


if __name__ == "__main__":
    require(Path(BWRAP).is_file(), "Bubblewrap required")
    require("unused-variable" in collect("int main(){int x;}")["warnings"], "GCC diagnostics unavailable")
    (ROOT/"warnings").mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=7) as pool:
        for root in (SAMPLE, PUBLIC):
            *_, files = load(root)
            for idx,_ in enumerate(pool.map(probe, files.items()),1):
                if idx%50==0 or idx==len(files):
                    print(idx, flush=True)
