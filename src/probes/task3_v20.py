"""Distinguish the count, retained values and adjacency errors using small valid arrays."""

from itertools import groupby
from pathlib import Path
from random import Random
import re
from tempfile import TemporaryDirectory

from src.models.joint_llm import clean
from src.probes.probe_cpp import sandbox
from src.probes.round17 import encode
from src.quickcheck import require

PRIMARY = (
    (7,),
    (7, 7),
    (7, 6),
    (7, 6, 7),
    (7, 7, 6),
    (6, 7, 7),
    (4, 9, 4, 8, 9),
    (1, 2, 3, 1),
    (3, 2, 1),
    (10, 15, 10, 15, 10, 15),
    (59, 27, 36, 49, 23, 59),
    (16, 16, 16, 16),
)
SEED = 201226
ASSIGN = re.compile(r"\bif\s*\(\s*(\w+)\s*\[\s*(\w+)\s*\]\s*=\s*\1\s*\[\s*\2\s*\+\s*1\s*\]\s*\)")


def holdout():
    rng = Random(SEED)
    for _ in range(4):
        a, b, c = rng.sample(range(20, 90), 3)
        yield from [(a, b, c), (b, b, a), (b, a, b), (a, b, a, c, c), (c, c, b, c, a, b), (a,) * 5]


def predictions(values):
    unique = list(dict.fromkeys(values))
    adjacent = [x for x, _ in groupby(values)]
    return {
        "correct": [len(unique), *unique],
        "missing_count": unique,
        "count_then_drop_first": [len(unique), *unique[1:]],
        "first_only": [values[0]],
        "glued_raw": [int(str(len(values)) + str(values[0])), *values[1:]],
        "adjacent_only": [len(adjacent), *adjacent],
        "zero_stream": [0] * (len(values) - 1),
        "unchanged": [len(values), *values],
    }


def classify(cases, observed):
    """Require a unique explanation for the entire panel, not just a single example."""
    require(len(cases) == len(observed) > 0, "Incomplete run")
    compatible = None
    for values, output in zip(cases, observed, strict=True):
        matches = {why for why, want in predictions(values).items() if want == output}
        compatible = matches if compatible is None else compatible & matches
    return next(iter(compatible)) if len(compatible) == 1 else None


def observe(folder, cases):
    observations = []
    for values in cases:
        rc, out = sandbox(folder, ["./main"], encode("uniq", values))
        if rc or len(out) > 256 or any(not re.fullmatch(r"[0-9]{1,10}", t) for t in out.split()):
            return
        observations.append(list(map(int, out.split())))
    return classify(cases, observations)


def probe(source):
    with TemporaryDirectory(dir="/tmp") as temp:
        folder = Path(temp)
        (folder / "main.cpp").write_text(source, encoding="utf8")
        agreed = None
        for mode in ("-O0", "-O2"):
            rc, warnings = sandbox(
                folder,
                [
                    "g++",
                    "-std=c++11",
                    mode,
                    "-Wall",
                    "-fsanitize=undefined",
                    "-fno-sanitize-recover=all",
                    "main.cpp",
                    "-o",
                    "main",
                ],
                compile=True,
            )
            require(rc in (0, 1) and "Killed signal" not in warnings, "Compiler unavailable")
            if rc:
                return
            result = observe(folder, PRIMARY)
            if result is None or (agreed and agreed != result):
                return
            if result == "zero_stream":
                if "[-Wparentheses]" not in warnings or len(ASSIGN.findall(clean(source))) != 1:
                    return
                # The assigned right-hand value controls the branch.
                for pair in ((7, 0), (0, 7), (6, 0), (0, 6)):
                    rc, out = sandbox(folder, ["./main"], encode("uniq", pair))
                    if rc or not out.split() or (pair[1] == 0) != (out.split()[-1] == "1"):
                        return
            if observe(folder, tuple(holdout())) != result:
                return
            agreed = result
        return agreed


def controls():
    """Known C++ implementations, including near misses where editing would be wrong."""
    common = """
#include <iostream>
#include <vector>
#include <algorithm>
using namespace std;
int main(){
    int n; cin>>n;
    vector<int> a(n), distinct;
    for(int &x:a){
        cin>>x;
        if(find(distinct.begin(),distinct.end(),x)==distinct.end())distinct.push_back(x);
    }
"""
    for expected, body in [
        ("correct", 'cout<<distinct.size(); for(int v:distinct)cout<<" "<<v;'),
        ("missing_count", 'for(int v:distinct)cout<<v<<" ";'),
        (
            "count_then_drop_first",
            'cout<<distinct.size(); for(size_t i=1;i<distinct.size();++i)cout<<" "<<distinct[i];',
        ),
        ("first_only", "cout<<a.front();"),
        ("glued_raw", 'cout<<n; for(int v:a)cout<<v<<" ";'),
        (
            "adjacent_only",
            'auto stop=unique(a.begin(),a.end()); cout<<(stop-a.begin()); for(auto i=a.begin();i!=stop;++i)cout<<" "<<*i;',
        ),
        ("unchanged", 'cout<<n; for(int v:a)cout<<" "<<v;'),
        ("zero_stream", 'for(int k=0;k+1<n;k++){if(a[k]=a[k+1]) cout<<"0 "; else cout<<"1 ";}'),
        (None, 'for(int k=1;k<n;k++)cout<<"0 ";'),
        (
            None,
            'cout<<distinct.size(); sort(distinct.begin(),distinct.end()); for(int v:distinct)cout<<" "<<v;',
        ),
    ]:
        yield expected, common + body + "return 0;}"
