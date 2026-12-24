"""Independent C++ fixtures and exact competing hypotheses for three short assignments."""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from random import Random
from functools import lru_cache

from src.grading.refined import write
from src.models.joint_llm import PRIVATE, KINDS
from src.paths import SAMPLE, RELEASE, RUNS
from src.probes.diagnostics25 import OUT
from src.probes.loop24 import test
from src.probes.paired24 import oracle, KINDS_SINGLE
from src.probes.round17 import encode
from src.probes.task1_recheck import grading_inputs
from src.quickcheck import require, read

SEEDS = (2512, 20261225)
HEAD = """#include <iostream>
#include <algorithm>
#include <vector>
#include <string>
#include <set>
using namespace std;
int main(){
"""
# Three ways to implement the same semantics. No course code in these fixtures.
PARENTS = {
    "name": [
        "string s=x.substr(0,1);for(unsigned i=1;i<x.size()&&x[i]@y.front();++i)s+=x[i];s+=y.front();",
        "auto p=find_if(x.begin()+1,x.end(),[&](char c){return !(c@y[0]);});string s(x.begin(),p);s.push_back(y[0]);",
        "size_t n=1;while(n<x.size()){if(!(x.at(n)@y.at(0)))break;++n;}string s=x.substr(0,n)+y.substr(0,1);",
    ],
    "uniq": [
        "vector<int> v;for(int a:x)if(find(v.begin(),v.end(),a)==v.end())v.push_back(a);",
        "vector<int> v;set<int> seen;for(auto it=x.cbegin();it!=x.cend();++it)if(seen.insert(*it).second)v.emplace_back(*it);",
        "vector<int> v;for(int i=0;i<n;i++){int j=0;while(j<i&&x[j]!=x[i])++j;if(j==i)v.push_back(x[i]);}",
    ],
    "arm": [
        "int d=0;for(int t=x;t;t/=10)++d;long long total=0;for(int t=x;t;t/=10){long long p=1;for(int i=0;i<@;i++)p*=t%10;total+=p;}",
        "string digits=to_string(x);int d=digits.size();long long total=0;for(char c:digits){int j=@;long long p=1;while(j--)p*=c-48;total+=p;}",
        "int d=to_string(x).size();long long a[10];for(int i=0;i<=9;i++){a[i]=1;for(int j=0;j<@;++j)a[i]*=i;}int t=x;long long total=0;do{total+=a[t%10];t/=10;}while(t);",
    ],
}
TARGET = {"name": "take_equal", "uniq": "sorted", "arm": "cube"}


def fixtures():
    for kind, parents in PARENTS.items():
        for j, body in enumerate(parents):
            for label in ("correct", "algorithm", "edge", "io"):
                wrong = label == "algorithm"
                if kind == "name":
                    code = "string x,y;cin>>x>>y;" + body.replace("@", "<=" if wrong else "<")
                    end = "cout<<s;"
                    edge = "x.size()==1"
                elif kind == "uniq":
                    code = "int n;cin>>n;vector<int>x(n);for(int &a:x)cin>>a;" + body
                    if wrong:
                        code += "sort(v.begin(),v.end());"
                    end = 'cout<<v.size();for(int a:v)cout<<" "<<a;'
                    edge = "x.size()==1"
                else:
                    code = "int x;cin>>x;" + body.replace("@", "3" if wrong else "d")
                    end = 'cout<<(total==x?"True":"False");'
                    edge = "x<10"
                if label == "edge":
                    code += "if(" + edge + '){cout<<"0";return 0;}'
                if label == "io":
                    code += 'cout<<"Answer: ";'
                yield f"{kind}_{j}_{label}", "control", kind, HEAD + code + end + "return 0;}\n", label


def cases(kind, seed):
    r = Random(seed)
    if kind == "name":
        for i in range(10):
            a, b, c = sorted(r.sample("abcdefghijklmnopqrstuvwxyz", 3))
            for x, y in [
                (a, b + a),
                (c + a, c + c),
                (a + b + c, b + c),
                (c + a + b, b + a),
                (c + a + c, b + b),
                (b + a + c + a, b + c),
                (a + b + a, b * 10),
                (c * 10, c),
            ]:
                yield min(len(x), len(y)) == 1 or max(len(x), len(y)) == 10, (x, y)
    elif kind == "uniq":
        for _ in range(7):
            a, b, c = sorted(r.sample(range(-100, 101), 3))
            for x in [
                [a],
                [c, b, a],
                [b, c, b, a],
                [a, b, c, b, a],
                [b, a, a, b],
                [c, a, c, b, a],
                [0, c, 0, a],
                [10**9, b, -(10**9), b],
            ]:
                yield len(x) == 1 or max(map(abs, x)) == 10**9, x
    elif kind == "arm":
        yes = [
            153,
            370,
            371,
            407,
            1634,
            8208,
            9474,
            54748,
            92727,
            93084,
            548834,
            1741725,
            4210818,
            9800817,
            9926315,
            24678050,
            24678051,
            88593477,
            146511208,
            472335975,
            534494836,
            912985153,
        ]
        offset = SEEDS.index(seed)
        yes = yes[offset::2]
        for x in (
            ([1, 4, 9, 10**9] if not offset else [2, 5, 8])
            + yes
            + [v + r.choice([-7, -3, 2, 5]) for v in yes]
            + [r.randint(100, 999999999) for _ in range(10)]
        ):
            yield x < 10 or x == 10**9, x
    else:
        raise ValueError(kind)


