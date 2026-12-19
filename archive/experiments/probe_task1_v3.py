"""Additional Task 1 cases and an operation-count experiment. Linux sandbox only."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import re
import tempfile

from src.paths import RUNS
from src.grading.improve_task13 import load_rows
from src.probes.probe_cpp import sandbox, build
from src.quickcheck import read, require
from src.grading.refined import PUBLIC, SAMPLE, write

OUT = RUNS / "improvements/probes"
REVISION = "1"
SIZES = (256, 512, 1024, 2048)


def distinct(values):
    unique = list(dict.fromkeys(values))
    return (f"{len(values)}\n" + " ".join(map(str, values)) + "\n",
            " ".join(map(str, [len(unique), *unique])))


def new_cases(kind):
    if kind == "uniq":
        for values in [[1], [-10**9], [10**9], [1, 1], [0, 0, 1, 0], [9, 8, 9, 7, 8, 6],
                       [10**9, -10**9, 0, -10**9, 10**9], [-1, -1, -1, -1, -1, -1],
                       [2, 0, 1, 0, 2, 1, 0], [4, 4, 2, 3, 2, 3, 2, 4, 8]]:
            yield distinct(values)
        for n in (99, 100, 101, 999, 1000, 1001, 9999, 10000):
            yield distinct([(i * 37) % 113 + 1 for i in range(n)])
    elif kind == "arm":
        for n in (3, 4, 5, 6, 8, 12, 152, 154, 369, 408, 1000, 1633, 1635, 8207, 8209,
                  54747, 93083, 93085, 548833, 548835, 4210818, 9800817, 24678051,
                  146511207, 472335974, 534494836, 999999990, 999999991):
            s = str(n)
            yield s+"\n", str(sum(int(c)**len(s) for c in s) == n)
    elif kind == "name":
        for a, b in [("x","y"), ("z","a"), ("ax","x"), ("aba","baa"), ("aab","bbb"),
                     ("abcdefghij","a"), ("aaaaaaaaab","b"), ("zzzzzzzzzz","zzzzzzzzzz"),
                     ("bbaa","b"), ("abca","cba"), ("zabcdefghi","z"), ("x","abcdefghij"),
                     ("aaa","aa"), ("zbbba","bb"), ("zaab","baa"), ("xx","aaa"),
                     ("aaacaa","c"), ("abcdefghij","zzzzzzzzzz")]:
            yield a+" "+b+"\n", min(a[:i]+b[:j] for i in range(1,len(a)+1) for j in range(1,len(b)+1))
    else:
        raise ValueError(kind)


def jobs(root, rows):
    for row in read(root / "task1_grading.json")["samples"]:
        k = row["sample_id"]
        x = rows[k]["x"]
        if x["multi"] or not x["compiled"] or x["counts"]["time"]:
            continue
        src = (root / row["input"]["code_file"]).read_text(encoding="utf-8-sig")
        key = sha256((REVISION + x["kind"] + src).encode()).hexdigest()
        yield k, src, x["kind"], key


# The counter is built separately without instrumentation so it cannot count itself.
COUNTER = r'''
#include <cstdio>
static unsigned long long visits;
extern "C" void __sanitizer_cov_trace_pc() { ++visits; }
__attribute__((destructor)) static void report_visits() {
    std::fprintf(stderr, "\n@VISITS %llu\n", visits);
}
'''


def operation_counts(folder):
    (folder/"counter.cpp").write_text(COUNTER)
    for cmd in [["g++", "-c", "counter.cpp", "-o", "counter.o"],
                ["g++", "-std=c++11", "-O0", "-w", "-fsanitize-coverage=trace-pc",
                 "main.cpp", "counter.o", "-o", "main"]]:
        if sandbox(folder, cmd, compile=True)[0]:
            return []
    counts = []
    for n in SIZES:
        stdin, ref = distinct(list(range(n, 0, -1)))
        rc, out = sandbox(folder, ["./main"], stdin)
        match = re.search(r"\n@VISITS (\d+)\s*$", out)
        if rc or not match or " ".join(out[:match.start()].split()) != ref:
            return []
        counts.append(int(match[1]))
    return counts


def controls():
    # Both programs implement the same specification, with different growth rates.
    code = """#include <iostream>
#include <unordered_set>
#include <vector>
int main(){
  int n, x; std::cin >> n; std::vector<int> a; std::unordered_set<int> s;
  for(int i=0;i<n;i++){
    std::cin >> x;
    CHECK_UNIQUE
  }
  std::cout << a.size();
  for(int y:a) std::cout << " " << y;
  std::cout << std::endl;
}"""
    results = {}
    for name, check in [("hash", "if(s.insert(x).second) a.push_back(x);"),
                        ("scan", "bool found=false; for(int y:a) if(y==x) found=true; if(!found) a.push_back(x);")]:
        with tempfile.TemporaryDirectory(dir="/tmp") as tmp:
            folder = Path(tmp)
            src = code.replace("CHECK_UNIQUE", check)
            require(build(folder, src)[0], "Control compilation failed")
            for stdin, ref in new_cases("uniq"):
                rc, out = sandbox(folder, ["./main"], stdin)
                require(rc == 0 and " ".join(out.split()) == ref, "Control output mismatch")
            results[name] = operation_counts(folder)
    write(OUT.parent / "controls.json", results)
    print(results, flush=True)


def collect(item):
    k, src, kind, key = item
    dest = OUT / (k+".json")
    if dest.exists() and read(dest)["key"] == key:
        return
    with tempfile.TemporaryDirectory(dir="/tmp") as tmp:
        folder = Path(tmp)
        require(build(folder, src)[0], "Compile mismatch " + k)
        checks = list(new_cases(kind))
        results = []
        for flags in (None, "-O2"):
            if flags:
                rc, _ = sandbox(folder, ["g++", "-std=c++11", flags, "-w", "main.cpp", "-o", "main"], compile=True)
                if rc:
                    break
            passed = []
            for stdin, ref in checks:
                rc, out = sandbox(folder, ["./main"], stdin)
                passed.append("stop" if rc else "ok" if " ".join(out.split()) == ref else "wrong")
                if passed.count("stop") >= 2 and rc in (124, 137, 152, -9, -24):
                    break
            results.append(passed)
        counts = operation_counts(folder) if kind == "uniq" else []
        write(dest, dict(key=key, checks=results, visits=counts, n=len(checks)))


if __name__ == "__main__":
    controls()
    items = [i for root in (SAMPLE, PUBLIC) for i in jobs(root, load_rows(root)[0])]
    with ThreadPoolExecutor(max_workers=6) as pool:
        for i,_ in enumerate(pool.map(collect, items), 1):
            if i % 40 == 0 or i == len(items):
                print(i, "/", len(items), flush=True)
