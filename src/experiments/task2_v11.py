"""V11: test input prompts and isolated conditional mistakes in list P3.

Only the two Task 2 V10 caches, Task 2 sample labels and synthetic mutations
are used. Never infer labels from a public ID or use feedback.
"""
from argparse import ArgumentParser
from collections import Counter
from contextlib import contextmanager
from hashlib import sha256
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from src.experiments import task2_v10 as v10
from src.grading.evidence import features
from src.grading.refined import refine, write
from src.grading.task2_v2 import classify, compare
from src.grading.task2_v7 import variants
from src.models.joint_llm import clean, KINDS
from src.paths import RELEASE, RUNS, SAMPLE
from src.probes import probe_cpp as cpp, probe_v9
from src.probes.detail_probes import extra_cases, signature
from src.probes.synthetic_data_generator import ALGO, IO, LOGIC, STYLE, NAMES, SEEDS, function_span
from src.probes.task2_warnings import digest as warning_key
from src.quickcheck import read, require, validate
from src.submission_archive import digest
from src.tasks.task2_v9 import drop_io

ROOT = RUNS / "experiments"
OUT = ROOT / "task2_v11"
BASE = ROOT / "stability/task2/predictions.json"
BASE_SHA = "1607ed4d6a3adfea1797999b2f3aaa2eb1783d6273b8c84916d6193f5fb045a8"
RULES = ("prompt", "condition")
PROMPT = re.compile(r'\bcout\s*<<\s*"(Input [A-Za-z ]+: )"\s*;')
# One local edit inside a simple conditional, with no other P3 edits.
TEST = re.compile(r'\bif\s*\((?:[^()]|\([^()]*\))*\)\s*(;?)')


@contextmanager
def toolchain(usr):
    """Supply an alternate read-only /usr to the same Bubblewrap sandbox."""
    if usr is None:
        yield
        return
    require((usr/"bin/g++").exists(), "Missing GCC 11 toolchain")
    def run(argv, **options):
        start = argv.index("--ro-bind") + 1
        require(argv[0] == cpp.BWRAP and argv[start:start+2] == ["/usr", "/usr"], "Sandbox changed")
        argv = list(argv)
        argv[start] = str(usr.resolve())
        return subprocess.run(argv, **options)
    original = cpp.subprocess
    try:
        cpp.subprocess = SimpleNamespace(run=run, STDOUT=subprocess.STDOUT, TimeoutExpired=subprocess.TimeoutExpired)
        yield
    finally:
        cpp.subprocess = original


def prompt(code):
    body = clean(code)
    markers = list(PROMPT.finditer(body))
    if len(markers) == 1 and re.search(r"\bcin\s*>>", body[markers[0].end():]):
        return markers[0][1]


def inputs(kind):
    yield from cpp.cases(kind)
    yield from extra_cases(kind)
    if kind == "name":
        yield from v10.FRESH
    elif kind == "uniq":
        for values in (*probe_v9.cases(), *probe_v9.with_zero()):
            distinct = list(dict.fromkeys(values))
            yield f"{len(values)}\n" + " ".join(map(str, values))+"\n", " ".join(map(str, [len(distinct), *distinct]))
    else:
        for value in ("3", "4", "8", "1012", "8209", "548835"):
            yield value+"\n", str(sum(int(v)**len(value) for v in value) == int(value))


def prompt_only(code, kind):
    prefix = prompt(code)
    if prefix is None:
        return False
    with TemporaryDirectory(dir="/tmp") as tmp:
        folder = Path(tmp)
        if not cpp.build(folder, code)[0]:
            return False
        for stdin, expected in inputs(kind):
            rc, text = cpp.sandbox(folder, ["./main"], stdin)
            if rc or not text.startswith(prefix) or " ".join(text[len(prefix):].split()) != expected:
                return False
    return True


def edit_condition(code):
    try:
        start, end = function_span(code, "prob3")
    except (ValueError, IndexError):
        return None
    candidates = []
    for m in TEST.finditer(code, start, end):
        if m[1] and re.match(r"\s*\{", code[m.end():]):
            candidates.append((m.start(1), m.end(1), ""))
        elif not m[1]:
            signs = list(re.finditer(r"(?<!<)<(?![<=])", m[0]))
            if len(signs) == 1:
                pos = m.start() + signs[0].start()
                candidates.append((pos, pos+1, ">"))
    if len(candidates) == 1:
        lo, hi, replacement = candidates[0]
        return code[:lo] + replacement + code[hi:]


