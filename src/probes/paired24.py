"""Matched clean and faulty C++ controls. Class names describe behaviour, not grader labels."""

from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from random import Random

from src.grading.refined import write
from src.models.joint_llm import PRIVATE, KINDS
from src.paths import SAMPLE, RELEASE, RUNS
from src.probes.loop24 import test
from src.probes.round17 import encode
from src.probes.synthetic_data_generator import SEEDS, apply
from src.probes.task1_recheck import grading_inputs
from src.quickcheck import read, require

OUT = RUNS / "experiments/research24/paired.json"
KINDS_SINGLE = ("name", "uniq", "arm")
SEED = 24122026


def mutations(kind, parent, src):
    """Two distinct global faults, two boundary faults, and an I/O negative control."""
    if kind == "name":
        a, b = ("first", "last") if parent == "nameB" else ("a", "b")
        vars_ = f"string x={a}, y={b};"
        marker = {"nameA": "cout<<r<<endl;", "nameB": "cout<<best(first,last);", "nameC": "cout<<r;"}[
            parent
        ]
        prefix = "string z(1,x[0]);for(size_t j=1;j<x.size();++j)"
        if parent == "nameB":
            tie = "string z=x.substr(0,1);size_t j=1;while(j<x.size() && !(x[j]>y[0])) z+=x[j++];"
        else:
            tie = prefix + "{if(x[j]>y[0])break;z+=x[j];}"
        edits = [
            tie + "cout<<z<<y[0];return 0;",
            prefix + "if(x[j]<y[0])z+=x[j];cout<<z<<y[0];return 0;",
            "if(x.size()==1){cout<<x;return 0;}",
            "if(y.size()==10){cout<<x+y;return 0;}",
        ]
    elif kind == "uniq":
        marker = {"uniqA": "cout<<m;", "uniqB": "cout<<res.size();", "uniqC": "cout<<n;"}[parent]
        # Keep the input even for the in-place implementation.
        src = apply(src, [("int n; cin>>n;", "int n; cin>>n; vector<int> raw;")])
        if parent == "uniqB":
            src = apply(src, [("cin>>x;", "cin>>x;raw.push_back(x);")])
        else:
            src = apply(src, [("cin>>a[i];", "{cin>>a[i];raw.push_back(a[i]);}")])
        vars_ = "vector<int> u=raw;"
        emit = 'cout<<u.size();for(int v:u)cout<<" "<<v;return 0;'
        edits = [
            "sort(u.begin(),u.end());u.erase(unique(u.begin(),u.end()),u.end());" + emit,
            "u.erase(unique(u.begin(),u.end()),u.end());" + emit,
            "if(u.size()==1){cout<<0;return 0;}",
            "if(find(u.begin(),u.end(),1000000000)!=u.end()){cout<<0;return 0;}",
        ]
    else:
        marker = {
            "armA": "if(isArmstrong(n))",
            "armB": "if(total==n)",
            "armC": "cout<<(armSum(n,digits(n))==n?",
        }[parent]
        vars_ = ""

        def fixed(power):
            return (
                "long long v=0;for(long long j=n;j>0;j/=10){long long w=1;"
                f'for(int l=0;l<{power};l++)w*=j%10;v+=w;}}cout<<(v==n?"True":"False");return 0;'
            )

        edits = [
            fixed(3),
            fixed(2),
            'if(n<10){cout<<"False";return 0;}',
            'if(n==1000000000){cout<<"True";return 0;}',
        ]
    header = "#include <algorithm>\n#include <string>\n#include <vector>\n"
    for i, (label, change) in enumerate(
        zip(
            ["algorithm", "algorithm", "boundary", "boundary", "other"],
            edits + ['cout<<"Answer: ";'],
            strict=True,
        )
    ):
        yield i, label, header + apply(src, [(marker, "{" + vars_ + change + "}" + marker)])


def oracle(kind, x):
    if kind == "uniq":
        first = list(dict.fromkeys(x))
        return [str(len(first)), *map(str, first)]
    if kind == "arm":
        return [str(x == sum(int(c) ** len(str(x)) for c in str(x)))]
    a, b = x
    return [min(a[:i] + b[:j] for i in range(1, len(a) + 1) for j in range(1, len(b) + 1))]


