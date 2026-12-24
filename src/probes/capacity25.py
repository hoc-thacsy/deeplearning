"""Stress length and distinct count separately. Output behaviour cannot determine hidden labels."""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from src.probes.probe_cpp import sandbox
from src.probes.round17 import encode
from src.probes.detail_probes import explain
from src.quickcheck import require

SIZES = (100, 1000, 1001, 10000)


def cases(n):
    require(n in SIZES, "Unknown panel size")
    yield "few", [1 + (i % 7) for i in range(n)]
    yield "last", [1] * (n - 1) + [2]
    yield "zero", [1] * (n - 1) + [0]
    yield "distinct", list(range(n, 0, -1))


def controls():
    # Same prefix kept by a capped buffer and a faulty iteration limit without that buffer.
    declarations = {
        "correct": "for(int i=0;i<n;i++) {int x; std::cin>>x; add(x);}",
        "capacity1000": "int a[1000],used=0; for(int i=0;i<n;i++){int x;std::cin>>x;if(used<1000)a[used++]=x;} for(int i=0;i<used;++i)add(a[i]);",
        "capacity8": "int a[8],used=0; for(int i=0;i<n;i++){int x;std::cin>>x;if(used<8)a[used++]=x;} for(int i=0;i<used;++i)add(a[i]);",
        "loop1000": "for(int i=0;i<n && i<1000;i++){int x;std::cin>>x;add(x);}",
        "zero_skipped": "for(int i=0;i<n;i++){int x;std::cin>>x;if(x!=0)add(x);}",
    }
    for name, body in declarations.items():
        yield name, """#include <iostream>
#include <set>
#include <vector>
int main(){
    int n;std::cin>>n;
    std::set<int> seen;
    std::vector<int> result;
    auto add=[&](int v){if(seen.insert(v).second)result.push_back(v);};
""" + body + """
    std::cout<<result.size();
    for(int x:result)std::cout<<" "<<x;
}
"""


def test(job):
    key, src = job
    results = []
    with TemporaryDirectory(dir="/tmp") as tmp:
        folder = Path(tmp)
        (folder / "main.cpp").write_text(src, encoding="utf8")
        for opt in ("-O0", "-O2"):
            code, _ = sandbox(
                folder, ["g++", "-std=c++11", opt, "-w", "main.cpp", "-o", "main"], compile=True
            )
            require(code == 0, "Compile failed")
            run = {}
            for n in SIZES:
                entry = run[n] = {}
                for label, values in cases(n):
                    stdin = encode("uniq", values)
                    expected = list(dict.fromkeys(values))
                    ref = " ".join(map(str, [len(expected), *expected]))
                    rc, out = sandbox(folder, ["./main"], stdin)
                    state = "runtime" if rc else explain("uniq", stdin, ref, out)
                    entry[label] = (state, sha256(" ".join(out.split()).encode()).digest())
            results.append(run)
    return key, results


def verdict(runs):
    if runs[0] != runs[1]:
        return "unstable"
    outcomes = {n: {row[0] for row in results.values()} for n, results in runs[0].items()}
    if any("runtime" in states for states in outcomes.values()):
        return "runtime"
    if outcomes[100] != {"ok"}:
        return "fails_small"
    if outcomes[10000] != {"ok"}:
        return "fails_large"
    if any(states != {"ok"} for states in outcomes.values()):
        return "fails_middle"
    return "passed"


def compare(programs):
    fixtures = dict(controls())
    require(len(programs) == 12 and not set(programs) & fixtures.keys(), "Unexpected cohort")
    with ThreadPoolExecutor(4) as pool:
        result = dict(pool.map(test, (fixtures | programs).items()))
    require(result["capacity1000"] == result["loop1000"], "Counterexample no longer equivalent")
    checks = {name: verdict(result[name]) for name in fixtures}
    require(
        checks
        == dict(
            correct="passed",
            capacity1000="fails_large",
            loop1000="fails_large",
            capacity8="fails_small",
            zero_skipped="fails_small",
        ),
        "Failed controls",
    )
    profiles = Counter(verdict(result[k]) for k in programs)
    by_case = {
        str(n): {
            label: Counter(
                (
                    result[k][0][n][label][0]
                    if result[k][0][n][label] == result[k][1][n][label]
                    else "unstable"
                )
                for k in programs
            )
            for label, _ in cases(n)
        }
        for n in SIZES
    }
    return dict(
        sizes=SIZES,
        panel_count=4,
        optimizations=["-O0", "-O2"],
        controls=checks,
        identical_capped_and_iteration_outputs=True,
        public=profiles,
        by_case=by_case,
    )