def age_outputs(code):
    """Run P3 on five possible maxima under two age distributions, with fresh nodes."""
    source, opts = cpp.harness("list", code, "unused.csv")
    token = "(j==3?80:50)"
    if "3" not in opts or source.count(token) != 1:
        return None
    source = source.replace(token, '(j==argv[2][0]-48?90:(argv[2][1]==49?25+j:60-j))')
    found = []
    with TemporaryDirectory(dir="/tmp") as tmp:
        folder = Path(tmp)
        if not cpp.build(folder, source)[0]:
            return None
        for mode in (0, 1):
            for position in range(5):
                rc, text = cpp.sandbox(folder, ["./main", "3", f"{position}{mode}"])
                match = re.fullmatch(r"@A ([A-E])", text.strip())
                if rc or not match:
                    return None
                found.append(match[1])
    return "".join(found)


def isolated_condition(code):
    edited = edit_condition(code)
    if not edited:
        return False
    old = age_outputs(code)
    want = "ABCDE"*2
    return bool(old and sum(a != b for a,b in zip(old, want)) >= 5 and age_outputs(edited) == want)


def trial(code, probe, detail, base):
    kind = probe["kind"]
    p = probe.get("parts", {})
    if probe["compile"] and not detail.get("probe_error"):
        if (kind in ("arm", "name", "uniq") and base == {IO}
                and probe.get("tests") == ["format"]*len(list(cpp.cases(kind)))
                and [v for v,_ in detail.get("checks", [])] ==
                ["format"]*(len(list(cpp.cases(kind))) + len(list(extra_cases(kind))))
                and prompt_only(code, kind)):
            return "prompt", set()
        if (kind == "list" and base - {STYLE} == {ALGO} and not detail.get("issues")
                and not any(detail.get("fields", {}).values()) and not p.get("limited")
                and all(p.get(i) == [1,1,1] for i in "1567")
                and [p.get(i) for i in "234"] == ["ok","wrong","ok"]
                and isolated_condition(code)):
            return "condition", (base - {ALGO}) | {LOGIC}
    return None, base


def baseline(root, code, ev, review=None):
    probe, d, w = ev["probe"], ev["detail"], ev["warnings"]
    x = features(code, probe, [0]*7)
    if review is not None:
        x["review"] = review
    tags = variants(x, d, refine(code, x, w, d, classify(code, x, w)))["v7"]
    if x["kind"] == "uniq" and IO in tags:
        key = probe_v9.key(code)
        cache = read(root/"v9/io"/(key+".json"))
        require(cache["key"] == key, "Stale IO cache")
        if drop_io(d, cache["counts"]):
            tags.remove(IO)
    return v10.revise(code, x["kind"], d, tags)


def record(code, ev, base):
    rule, after = trial(code, ev["probe"], ev["detail"], base)
    return dict(v10=base, v11=after, rule=rule, kind=ev["probe"]["kind"],
                **{name: after if name == rule else base for name in RULES})


def real(root, split, old=None):
    rows = {}
    require(read(split/"label_space.json")["taxonomy_error"] == NAMES, "Wrong labels")
    for item in read(split/"task2_error_taxonomy.json")["samples"]:
        k, inp = item["sample_id"], item["input"]
        filename = k + ".json"
        code = (split/inp["code_file"]).read_text(encoding="utf-8-sig")
        probe = read(root/"rl/tests"/filename)
        detail = read(root/"refined/probes"/filename)
        warn = read(root/"task2_v2/warnings"/filename)
        require(k not in rows and probe["kind"] == KINDS[inp["exam_id"]] and warn["key"] == warning_key(code)
                and detail["key"] == signature(code, probe["kind"]), "Stale evidence")
        ev = dict(probe=probe, detail=detail, warnings=warn["warnings"])
        if old is None:
            review = root/"rl/review"/filename
            # Only the second-pass index enters the taxonomy rules.
            base = baseline(root, code, ev, read(review)["index"] if review.exists() else None)
        else:
            base = {NAMES.index(n)+1 for n in old[k]["taxonomy_error"]}
        rows[k] = record(code, ev, base)
        if old is None:
            rows[k]["gold"] = {NAMES.index(n)+1 for n in item["output"]["taxonomy_error"]}
    return rows


