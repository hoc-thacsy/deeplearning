"""Independent challenge cases for two violations of output order.

All code runs under probe_cpp.sandbox, including the hand-written controls.
No feedback, previous scores, task labels or per-ID exceptions are inputs.
"""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

from src.grading.refined import write
from src.models.joint_llm import PRIVATE
from src.probes.contrast23 import jobs
from src.probes.paired_boundary import encode, sandbox
from src.probes.strategy24 import OUT
from src.quickcheck import require, read

CLASS = {"name": "skip", "uniq": "sorted"}


def challenge(kind):
    rng = Random(24122027)
    if kind == "name":
        for n in range(1, 11):
            for j in range(12):

                def word(size):
                    return "".join(rng.choices("abcdefghijklmnopqrstuvwxyz", k=size))

                a = word(n)
                b = word(1 + j % 10)
                if n >= 3 and j % 3 == 0:
                    high, mid, low = sorted(rng.sample("abcdefghijklmopqrstuvwxyz", 3), reverse=True)
                    a = a[0] + high + low + a[3:]
                    b = mid + b[1:]
                yield (a, b)
    elif kind == "uniq":
        for n in (1, 2, 3, 4, 5, 7, 12, 19, 26, 50):
            for j in range(12):
                pool = rng.sample(range(-500, 501), min(1 + j, n))
                if j % 2 == 0:
                    pool[0] = 0
                yield rng.choices(pool, k=n)
    else:
        raise ValueError(kind)


def comparison(kind, x):
    if kind == "name":
        a, b = x
        correct = min(a[:i] + b[0] for i in range(1, len(a) + 1))
        alt = a[0] + "".join(c for c in a[1:] if c < b[0]) + b[0]
        valid = any(
            alt.startswith(a[:i]) and alt[i:] and b.startswith(alt[i:]) for i in range(1, len(a) + 1)
        )
        return [correct], [alt], bool(valid)
    first = sorted(set(x), key=x.index)
    return list(map(str, [len(first), *first])), list(map(str, [len(first), *sorted(first)])), True


def signature(r):
    if not r["stable"] or r["kind"] not in CLASS:
        return False
    rule = CLASS[r["kind"]]
    main = r["result"]

    def exact(t):
        return bool(
            t
            and t.get("n")
            and t["hits"].get("ok", 0) < t["n"]
            and {k for k, n in t["hits"].items() if n == t["n"]} == {rule}
        )

    return exact(main) and exact(main.get("extra"))


def controls():
    head = "#include <iostream>\n#include <vector>\n#include <algorithm>\n#include <set>\n#include <string>\nusing namespace std;int main(){"
    names = head + "string a,b;cin>>a>>b; string r=a.substr(0,1);"
    arrays = head + "int n;cin>>n; vector<int> v(n),u;for(int &x:v)cin>>x;"
    for i, (positive, src) in enumerate(
        [
            (True, "for(int i=1;i<a.size();i++)if(a[i]<b[0])r+=a[i];"),
            (True, "for(char z:a.substr(1)){if(z>=b.front())continue;r.push_back(z);}"),
            (False, "for(int i=1;i<a.size()&&a[i]<b[0];i++)r+=a[i];"),
            (False, "for(int i=1;i<a.size()&&a[i]<=b[0];i++)r+=a[i];"),
            (False, "for(int i=1;i<a.size();i++)if(a[i]<=b[0])r+=a[i];"),
            (False, "for(int i=1;i<a.size();i++)if(a[i]<b[0] && b.size()!=10)r+=a[i];"),
            (False, ""),
        ]
    ):
        yield f"name_control{i}", "name", names + src + "cout<<r<<b[0];}", positive
    for i, (positive, src) in enumerate(
        [
            (True, "set<int>s(v.begin(),v.end());u.assign(s.begin(),s.end());"),
            (True, "sort(v.begin(),v.end());v.erase(unique(v.begin(),v.end()),v.end());u=v;"),
            (False, "set<int>s;for(auto x:v)if(s.insert(x).second)u.push_back(x);"),
            (False, "for(int x:v)if(u.empty()||u.back()!=x)u.push_back(x);"),
            (False, "set<int>s(v.begin(),v.end());u.assign(s.rbegin(),s.rend());"),
            (False, "set<int>s(v.begin(),v.end());s.erase(0);u.assign(s.begin(),s.end());"),
            (False, "u=v;"),
        ]
    ):
        yield f"uniq_control{i}", "uniq", arrays + src + 'cout<<u.size();for(int x:u)cout<<" "<<x;}', positive


def verify(job):
    key, kind, src, label = job
    counts = Counter()
    with TemporaryDirectory(dir="/tmp") as tmp:
        path = Path(tmp)
        (path / "main.cpp").write_text(src, encoding="utf8")
        rc, _ = sandbox(
            path,
            [
                "g++",
                "-std=c++11",
                "-O1",
                "-fsanitize=undefined",
                "-fno-sanitize-recover=all",
                "main.cpp",
                "-o",
                "main",
            ],
            compile=True,
        )
        require(rc == 0, "Independent build failed")
        for x in challenge(kind):
            gold, alt, valid = comparison(kind, x)
            rc, out = sandbox(path, ["./main"], encode(kind, x))
            counts["cases"] += 1
            counts["runtime"] += int(bool(rc))
            counts["wrong"] += int(not rc and out.split() != gold)
            counts["match"] += int(not rc and out.split() == alt)
            counts["non_prefix"] += int(not rc and out.split() == alt and not valid)
    ok = counts["match"] == counts["cases"] == 120 and counts["wrong"] >= 10
    if kind == "name":
        ok = ok and counts["non_prefix"] >= 10
    if label is not None:
        require(ok == label, "Failed independent control " + key)
    return key, dict(
        kind=kind, expected=label, verified=ok, counts=counts, source=sha256(src.encode()).hexdigest()
    )


def run():
    require(not PRIVATE, "Public only")
    traces = read(OUT / "traces.json")
    checks = list(controls())
    for k, kind, src, label in jobs():
        if label is None and signature(traces[k]):
            require(traces[k]["source"] == sha256(src.encode()).hexdigest(), "Stale primary test")
            checks.append((k, kind, src, None))
    with ThreadPoolExecutor(4) as pool:
        res = dict(pool.map(verify, checks))
    write(OUT / "confirmed.json", res)
    print("Controls", sum(v["expected"] is not None for v in res.values()))
    print([(r["kind"], r["counts"]) for r in res.values() if r["expected"] is None])


if __name__ == "__main__":
    run()
