"""V9 changes only IO when a valid count and omitted zero can be distinguished."""
from collections import Counter

from src.paths import RESULTS_DIR, RUNS
from src.probes.probe_v9 import OUT, cases, key
from src.quickcheck import read, require, validate
from src.grading.refined import PUBLIC, SAMPLE, infer, write
from src.submission_archive import V9_PATH, V9_SHA
from src.grading.task2_v2 import compare
from src.grading.task2_v7 import save_candidate, synthetic, variants

BASE = RUNS / "KHO_KHONG_NOP/DIEM_THAP/Task2_V7_0.3612.json"
DEST = RESULTS_DIR / V9_PATH


def drop_io(detail, counts):
    checks = Counter(b for b,_ in detail.get("checks", []))
    n = len(list(cases()))
    return (checks["ok"] > sum(checks.values())/2 and checks["missing_count"] > 0
            and checks["wrong_count"] > 0
            and set(checks) <= {"ok","wrong_count","missing_count","bounds"}
            and set(counts) <= {"exact","drops_zero"}
            and counts.get("exact",0) >= n and counts.get("drops_zero",0) > 0
            and sum(counts.values()) == 2*n)


def extra(code, x, detail, v7):
    tags = set(v7)
    counts = {}
    if x["kind"] == "uniq" and 2 in tags:
        cache = read(OUT / (key(code)+".json"))
        require(cache["key"] == key(code), "Changed IO fixture")
        counts = cache["counts"]
        if drop_io(detail, counts):
            tags.remove(2)
    return dict(v9=tags, checks=counts)


def collect(root):
    rows, names = infer(root)
    result = {}
    for item in read(root/"task2_error_taxonomy.json")["samples"]:
        k = item["sample_id"]
        r = rows[k]
        src = (root / item["input"]["code_file"]).read_text(encoding="utf-8-sig")
        v7 = variants(r["x"],r["detail"],r["v3"])["v7"]
        result[k] = dict(v7=v7, **extra(src,r["x"],r["detail"],v7))
        if root == SAMPLE:
            result[k]["gold"] = {names.index(n)+1 for n in item["output"]["taxonomy_error"]}
    return result, names


def report(rows,names):
    changed = [r for r in rows.values() if r["v7"]!=r["v9"]]
    return dict(n=len(rows), changed=len(changed), distinct_seeds=len({r["seed"] for r in changed if "seed" in r}),
                scores={v:compare(rows,names,v) for v in ("v7","v9")})


def main():
    sample,names = collect(SAMPLE)
    public,space = collect(PUBLIC)
    require(space==names and names[1]=="Lỗi nhập/xuất", "Label order")
    syn = synthetic(names, extra=extra)
    path = RUNS / "reproduced/task2/predictions.json"
    if not path.exists():
        path = BASE
    base = validate(read(path),set(public),2,{},names)
    output, changes = [], []
    for k,r in public.items():
        require([names[i-1] for i in sorted(r["v7"])] == base[k]["taxonomy_error"], "Baseline changed")
        if r["v7"] != r["v9"]:
            require(r["v7"]-r["v9"]=={2} and r["v9"]<r["v7"], "Unexpected label change")
            changes.append(r["checks"])
        output.append(dict(sample_id=k,output=dict(taxonomy_error=[names[i-1] for i in sorted(r["v9"])])))
    require(changes, "No new candidate")
    affected = {x["seed"] for x in syn.values() if x["v7"]!=x["v9"]}
    result = {k:report(group,names) for k,group in [
        ("sample",sample),("synthetic",syn),("simple",{k:r for k,r in syn.items() if r["mutations"]<=1}),
        ("without_affected_seeds",{k:r for k,r in syn.items() if r["seed"] not in affected})]}
    for k,r in result.items():
        print(k,r["n"],r["changed"],[(s["macro"],s["micro"]) for s in r["scores"].values()])
    result["public"] = dict(n=len(public), checks=changes,
                            sha256=save_candidate(DEST, output, set(public), 2, {}, names))
    require(result["public"]["sha256"] == V9_SHA, "Task 2 differs from the V9 public release")
    print(result["public"])
    write(OUT.parent/"task2_v9.json",result)


if __name__ == "__main__":
    main()
