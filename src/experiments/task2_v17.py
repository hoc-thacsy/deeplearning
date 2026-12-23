"""V17: isolate loop-header compiler diagnostics and validated Armstrong loop edits.
Run on Linux with Bubblewrap. No feedback files, target levels or public labels.
"""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from src.experiments import task2_v12 as v13
from src.experiments.task2_v15 import baseline, ROOTS
from src.grading.refined import write
from src.grading.task2_v2 import compare
from src.paths import RUNS
from src.models.joint_llm import PRIVATE
from src.probes.probe_cpp import sandbox
from src.probes.robust20 import arm_goal
from src.probes.synthetic_data_generator import NAMES, LOOP
from src.probes.task2_v12 import answers
from src.quickcheck import read, require, validate
from src.submission_archive import digest

OUT = RUNS / "experiments/task2_v17"
TOKENS = re.compile(r"""//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'""", re.S)
HEADER = re.compile(r"\b(?:for|while)\s*\(([^(){}]*)\)")
UNDECLARED = re.compile(r"main\.cpp:(\d+):\d+: error: '(\w+)' was not declared in this scope")
WHILE = re.compile(r"\bwhile\s*\(\s*(\w+)\s*(>=\s*10|>\s*9)\s*\)")
FOR = re.compile(r"\bfor\s*\(\s*(?:int|long|size_t|auto)\s+(\w+)\s*=\s*([01])\s*;"
                 r"\s*\1\s*(<=?)\s*(\w+)\s*;\s*(?:\+\+\1|\1\+\+)\s*\)")
PANELS = ((1, 5, 9, 10, 12, 100, 153, 154, 370, 371, 407, 408, 1634, 1635, 9474, 10**9),
          (2, 4, 8, 11, 99, 152, 369, 372, 406, 8208, 8209, 54748, 92727, 93084, 548834, 999999999))


def masked(source):
    return TOKENS.sub(lambda m: re.sub(r"[^\n]", " ", m[0]), source)


def guard_diagnostic(source, diagnostics):
    body = masked(source)
    for line, variable in UNDECLARED.findall(diagnostics):
        for header in HEADER.finditer(body):
            clauses = header[1].split(";")
            if len(clauses) not in (1, 3):
                continue
            start = header.start(1) + (len(clauses[0]) + 1 if len(clauses) == 3 else 0)
            clause = clauses[1 if len(clauses) == 3 else 0]
            for use in re.finditer(r"\b" + re.escape(variable) + r"\b", clause):
                if body.count("\n", 0, start + use.start()) + 1 == int(line):
                    return True
    return False


def compile_guard(source):
    with TemporaryDirectory(dir="/tmp") as folder:
        root = Path(folder)
        (root / "main.cpp").write_text(source, encoding="utf8")
        rc, out = sandbox(root, ["g++", "-std=c++11", "-fsyntax-only", "-w",
                                 "-fmax-errors=6", "main.cpp"], compile=True)
        require(rc in (0, 1) and "Killed signal" not in out, "GCC resource limit")
        return rc == 1 and guard_diagnostic(source, out)


def edits(source):
    """One bound per variant. Never mutate the evaluated file."""
    body = masked(source)
    for match in WHILE.finditer(body):
        if re.search(r"\b"+re.escape(match[1])+r"\s*/=\s*10\b", body[match.end():].split("}", 1)[0]):
            yield source[:match.start(2)] + ">0" + source[match.end(2):]
    for match in FOR.finditer(body):
        if (match[2], match[3]) == ("1", "<"):
            yield source[:match.start(2)] + "0" + source[match.end(2):]
        if (match[2], match[3]) == ("0", "<="):
            yield source[:match.start(3)] + "<" + source[match.end(3):]


def corrected(source):
    trials = list(edits(source))
    if not 1 <= len(trials) <= 3:
        return False
    inputs = [(str(x)+"\n", arm_goal(x)) for panel in PANELS for x in panel]
    expected = [goal for _, goal in inputs]
    def stable(src):
        runs = [answers("arm", src, flag, inputs) for flag in ("-O0", "-O2")]
        return runs[0] if runs[0] and runs[0] == runs[1] else None
    old = stable(source)
    if not old or not set(old) <= {"True", "False"}:
        return False
    cut = len(PANELS[0])
    if any(sum(x != y for x, y in zip(old[s], expected[s])) < 3
           for s in (slice(None, cut), slice(cut, None))):
        return False
    return sum(stable(src) == expected for src in trials) == 1


