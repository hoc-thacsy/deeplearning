"""Measure Task 1 V6 boundary and performance credit on persistent execution failures."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from src.experiments.package_trials import publish
from src.experiments.task1_v6 import GCC11, STABLE, load_evidence, metrics
from src.grading.refined import write
from src.models.joint_llm import PRIVATE
from src.paths import RELEASE, RESULTS_DIR, RUNS, SAMPLE
from src.probes.probe_cpp import build, sandbox
from src.quickcheck import read, require, validate
from src.submission_archive import digest
from src.tasks.task1_v4 import qwk_upper_bound
from src.verify_submissions import BASE_1105, files_1105

OUT = RUNS / "experiments/task1_v7"
DEST = RESULTS_DIR / "NOP_BAI/02_THU_NGHIEM/Task1_V7"
END = {"silent", "crash", "bounds", "time", "timeout", "overflow", "zero", "pointer", "null"}


def challenges(kind):
    if kind == "arm":
        return ["1\n", "5\n", "8208\n", "999999997\n", "1000000000\n"]
    if kind == "name":
        return [v+"\n" for v in ("a b", "z a", "amy johnson", "z abcdefghij",
                                 "zabacdefgh a", "zzzzzzzzzz zzzzzzzzzz")]
    if kind == "uniq":
        arrays = [[-10**9], [10**9], [4, 5, 5, 0, -1, 3, 4], [9]*10000, list(range(10000, 0, -1))]
        return [str(len(a))+"\n"+" ".join(map(str,a))+"\n" for a in arrays]
    raise ValueError(kind)


def no_result(record):
    x = record["x"]
    if not x["compiled"] or x["multi"] or x["blank"]:
        return False
    normal = x["raw"].get("tests", [])
    retried = record["retry"].get("results", [])
    checked = [reason for reason, _ in record["detail"].get("checks", [])]
    return (len(normal) >= 3 and len(retried) >= 2 and len(checked) >= 2
            and all(set(group) <= END for group in (normal, retried, checked)))


def proposal(first, second):
    if not no_result(first) or not no_result(second):
        return None
    # A trial with any usable response, even an incorrect one, is excluded.
    # load_evidence stores the provided base rubric as v5, here both use submitted V6.
    rubric = first["v5"]
    if first["x"]["kind"] != second["x"]["kind"]:
        return None
    if rubric[4] and not any(rubric[1:4]):
        return "complexity"
    if rubric[3] == 1 and all(set(x["x"]["raw"]["tests"]) == {"time"} for x in (first, second)):
        return "edge_case"
    return None


def confirm(item):
    kind, source = item
    with TemporaryDirectory(dir="/tmp") as tmp:
        folder = Path(tmp)
        if not build(folder, source)[0]:
            return []
        answers = []
        for stdin in challenges(kind):
            rc, out = sandbox(folder, ["./main"], stdin)
            answers.append(("timeout" if rc in (124, -9, -24, 137, 152) else "crash")
                           if rc else "output" if out.strip() else "silent")
        return answers


def decide(action, checks):
    return bool(checks) and ((action == "complexity" and set(checks) <= {"silent","crash"})
                            or (action == "edge_case" and set(checks) == {"timeout"}))


def evaluate(root, pool):
    public = root == RELEASE
    rows = read(root/"task1_grading.json")["samples"]
    limits = {d["name"]:d["range"][1] for d in read(root/"label_space.json")["rubric"]["dimensions"]}
    path = files_1105()[0] if public else OUT.parent/"task1_v6/sample.json"
    expected = BASE_1105[0][3] if public else read(OUT.parent/"task1_v6/report.json")["sample"]["v6_sha256"]
    require(digest(path) == expected, "Wrong V6 file")
    old = validate(read(path), {r["sample_id"] for r in rows}, 1, limits, {})
    evidence = [load_evidence(cache, root, rows, old) for cache in (GCC11, RUNS)]
    unstable = {k for cc in ("gcc11", "gcc15") for k, flags in
                read(STABLE/(cc+"_checks.json")).items() if not all(flags)}
    proposed = {k:p for k in old if k not in unstable and (p := proposal(*(a[k] for a in evidence)))}
    probes = [(evidence[0][k]["x"]["kind"], evidence[0][k]["source"]) for k in proposed]
    checks = dict(zip(proposed, pool.map(confirm, probes), strict=True))
    repeats = dict(zip(proposed, pool.map(confirm, probes), strict=True))
    changed = {k:dim for k,dim in proposed.items()
               if checks[k] == repeats[k] and decide(dim, checks[k])}
    new = old.copy()
    for k,dim in changed.items():
        require(not any(cache[k]["x"]["multi"] for cache in evidence), "Unexpected multi-problem edit")
        prev = old[k]
        require(prev["rubric"][dim] == 1, "Expected original credit")
        new[k] = dict(rubric=dict(prev["rubric"], **{dim:0}), total_score=prev["total_score"]-1)
    payload = [dict(sample_id=k,output=r) for k,r in new.items()]
    require(validate(payload,set(old),1,limits,{}) == new, "Invalid candidate")
    target = OUT / ("predictions.json" if public else "sample.json")
    require(not target.exists() or read(target)==payload, "Different trial at target path")
    write(target, payload, prediction=True)
    summary = dict(baseline_sha256=expected, n=len(rows), sha256=digest(target), proposed=len(proposed),
                   changed=len(changed), adjustment=Counter(changed.values()),
                   probes=Counter(t for trial in (checks, repeats) for runs in trial.values() for t in runs),
                   repeated_exact=sum(checks[k] == repeats[k] for k in checks))
    if public:
        points = [[v["total_score"] for v in rows.values()] for rows in (old,new)]
        summary.update(conditional_qwk_upper=qwk_upper_bound(*points, displayed=float(BASE_1105[0][1])),
                       public_score=None)
        write(OUT/"checks.json", dict(proposed=proposed, checks=checks, repeats=repeats, changes=changed))
    else:
        summary.update(v6=metrics(rows,old), v7=metrics(rows,new))
    return summary


def main():
    require(not PRIVATE, "Expected public data")
    with ThreadPoolExecutor(max_workers=4) as pool:
        sample = evaluate(SAMPLE, pool)
        public = evaluate(RELEASE, pool)
    write(OUT/"report.json", dict(sample=sample, public=public))
    if public["changed"]:
        publish(DEST, {"predictions.json": (OUT/"predictions.json").read_bytes()})
    print(sample, public)


if __name__ == "__main__":
    main()
