"""Diagnostic retries in the existing Linux sandbox. Store categories, never stdout."""
import csv
import hashlib
import re
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from detail_probes import explain, extra_cases
from joint_llm import PUBLIC, SAMPLE
from probe_cpp import build, cases, harness, sandbox
from quickcheck import read, require
from refined import infer, write

OUT = Path("runs/task13")


def unwrap(code):
    lines = [s.lstrip() for s in code.splitlines() if s.strip()]
    if not lines or not all(s.startswith("//") for s in lines):
        return ""
    text = "\n".join(s[2:] for s in lines)
    return text if re.search(r"\bmain\s*\(", text) and "#include" in text else ""


def normalized_answer(kind, expected, out):
    """Only accept complete answers. Do not search for correct substrings."""
    actual = " ".join(out.split())
    if not actual:
        return False
    if kind == "arm":
        words = re.findall(r"\b(?:true|false)\b", actual, re.I)
        return len(words) == 1 and words[0].lower() == expected.lower()
    if kind == "uniq":
        tokens = re.findall(r"-?\d+", actual)
        ref = expected.split()
        return tokens == ref or (tokens == ref[1:] and tokens != ref[:1])
    return actual.lower() == expected or actual.endswith(" " + expected)


def single_retry(folder, kind, code):
    if not build(folder, code)[0]:
        return {"compiled": False}
    results = []
    for stdin, expected in [*cases(kind), *extra_cases(kind)]:
        rc, out = sandbox(folder, ["./main"], stdin)
        if rc:
            result = "timeout" if rc in (124, -9, -24, 137, 152) else "crash"
        elif " ".join(out.split()) == expected:
            result = "padding" if out.startswith((" ", "\t")) else "ok"
        elif normalized_answer(kind, expected, out):
            result = "presentation"
        else:
            result = explain(kind, stdin, expected, out)
        results.append(result)
        if results.count("timeout") >= 2:
            break
    return {"compiled": True, "results": results}


def csv_retry(folder, kind, code, csvfile):
    source, ids = harness(kind, code, csvfile.name, names_only=True)
    if not source or not build(folder, source)[0]:
        return {"tested": False}
    csv_text = csvfile.read_text(encoding="utf-8-sig")
    names = [r[0] for r in list(csv.reader(csv_text.splitlines()))[1:21]]
    require(len(names) == 20, "Unexpected CSV")
    aliases = ["general.csv", "generals.csv"] if kind != "battle" else ["battles.csv", "battle.csv"]
    attempts = {}
    for variant, raw in [("original", csvfile.read_bytes()), ("no_final_lf", csv_text.rstrip("\n").encode()),
                         ("alias", csv_text.encode())]:
        (folder / csvfile.name).write_bytes(raw)
        if variant == "alias":
            for name in aliases:
                (folder / name).write_bytes(raw)
        for opt in ("1", "6"):
            if opt not in ids:
                continue
            rc, msg = sandbox(folder, ["./main", opt])
            found = re.findall(r"^@R (\d+)\|([^\n]*)$", msg, re.M)
            matches = sum(i == str(j) and n == expected for j, ((i, n), expected) in enumerate(zip(found, names)))
            attempts[variant + opt] = dict(matches=matches, passed=bool(
                not rc and re.search(r"^@N 20$", msg, re.M) and len(found) == matches == 20))
    return {"tested": True, "attempts": attempts}


def jobs(root, rows):
    inputs = {r["sample_id"]: r["input"] for r in read(root / "task1_grading.json")["samples"]}
    exams = {e["exam_id"]: e for e in read(root / "exams.json")["exams"]}
    for k, row in rows.items():
        x = row["x"]
        if x["multi"]:
            if not x["blocked"] or "1" in x["missing"]:
                continue
        elif not (x["commented"] or x["compiled"]):
            continue
        inp = inputs[k]
        code = (root / inp["code_file"]).read_text(encoding="utf-8-sig")
        csvfile = PUBLIC / "data_files" / (exams[inp["exam_id"]].get("data_file")
                                           or "50-best-european-generals-cleaned-first-20.csv")
        digest = hashlib.sha256(("1" + x["kind"] + code).encode())
        if x["multi"]:
            digest.update(csvfile.read_bytes())
        yield k, x, code, csvfile, digest.hexdigest()


def collect(item):
    k, x, code, csvfile, key = item
    dest = OUT / "probes" / (k + ".json")
    if dest.exists() and read(dest)["key"] == key:
        return
    with tempfile.TemporaryDirectory(dir="/tmp") as tmp:
        folder = Path(tmp)
        if x["multi"]:
            result = csv_retry(folder, x["kind"], code, csvfile)
        else:
            result = single_retry(folder, x["kind"], unwrap(code) if x["commented"] else code)
            result["unwrapped"] = x["commented"]
        write(dest, dict(key=key, **result))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir="/tmp") as tmp:
        folder = Path(tmp)
        require(build(folder, "int main(){return 0;}")[0] and sandbox(folder, ["./main"]) == (0, ""),
                "Sandbox unavailable")
    items = [job for root in (SAMPLE, PUBLIC) for job in jobs(root, infer(root)[0])]
    with ThreadPoolExecutor(max_workers=6) as pool:
        for i, _ in enumerate(pool.map(collect, items), 1):
            if i % 40 == 0 or i == len(items):
                print(i, "/", len(items), flush=True)