def candidate(pair):
    a, b = pair
    require(a["src"] == b["src"] and a["probe"]["kind"] == b["probe"]["kind"], "Input mismatch")
    if a["V13"] != b["V13"] or LOOP in a["V13"]:
        return
    if all(not r["probe"]["compile"] for r in pair) and HEADER.search(masked(a["src"])):
        return "guard"
    if a["probe"]["kind"] == "arm" and all(
            r["probe"]["compile"] and "wrong" in r["probe"]["tests"]
            and not set(r["probe"]["tests"]) & {"time", "crash", "silent"} for r in pair):
        if any(edits(a["src"])):
            return "bound"


def measure(job):
    cause, src = job
    return compile_guard(src) if cause == "guard" else corrected(src)


def primary_guard(pair):
    """A follow-up error can be caused by the parser losing an earlier declaration."""
    first = [(r["probe"].get("line"), r["probe"].get("err", "").split(";")[0]) for r in pair]
    if first[0] != first[1] or not first[0][0]:
        return False
    line, reason = first[0]
    return guard_diagnostic(pair[0]["src"], f"main.cpp:{line}:1: error: {reason}")


def run():
    require(not PRIVATE, "Public ablation only")
    before, saved = v13.base_rows(), baseline()
    report = {}
    for split in ("sample", "synthetic", "public"):
        groups = [v13.sources(root, split, before) for root in ROOTS]
        for rows in groups:
            v13.proposals(rows)
        left, right = groups
        require(left.keys() == right.keys(), "Mismatched evidence")
        if split == "public":
            require(set(saved) == left.keys(), "Missing IDs")
            for key, old in saved.items():
                tags = {NAMES.index(t)+1 for t in old["taxonomy_error"]}
                require(left[key]["V13"] == right[key]["V13"] == tags, "V13 drift")
        jobs = {k: (cause, left[k]["src"]) for k in left if (cause := candidate((left[k], right[k])))}
        with ThreadPoolExecutor(max_workers=3) as pool:
            matches = {k: jobs[k][0] for k, ok in zip(jobs, pool.map(measure, jobs.values()), strict=True) if ok}
        strict = {k: cause for k, cause in matches.items()
                  if cause == "bound" or primary_guard((left[k], right[k]))}
        for rows in groups:
            for k, row in rows.items():
                for version in ("guard", "bound", "V17", "V17b"):
                    add = k in strict if version == "V17b" else k in matches and version in (matches[k], "V17")
                    row[version] = row["V13"] | ({LOOP} if add else set())
        result = report[split] = dict(n=len(left), tested=Counter(v[0] for v in jobs.values()),
                                      confirmed=Counter(matches.values()), strict=Counter(strict.values()))
        if split != "public":
            result["correct"] = Counter(c for k, c in matches.items() if LOOP in left[k]["gold"])
            result["strict_correct"] = Counter(c for k, c in strict.items() if LOOP in left[k]["gold"])
            result["by_cause_groups"] = {
                c: len({left[k].get("seed", left[k]["probe"]["kind"]) for k in matches if matches[k] == c})
                for c in sorted(set(matches.values()))}
            result["groups"] = len({left[k].get("seed", left[k]["probe"]["kind"]) for k in matches})
            for label, rows in zip(("gcc11", "gcc15"), groups):
                result[label] = {v: {m: z for m, z in compare(rows, NAMES, v).items() if m in ("macro","micro")}
                                 for v in ("V13", "guard", "bound", "V17", "V17b")}
        else:
            for version, delta in (("V17", matches), ("V17b", strict)):
                if not delta:
                    continue
                records = [dict(sample_id=k, output=(dict(taxonomy_error=[NAMES[i-1] for i in sorted(left[k][version])])
                           if k in delta else old)) for k, old in saved.items()]
                validate(records, set(saved), 2, {}, NAMES)
                path = OUT / "predictions.json" if version == "V17" else OUT / "V17b/predictions.json"
                if not path.exists():
                    write(path, records, prediction=True)
                require(read(path) == records, "Existing output differs")
                result[version] = dict(sha256=digest(path), public_score=None)
        print(split, result, flush=True)
    write(OUT / "report.json", report)


if __name__ == "__main__":
    run()