def generated(root):
    folder = root/"v5/synthetic"
    dataset = read(folder/"dataset.json")
    require(dataset["labels"] == NAMES, "Wrong synthetic labels")
    rows = {}
    for item in dataset["rows"]:
        k = item["id"]
        raw = (folder/"programs"/(k+".cpp")).read_bytes()
        require(sha256(raw).hexdigest() == item["sha256"] and k not in rows, "Stale synthetic source")
        code, ev = raw.decode(), item["evidence"]
        rows[k] = dict(**record(code, ev, baseline(root, code, ev)), seed=item["seed"],
                       gold=set(item["labels"]), mutations=len(item["mutations"]))
    return rows


def score(rows):
    shifts = [r for r in rows.values() if r["rule"]]
    return dict(n=len(rows), changes=Counter(r["rule"] for r in shifts),
                corrected=sum(r["v11"] == r["gold"] for r in shifts),
                harmed=sum(r["v10"] == r["gold"] for r in shifts),
                scores={v:compare(rows,NAMES,v) for v in ("v10", *RULES, "v11")})


def sensitivity(rows):
    out = {}
    for seed in sorted({r["seed"] for r in rows.values()}):
        group = {k:r for k,r in rows.items() if r["seed"] != seed}
        a,b = [compare(group,NAMES,v) for v in ("v10","v11")]
        out[seed] = {f:round(b[f]-a[f],5) for f in ("macro","micro")}
    return out


def controls():
    """These controls check identification of the cause, not instructor label choices."""
    results = {}
    for kind, seed in (("arm","armA"), ("uniq","uniqB"), ("name","nameB")):
        code = SEEDS[kind][seed]
        pos = function_span(code, "main")[0]
        for suffix, extra, expected in (("prompt", "", True), ("extra_text", 'cout<<"Result: ";', False)):
            variant = code[:pos] + 'cout<<"Input data: ";' + extra + code[pos:]
            results[seed+"_"+suffix] = prompt_only(variant, kind) == expected
    for seed, start, final in (("listA", "if(age(p->general)>age(best)) best=p->general;", "return best;"),
                               ("listB", "if(a1>a2) oldest=cur;", "return oldest->general;")):
        code = SEEDS["list"][seed]
        condition, action = start.split(" ", 1)
        modified = code.replace(start, condition+"; {"+action+"}")
        require(modified != code and final in modified, "Changed synthetic template")
        results[seed+"_semicolon"] = isolated_condition(modified)
        results[seed+"_second_fault"] = not isolated_condition(modified.replace(final, "return head->general;"))
    require(all(results.values()), "Control failure: "+str([k for k,v in results.items() if not v]))
    return results


def check_metrics(report, expected):
    for key in ("sample", "synthetic", "simple"):
        scores = report[key]["scores"]
        require(scores["v10"] == expected[key]["scores"]["v10"], "V10 baseline mismatch: "+key)
        require(not report[key]["harmed"], "Lost exact label set")
        for variant in (*RULES, "v11"):
            for metric in ("macro", "micro"):
                require(scores[variant][metric] >= scores["v10"][metric], "Regression in "+key)
    require(all(d["macro"] >= 0 and d["micro"] >= 0 for d in report["leave_one_seed_out"].values()),
            "Regression without one seed")
    require(report["sample"]["scores"]["prompt"]["macro"] > report["sample"]["scores"]["v10"]["macro"]
            and report["synthetic"]["scores"]["condition"]["macro"] > report["synthetic"]["scores"]["v10"]["macro"],
            "Insufficient evidence")


