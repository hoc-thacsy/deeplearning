"""Independent C++11 observations. Only run in Linux with the project's Bubblewrap sandbox."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from src.experiments.task1_v6 import GCC11
from src.grading.evidence import features
from src.models.joint_llm import KINDS, csv_for
from src.paths import RELEASE, RUNS, SAMPLE
from src.probes.detail_probes import build_checked, symptom
from src.probes.probe_cpp import sandbox
from src.probes.task1_recheck import driver, variants
from src.quickcheck import read, require


def fingerprint(source, data):
    return sha256(source.encode("utf8") + b"\0" + (data.read_bytes() if data else b"")).hexdigest()


def syntax(folder, source):
    (folder / "main.cpp").write_text(source, encoding="utf8")
    rc, raw = sandbox(folder, ["g++", "-std=c++11", "-fsyntax-only", "-w", "-fmax-errors=2",
                               "-fdiagnostics-plain-output", "-fdiagnostics-color=never", "main.cpp"], compile=True)
    require(rc in (0, 1) and "Killed signal" not in raw, "Compiler resource failure")
    if rc == 0:
        return {}
    pos = re.search(r"^main\.cpp:(\d+):(\d+): (?:fatal )?error: ", raw, re.M)
    if pos:
        return dict(line=int(pos[1]), column=int(pos[2]))
    return {}


def debug_index_error(rc, output):
    message = " ".join(output.split())
    return (rc in (134, -6) and "/debug/vector:" in message and "operator[]" in message
            and "attempt to subscript container with out-of-bounds index" in message)


def probe(job, *, debug_containers=False):
    key, kind, source, data = job
    result = dict(stamp=fingerprint(source, data))
    with TemporaryDirectory(dir="/tmp") as tmp:
        folder = Path(tmp)
        if not data:
            result["compiler"] = syntax(folder, source)
            return key, result
        # Inspect only the names. Do not read any student's nested pointers here.
        result["csv"] = {}
        result["details"] = {}
        if not build_checked(folder, driver(kind, source, names_only=True), debug_containers=debug_containers):
            return key, result
        for label, name, buf, targets in variants(kind, data):
            if label not in ("original", "reversed", "subset"):
                continue
            (folder / name).write_bytes(buf)
            n = str(len(targets))
            for initial in (["0"] if kind == "tree" else ["0", n]):
                rc, raw = sandbox(folder, ["./main", name, initial, n])
                issue, line = symptom(rc, raw, len(source.splitlines())+1)
                key_case = label+("_zero" if initial == "0" else "_size")
                if debug_containers and debug_index_error(rc, raw):
                    issue = "bounds"
                    result["details"][key_case] = "index"
                if issue == "conversion":
                    operation = re.search(r"what\(\):\s*(stoi|stol|stod|stof)\b", raw)
                    if operation:
                        result["details"][key_case] = operation[1]
                if issue == "bounds" and re.search(r"__n\s*<\s*(?:this->)?size\(\)", raw):
                    result["details"][key_case] = "index"
                if rc == 71 and "@bad-size" in raw:
                    issue = "count"
                    if "\n@N 0\n" in raw:
                        result["details"][key_case] = "zero"
                if not rc:
                    names = [s[3:].strip() for s in raw.splitlines() if s.startswith("@K ")]
                    issue = "ok" if names == [t[0] for t in targets] else "order"
                result["csv"][key_case] = [issue, line-1 if line and line > 1 else None]
            (folder / name).unlink()
    return key, result


def confirmed_probe(job):
    """Some libstdc++ versions abort without an assertion message. Confirm on all three files."""
    key, result = probe(job)
    trials = result.get("csv", {})
    if job[1] == "tree" and len(trials) == 3 and all(x[0] == "crash" for x in trials.values()):
        _, retry = probe(job, debug_containers=True)
        if retry["csv"].keys() == trials.keys() and all(
                retry["csv"][k][0] == "bounds" and retry["details"].get(k) == "index" for k in trials):
            return key, retry
    return key, result


def jobs():
    for root in (SAMPLE, RELEASE):
        exams = {e["exam_id"]:e for e in read(root / "exams.json")["exams"]}
        for row in read(root / "task3_feedback.json")["samples"]:
            key, inp = row["sample_id"], row["input"]
            if not inp["target_feedback_level"].startswith("Level 2 "):
                continue
            exam = exams[inp["exam_id"]]
            kind = KINDS[exam["exam_id"]]
            path = (root / inp["code_file"]).resolve()
            require(path.is_relative_to((root / "submissions").resolve()), "Unexpected source path")
            source = path.read_text(encoding="utf-8-sig")
            old = [read(cc / "rl/tests" / (key+".json")) for cc in (GCC11, RUNS)]
            if all(not p["compile"] for p in old):
                yield key, kind, source, None
            elif kind in ("tree", "battle", "list") and all(features(source, p, None)["blocked"] for p in old):
                yield key, kind, source, csv_for(exam)


if __name__ == "__main__":
    work = list(jobs())
    with ThreadPoolExecutor(max_workers=4) as pool:
        result = dict(pool.map(confirmed_probe, work))
    require(len(result) == len(work), "Repeated key")
    print(json.dumps(result, sort_keys=True))
