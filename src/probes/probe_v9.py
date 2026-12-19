"""Isolate an apparent missing count from an error on the distinct values. WSL only."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import re
import tempfile

from src.paths import RUNS
from src.probes.probe_cpp import build, sandbox
from src.quickcheck import read, require
from src.grading.refined import PUBLIC, SAMPLE, infer, write
from src.grading.task2_v7 import SYN, synthetic, variants

OUT = RUNS / "v9/io"
REVISION = "uniq-v2"


def cases():
    # No input value can accidentally match the expected count.
    for seq in [(0,), (0,0), (0,1), (0,1,0), (0,0,1,1), (2,1,0,2),
                (0,1,2,3,2,1,0), (1,0,1,2,0,3,4,4), (4,4,0,2,0,2,3,4)]:
        for offset in (31, 71):
            yield [offset+v for v in seq]


def with_zero():
    for vals in cases():
        yield [0 if x == min(vals) else x for x in vals]


def classify_output(values, stdout):
    tokens = stdout.split()
    if not tokens or not all(re.fullmatch(r"-?\d{1,12}", x) for x in tokens):
        return "other"
    numbers = list(map(int, tokens))
    if numbers[0] != len(numbers)-1:
        return "no_header"
    if not all(x in values for x in numbers[1:]):
        return "other"
    if 0 in values and numbers[1:] == [x for x in dict.fromkeys(values) if x != 0]:
        return "drops_zero"
    return "exact" if numbers[1:] == list(dict.fromkeys(values)) else "structured"


def key(code):
    return sha256((REVISION+code).encode()).hexdigest()


def run_code(code, paired=False):
    with tempfile.TemporaryDirectory(dir="/tmp") as tmp:
        folder = Path(tmp)
        if not build(folder, code)[0]:
            return {"compile_failure":1}
        kinds = Counter()
        for vals in [*cases(), *(with_zero() if paired else [])]:
            stdin = f"{len(vals)}\n" + " ".join(map(str,vals)) + "\n"
            rc, out = sandbox(folder, ["./main"], stdin)
            kinds[classify_output(vals,out) if not rc else "runtime_failure"] += 1
            if kinds["runtime_failure"] >= 2:
                break
        return kinds


def collect(code):
    dest = OUT / (key(code)+".json")
    if not dest.exists():
        write(dest, {"key":key(code), "counts":run_code(code, paired=True)})


def controls():
    template = """#include <iostream>
#include <vector>
using namespace std;
int main(){
    int n; cin>>n; vector<int> out;
    for(int i=0;i<n;i++){
        int x;cin>>x; bool seen=false;
        for(int y:out) if(x==y) seen=true;
        if(!seen && KEEP) out.push_back(x);
    }
    HEADER
    for(int v:out) cout<<v<<" ";
}"""
    result = {}
    for omit in (False, True):
        for wrong in (False, True):
            src = template.replace("KEEP","i>0" if wrong else "true")
            src = src.replace("HEADER","" if omit else 'cout<<out.size()<<" ";')
            counts = run_code(src)
            if omit:
                require(not counts.get("exact") and not counts.get("structured"), "False count detection")
            else:
                require(counts["exact"]+counts["structured"] == len(list(cases())), "Header missed")
            result[f"omit_{omit}_wrong_{wrong}"] = counts
    for omit in (False, True):
        src = template.replace("KEEP","x!=0")
        src = src.replace("HEADER","" if omit else 'cout<<out.size()<<" ";')
        counts = run_code(src, paired=True)
        n = len(list(cases()))
        if omit:
            require(counts["no_header"]+counts["other"] == 2*n, "Missing count misdiagnosed")
        else:
            require(counts == {"exact":n, "drops_zero":n}, "Dropped zero misdiagnosed")
        result[f"omit_{omit}_zero_bug"] = counts
    return result


def targets(root):
    rows, names = infer(root)
    for row in read(root / "task2_error_taxonomy.json")["samples"]:
        r = rows[row["sample_id"]]
        if r["x"]["kind"] == "uniq" and 2 in variants(r["x"],r["detail"],r["v3"])["v7"]:
            yield (root / row["input"]["code_file"]).read_text(encoding="utf-8-sig")


if __name__ == "__main__":
    write(OUT.parent / "controls.json",controls())
    names = read(SAMPLE/"label_space.json")["taxonomy_error"]
    data = synthetic(names, extra=lambda code,x,d,a:{"kind":x["kind"]})
    items = [*targets(SAMPLE), *targets(PUBLIC)]
    items += [(SYN/"programs"/(k+".cpp")).read_bytes().decode("utf8") for k,r in data.items()
              if r["kind"] == "uniq" and 2 in r["v7"]]
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(collect, set(items)))
    print("Checked inputs",len(items),flush=True)
