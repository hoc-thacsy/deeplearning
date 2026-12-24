"""Separate C++11 errors from compatibility diagnostics. Never execute repaired code."""

from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from src.grading.refined import write
from src.models.joint_llm import PRIVATE, KINDS
from src.paths import SAMPLE, RELEASE, RUNS
from src.probes.probe_cpp import sandbox
from src.probes.task1_recheck import grading_inputs
from src.quickcheck import require, read

OUT = RUNS / "experiments/next25"
HEADERS = ["iostream", "fstream", "sstream", "string", "vector", "cmath", "cstring", "algorithm"]
PREFIX = "".join(f"#include <{s}>\n" for s in HEADERS) + "using namespace std;\n"
PATTERN = re.compile(r"^main\.cpp:(\d+):(\d+): (?:fatal )?error: (.*)", re.M)


def family(msg):
    for key, trigger in (
        ("empty_return", "return-statement with no value"),
        ("struct_end", "after struct definition"),
        ("signature", "no matching function"),
        ("undeclared", "not declared in this scope"),
        ("type_name", "does not name a type"),
        ("type", "cannot convert"),
        ("type", "could not convert"),
        ("shadow", "shadows a parameter"),
        ("scope", "function-definition is not allowed"),
        ("literal", "empty character constant"),
        ("header", "No such file"),
        ("duplicate", "redefinition of"),
        ("duplicate", "redeclaration"),
        ("directive", "preprocessing directive"),
        ("main_type", "main' must return"),
        ("void_value", "void value not ignored"),
        ("syntax", "expected "),
        ("assign", "no match for"),
        ("array", "array must be initialized"),
        ("link", "undefined reference to"),
        ("link", "link"),
    ):
        if trigger in msg:
            return key
    return "other"


def inspect(job):
    k, split, kind, s, multi = job
    with TemporaryDirectory(dir="/tmp") as tmp:
        root = Path(tmp)
        (root / "main.cpp").write_text(s, encoding="utf8")
        (root / "base.h").write_text(PREFIX, encoding="utf8")

        def cc(*opts):
            flags = ["-fsyntax-only"] if multi else ["-o", "main"]
            rc, msg = sandbox(
                root,
                [
                    "g++",
                    "-std=c++11",
                    "-w",
                    "-fmax-errors=10",
                    "-fdiagnostics-color=never",
                    *opts,
                    "main.cpp",
                    *flags,
                ],
                compile=True,
            )
            require(rc in (0, 1) and "Killed signal" not in msg, "CC failure")
            return rc == 0, msg

        ok, msg = cc()
        errors = PATTERN.findall(msg)
        line, col, first = (
            errors[0] if errors else (0, 0, "link" if "undefined reference" in msg else "unknown")
        )
        records = dict(
            split=split,
            source=sha256(s.encode()).hexdigest(),
            kind=kind,
            multi=multi,
            compiled=ok,
            category=family(first),
            line=int(line),
            column=int(col),
            count=len(errors),
            header=cc("-include", "base.h")[0],
            permissive=cc("-fpermissive")[0],
        )
        return k, records


def run():
    require(not PRIVATE, "Development only")
    cases = []
    for root, split in ((SAMPLE, "sample"), (RELEASE, "public")):
        for k, exam, s in grading_inputs(root):
            if not read(RUNS / "rl/tests" / (k + ".json"))["compile"]:
                cases.append((k, split, KINDS[exam["exam_id"]], s, exam["exam_type"] == "multi_problem"))
    with ThreadPoolExecutor(6) as pool:
        rows = dict(pool.map(inspect, cases))
    require(len(cases) == len(rows) and not any(r["compiled"] for r in rows.values()), "Changed build")
    write(OUT / "compile.json", rows)
    print("Verified programs", len(rows))


if __name__ == "__main__":
    run()
