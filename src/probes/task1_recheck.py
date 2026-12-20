"""Recheck P1 independently of downstream questions. Run inside Linux/bwrap."""
import csv
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from src.experiments.audit_v11_policy import MODES, fields, match, status
from src.experiments.task1_v6 import GCC11
from src.grading.evidence import features
from src.models.joint_llm import KINDS, csv_for
from src.paths import RELEASE, RUNS, SAMPLE
from src.probes.probe_cpp import sandbox
from src.probes.synthetic_data_generator import SEEDS
from src.probes.task1_v10 import compile_driver, csv_driver, prefix
from src.quickcheck import read, require


def variants(kind, path):
    data = path.read_bytes()
    header, *rows = data.splitlines()
    require(len(rows) == 20 and b"\r\n" in data, "Unexpected CSV")
    alias = "battles.csv" if kind == "battle" else "generals.csv"
    for label, name, buf in (
        ("original", path.name, data),
        ("alias", alias, data),
        ("lf", path.name, data.replace(b"\r\n", b"\n")),
        ("reversed", path.name, b"\r\n".join([header, *reversed(rows), b""])),
        ("subset", path.name, b"\r\n".join([header, *rows[1::4], b""])),
        ("no_eol", path.name, data.rstrip(b"\r\n")),
    ):
        records = list(csv.reader(buf.decode("utf-8-sig").splitlines()))[1:]
        yield label, name, buf, [fields(kind, row) for row in records]


def driver(kind, src, names_only=False):
    # Flush every name before examining nested pointers. A later segfault
    # must not hide whether the program returned all records in order.
    start = prefix(src)
    code = start + "string path=argv[1];int n=stoi(argv[2]);"
    code += "auto a=prob1(path);n=a.size();" if kind == "tree" else "auto a=prob1(path,n);"
    code += ('cout<<"\\n@N "<<n<<endl;if(n!=stoi(argv[3])){cout<<"@bad-size"<<endl;return 71;}'
             'for(int i=0;i<n;i++)cout<<"@K "<<a[i].name<<endl;')
    if names_only:
        return code + "return 0;}"
    body = csv_driver(kind, src)[len(start):].partition("return 1;")[2]
    body = body.replace("if(count<0", 'cout<<"|"<<count;if(count<0').replace('<<"|"', '<<"\\t"')
    body = body.replace("return 2;", '{cout<<"@bad-count"<<endl;return 72;}')
    require("@bad-count" in body and "@V " in body, "Unexpected CSV driver")
    return code + body


def classify(targets, kind, rc, raw, names_only):
    keys = [line[3:].strip() for line in raw.split("\n") if line.startswith("@K ")]
    ordered = keys == [row[0] for row in targets]
    result = match(kind, targets, rc, raw)
    if names_only and not rc:
        result = "interface" if ordered else "order_or_name"
    require(ordered or result != "ok", "Inconsistent record check")
    return [ordered, result]


def exercise(job, *, make_driver=driver):
    key, kind, source, path, group, p2 = job
    record = dict(kind=kind, group=group, p2=p2, runs={})
    with TemporaryDirectory(dir="/tmp") as temp:
        folder = Path(temp)
        for mode in MODES:
            results = record["runs"][mode] = {}
            for narrow in (False, True):
                if compile_driver(folder, make_driver(kind, source, narrow), mode):
                    break
            else:
                continue
            for label, name, data, targets in variants(kind, path):
                (folder / name).write_bytes(data)
                for initial in (["zero"] if kind == "tree" else ["zero", "size"]):
                    n = str(len(targets))
                    rc, raw = sandbox(folder, ["./main", name, "0" if initial == "zero" else n, n])
                    results[f"{label}_{initial}"] = classify(targets, kind, rc, raw, narrow)
                (folder / name).unlink()
    return key, record


def grading_inputs(folder):
    """Read Task 1 only, even on the labelled split."""
    table = read(folder / "task1_grading.json")
    rows = {r["sample_id"]: r["input"] for r in table["samples"]}
    require(len(rows) == len(table["samples"]) == table["n_samples"], "Invalid grading IDs")
    exams = {e["exam_id"]: e for e in read(folder / "exams.json")["exams"]}
    for key, inp in rows.items():
        exam = exams[inp["exam_id"]]
        require(exam["exam_type"] == inp["exam_type"], "Mismatched assignment")
        path = (folder / inp["code_file"]).resolve()
        require(path.is_relative_to((folder / "submissions").resolve()) and path.suffix == ".cpp",
                "Invalid program path")
        yield key, exam, path.read_text(encoding="utf-8-sig")


def jobs():
    for label, folder in (("sample", SAMPLE), ("public", RELEASE)):
        for key, exam, source in grading_inputs(folder):
            kind = KINDS[exam["exam_id"]]
            if kind not in ("list", "battle", "tree"):
                continue
            probes = [read(root / "rl/tests" / (key + ".json")) for root in (GCC11, RUNS)]
            require(all(p["kind"] == kind and p["revision"] == 4 for p in probes), "Wrong cache")
            flags = [status(features(source, p, None)) for p in probes]
            if "uncompiled" in flags:
                continue
            group = label + ("_pass" if flags == ["passed"] * 2 else "_blocked")
            p2 = all(p["parts"].get("2") == "ok" for p in probes)
            yield key, kind, source, csv_for(exam), group, p2
        if label == "public":
            for exam in read(folder / "exams.json")["exams"]:
                kind = KINDS[exam["exam_id"]]
                if kind in ("list", "battle", "tree"):
                    for sid, source in SEEDS[kind].items():
                        yield sid, kind, source, csv_for(exam), "control", False


if __name__ == "__main__":
    work = list(jobs())
    with ThreadPoolExecutor(max_workers=4) as pool:
        result = dict(pool.map(exercise, work))
    require(len(result) == len(work), "Duplicate key")
    print(json.dumps(result, sort_keys=True))