def alternatives(kind, x):
    if kind == "name":
        a, b = x
        stop = next((j for j in range(1, len(a)) if a[j] > b[0]), len(a))
        return {
            "take_equal": [a[:stop] + b[0]],
            "initials": [a[0] + b[0]],
            "concat": [a + b],
            "first": [a[0]],
            "left": [a],
        }
    if kind == "uniq":
        values = list(dict.fromkeys(x))
        rev = list(reversed(dict.fromkeys(reversed(x))))
        adj = [v for i, v in enumerate(x) if not i or v != x[i - 1]]

        def show(v):
            return [str(len(v)), *map(str, v)]

        return {
            "sorted": show(sorted(values)),
            "last": show(rev),
            "adjacent": show(adj),
            "no_count": list(map(str, values)),
            "missing_zero": show([v for v in values if v != 0]),
        }
    return {
        "cube": [str(x == sum(int(i) ** 3 for i in str(x)))],
        "always_true": ["True"],
        "always_false": ["False"],
    }


@lru_cache(None)
def panel(kind):
    out = []
    seen = set()
    for seed in SEEDS:
        for edge, x in cases(kind, seed):
            text = str(x) + "\n" if kind == "arm" else encode(kind, x)
            if text in seen:
                continue
            seen.add(text)
            out.append((text, oracle(kind, x), seed, edge, alternatives(kind, x)))
    return out


def assess(kind, values):
    rows = panel(kind)
    require(values and len(values) == len(rows), "Incomplete run")
    summary = []
    for key in SEEDS:
        part = [(x, v) for x, v in zip(rows, values, strict=True) if x[2] == key]
        misses = [x for x, v in part if x[1] != v]
        hits = [tag for tag in rows[0][4] if all(v == x[4][tag] for x, v in part)]
        summary.append(
            dict(n=len(part), wrong=len(misses), interior=sum(not x[3] for x in misses), matches=hits)
        )
    return summary


def decision(report):
    if not report.get("stable"):
        return "unknown"
    rows = report["panels"]
    if not any(p["wrong"] for p in rows):
        return "correct"
    if all(p["wrong"] and not p["interior"] for p in rows):
        return "edge"
    if all(p["matches"] == [TARGET[report["kind"]]] and p["interior"] >= 3 for p in rows):
        return "algorithm"
    return "abstain"


def measure(job):
    k, split, kind, src, expected = job
    inputs = [(text, y) for text, y, *_ in panel(kind)]
    results = dict(
        source=sha256(src.encode()).hexdigest(), kind=kind, split=split, expected=expected, stable=False
    )
    first = test(src, "-O0", inputs)
    if first and test(src, "-O2", inputs) == first:
        results.update(stable=True, panels=assess(kind, first))
    results["decision"] = decision(results)
    return k, results


def jobs():
    yield from fixtures()
    for root, split in ((SAMPLE, "sample"), (RELEASE, "public")):
        for k, e, src in grading_inputs(root):
            kind = KINDS[e["exam_id"]]
            if kind not in KINDS_SINGLE:
                continue
            p = read(RUNS / "rl/tests" / (k + ".json"))
            if p["compile"] and not set(p["tests"]).intersection({"time", "crash"}):
                yield k, split, kind, src, None


def run():
    require(not PRIVATE, "Development only")
    todo = list(jobs())
    require(len({j[0] for j in todo}) == len(todo), "Duplicate input")
    with ThreadPoolExecutor(6) as pool:
        result = {}
        for k, r in pool.map(measure, todo):
            result[k] = r
            if len(result) % 36 == 0:
                print(
                    len(result),
                    len(todo),
                    Counter((x["expected"], x["decision"]) for x in result.values()),
                    flush=True,
                )
    write(OUT / "behaviour.json", result)


if __name__ == "__main__":
    run()