def cases(kind, seed):
    """Scope flags describe the input, fixed before inspecting the output."""
    rng = Random(seed)
    if kind == "arm":
        for n in [
            1,
            2,
            4,
            6,
            9,
            10**9,
            10,
            11,
            153,
            154,
            370,
            371,
            407,
            1634,
            1635,
            8208,
            9474,
            9475,
            54748,
            92727,
            93084,
            548834,
            1741725,
            24678050,
            472335975,
            912985153,
            999999999,
        ]:
            yield n < 10 or n == 10**9, n
        return
    for _ in range(5):
        if kind == "uniq":
            a, b, c = rng.sample(range(1, 600), 3)
            for arr in [
                [a],
                [10**9, b, 10**9],
                [-(10**9), a, b, a],
                [a, b, c],
                [c, b, a],
                [c, a, c, b, a],
                [a, a, c, c, b],
                [a, b, a, b],
                [b, c, a, b, c, b],
            ]:
                yield len(arr) == 1 or any(abs(v) == 10**9 for v in arr), arr
        else:
            a, b, c = sorted(rng.sample("abcdefghijklmnopqrstuvwxyz", 3))
            for x, y in [
                (a, b),
                (c, b + a),
                (b + c, a * 10),
                (c + a, b * 10),
                (a + c + a, b + b),
                (c + b + a, b + a),
                (c + a + b, b + c),
                (a + a + c, b + c),
                (b + b + c, b + c),
                (a + c + a + b, b + c),
                (b + c, b + c),
            ]:
                yield min(len(x), len(y)) == 1 or max(len(x), len(y)) == 10, (x, y)


def inputs(kind, seed):
    data = list(cases(kind, seed))
    panel = [(str(x) + "\n" if kind == "arm" else encode(kind, x), oracle(kind, x)) for _, x in data]
    return [edge for edge, _ in data], panel


def jobs():
    for kind in KINDS_SINGLE:
        for parent, src in SEEDS[kind].items():
            yield parent, kind, src, parent, "clean", "control"
            for i, label, program in mutations(kind, parent, src):
                yield parent + "_" + str(i), kind, program, parent, label, "control"
    for split, root in (("real", SAMPLE), ("public", RELEASE)):
        for k, exam, src in grading_inputs(root):
            kind = KINDS[exam["exam_id"]]
            if kind not in KINDS_SINGLE:
                continue
            probe = read(RUNS / "rl/tests" / (k + ".json"))
            if probe["compile"] and "time" not in probe["tests"]:
                yield k, kind, src, None, None, split


def measure(job):
    key, kind, src, parent, label, split = job
    edge, panel = inputs(kind, SEED)
    row = dict(
        source=sha256(src.encode()).hexdigest(), kind=kind, parent=parent, label=label, split=split
    )
    values = test(src, "-O1", panel)
    if not values:
        return key, dict(row, valid=False)
    correct = [int(v == p[1]) for p, v in zip(panel, values, strict=True)]
    if split == "control":
        require((label == "clean") == all(correct), "Inactive mutation or faulty reference " + key)
        if label == "boundary":
            require(all(ok for e, ok in zip(edge, correct) if not e), "Mutation not confined to boundary")
    row.update(
        valid=True,
        correct=correct,
        length=[len(x) for x in values],
        width_ok=[int(len(x) == len(p[1])) for p, x in zip(panel, values, strict=True)],
    )
    return key, row


def run():
    require(not PRIVATE, "Development only")
    pending = list(jobs())
    require(len({r[0] for r in pending}) == len(pending), "Duplicate key")
    with ThreadPoolExecutor(max_workers=5) as pool:
        data = dict(pool.map(measure, pending))
    require(sum(t["split"] == "control" and t["valid"] for t in data.values()) == 54, "Lost controls")
    write(OUT, data)
    print("C++ probes completed", len(data), flush=True)


if __name__ == "__main__":
    run()