def evaluate(root, ids):
    with TemporaryDirectory(dir="/tmp") as tmp:
        status, version = cpp.sandbox(Path(tmp), ["g++", "-dumpfullversion"], compile=True)
    require(not status, "Could not verify compiler")
    expected = read(root/"experiments/task2_v10/metrics.json")
    checks = controls()
    sample = real(root, SAMPLE)
    syn = generated(root)
    report = dict(compiler=version.strip(), controls=checks, sample=score(sample), synthetic=score(syn),
                  simple=score({k:r for k,r in syn.items() if r["mutations"] <= 1}),
                  leave_one_seed_out=sensitivity(syn),
                  affected_seeds=sorted({r["seed"] for r in syn.values() if r["rule"]}))
    check_metrics(report, expected)
    candidate = root/"experiments/task2_v10/rebuilt/predictions.json"
    require(digest(candidate) == expected["public"]["candidate_sha256"], "Wrong public V10")
    old = validate(read(candidate), ids, 2, {}, NAMES)
    public = real(root, RELEASE, old)
    report["public_v10_sha256"] = digest(candidate)
    report["proposed"] = Counter(r["rule"] for r in public.values() if r["rule"])
    return report, public


def consensus(primary, other):
    require(primary.keys() == other.keys(), "Different public releases")
    selected = {}
    reasons = Counter()
    for k, row in primary.items():
        twin = other[k]
        if row["rule"] and all(row[f] == twin[f] for f in ("rule","v10","v11","kind")):
            reasons[row["rule"]+"_"+row["kind"]] += 1
            selected[k] = row["v11"]
        else:
            selected[k] = row["v10"]
    return selected, reasons


def run(usr):
    require(digest(BASE) == BASE_SHA, "Wrong stability baseline")
    ids = {r["sample_id"] for r in read(RELEASE/"task2_error_taxonomy.json")["samples"]}
    require(len(ids) == 328, "Wrong Task 2 release")
    before = validate(read(BASE), ids, 2, {}, NAMES)
    gcc11 = ROOT/"gcc11"
    require((gcc11/"evidence_inputs.sha256").read_bytes() == (RUNS/"evidence_inputs.sha256").read_bytes(),
            "Input stamp mismatch")
    report = dict(protocol_sha256=digest(Path(__file__)), baseline_sha256=BASE_SHA, public_score=None,
                  prompt_cases={k:len(list(inputs(k))) for k in ("name","arm","uniq")}, age_cases=10)
    with toolchain(usr):
        report["gcc11_cache"], primary = evaluate(gcc11, ids)
    report["gcc15_cache"], secondary = evaluate(RUNS, ids)
    if usr is not None:
        require(report["gcc11_cache"]["compiler"].startswith("11."), "Expected GCC 11")
    require(report["gcc11_cache"]["public_v10_sha256"] == BASE_SHA, "Stability baseline differs")
    selected, reasons = consensus(primary, secondary)
    output = []
    for k, old in before.items():
        if selected[k] == primary[k]["v10"]:
            new = old
        else:
            new = dict(taxonomy_error=[NAMES[i-1] for i in sorted(selected[k])])
        output.append(dict(sample_id=k, output=new))
    mapped = validate(output, ids, 2, {}, NAMES)
    changes = sum(before[k] != mapped[k] for k in ids)
    require(changes == sum(reasons.values()) and changes, "No stable changes or inconsistent output")
    path = OUT/"predictions.json"
    write(path, output, prediction=True)
    require(validate(read(path), ids, 2, {}, NAMES) == mapped and digest(BASE) == BASE_SHA, "Changed output")
    report["public"] = dict(n=len(ids), changed=changes, changes=reasons, sha256=digest(path),
                            labels_before=sum(len(v["taxonomy_error"]) for v in before.values()),
                            labels_after=sum(len(v["taxonomy_error"]) for v in mapped.values()))
    write(OUT/"report.json", report)
    for label in ("gcc11_cache","gcc15_cache"):
        trial_report = report[label]
        for group in ("sample","synthetic","simple"):
            m = trial_report[group]["scores"]
            print(label, trial_report["compiler"], group, [(m[v]["macro"],m[v]["micro"]) for v in ("v10","v11")])
    print(report["public"])


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--gcc11-usr", type=Path, default=os.environ.get("TASK2_GCC11_USR"),
                        help="Read-only /usr for GCC 11 probes. Default uses host GCC for fresh probes in both runs.")
    run(parser.parse_args().gcc11_usr)
