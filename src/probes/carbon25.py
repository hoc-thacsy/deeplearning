"""Controlled C++ checks for deduplication. No grading or public label inference."""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from src.probes.detail_probes import build_checked, symptom
from src.probes.probe_cpp import sandbox
from src.quickcheck import require

# Each pair in the first block has the same expected count. The length sweep
# repeats one positive value so that the number of distinct keys stays fixed.
SIZES = (99, 100, 101, 999, 1000, 1001, 9999, 10000)


def panel():
    return {
        "one": [17],
        "two": [17, 17],
        "one_zero": [0],
        "two_zero": [0, 0],
        "positive": [11, 11, 17, 23, 17],
        "zero": [0, 0, 17, 23, 17],
        "negative": [-11, -11, 17, 23, 17],
        "permuted": [23, 23, 11, 17, 11],
        **{str(n): [17] * n for n in SIZES},
    }


def controls():
    """Planted mechanisms. Neither their taxonomy nor their frequency is a target."""
    for style, new_value in (
        ("set", "seen.insert(v).second"),
        ("scan", "std::find(out.begin(),out.end(),v)==out.end()"),
    ):
        cap = 100 if style == "set" else 1000
        for bug in ("clean", "one_ok", "cap", "index", "one_short", "zero", "sort", "one", "zero_sort"):
            start = int(bug in ("one_ok", "one_short"))
            size = cap if bug == "cap" else 10000 + int(bug == "one_ok")
            limit = "i<=n" if start or bug == "index" else "i<n"
            skip = "if(v==0) continue;" if "zero" in bug else ""
            sort = "std::sort(out.begin(),out.end());" if "sort" in bug else ""
            empty = "if(n==1)out.clear();" if bug == "one" else ""
            yield f"{style}/{bug}", f"""#include <iostream>
#include <algorithm>
#include <set>
#include <vector>
int main(){{
    int n; std::cin >> n;
    int a[{size}]={{}};
    for (int i={start}; i<n+{start}; ++i) std::cin >> a[i];
    std::set<int> seen;
    std::vector<int> out;
    for (int i={start}; {limit}; ++i){{
        int v=a[i];
        {skip}
        if({new_value}) out.push_back(v);
    }}
    {sort}
    {empty}
    std::cout<<out.size();
    for (int x:out) std::cout<<" "<<x;
}}
"""


def outcome(values, status, text, lines):
    if status:
        return symptom(status, text, lines)[0]
    tokens = text.split()
    ordered = list(dict.fromkeys(values))
    for name, seq in (
        ("ok", ordered),
        ("omits_zero", [x for x in ordered if x]),
        ("sorted", sorted(ordered)),
        ("extra_zero", ordered + [0]),
    ):
        if tokens == [str(len(seq)), *map(str, seq)]:
            return name
    return "other"


def check(item):
    key, source = item
    with TemporaryDirectory(dir="/tmp") as tmp:
        folder = Path(tmp)
        if not build_checked(folder, source):
            return key, None
        states = {}
        for name, values in panel().items():
            stdin = str(len(values)) + "\n" + " ".join(map(str, values)) + "\n"
            rc, out = sandbox(folder, ["./main"], stdin)
            states[name] = outcome(values, rc, out, len(source.splitlines()))
        return key, states


def signals(states):
    """Observable differences only. Avoid treating a timeout or crash as wrong output."""
    if states is None:
        return ["build_failed"]
    flags = []
    if (
        states["one"] == "other"
        and states["one_zero"] in {"other", "omits_zero"}
        and states["two"] == states["two_zero"] == "ok"
    ):
        flags.append("singleton")
    if states["zero"] == "omits_zero" and states["positive"] == states["negative"] == "ok":
        flags.append("drops_zero")
    if states["positive"] == "ok" and states["permuted"] == "sorted":
        flags.append("sorts")
    if states["positive"] == states["permuted"] == "extra_zero":
        flags.append("extra_zero")
    sweep = [states[str(n)] == "bounds" for n in SIZES]
    if any(sweep):
        i = sweep.index(True)
        flags.append(f"bounds_from_{SIZES[i]}" if all(sweep[i:]) else "bounds_irregular")
    if "bounds" in states.values() and not any(sweep):
        flags.append("bounds_other_input")
    if any(
        v not in {"ok", "other", "bounds", "omits_zero", "sorted", "extra_zero"} for v in states.values()
    ):
        flags.append("other_runtime")
    if not flags:
        flags.append("passed" if set(states.values()) == {"ok"} else "unclassified")
    return flags


def run(groups):
    fixtures = dict(controls())
    programs = fixtures.copy()
    for group in groups.values():
        require(not programs.keys() & group.keys(), "Cohorts overlap")
        programs.update(group)
    with ThreadPoolExecutor(5) as pool:
        got = dict(pool.map(check, programs.items()))
    control = {k: signals(got[k]) for k in fixtures}
    expected = dict(
        clean=["passed"],
        one_ok=["passed"],
        one_short=["bounds_from_10000"],
        index=["extra_zero", "bounds_from_10000"],
        zero=["drops_zero"],
        sort=["sorts"],
        one=["singleton"],
        zero_sort=["drops_zero", "sorts"],
    )
    for k, result in control.items():
        style, variant = k.split("/")
        target = (
            ["bounds_from_101" if style == "set" else "bounds_from_1001"]
            if variant == "cap"
            else expected[variant]
        )
        require(result == target, f"Fixture failure {k}: {result}")
    return dict(
        cases=len(panel()),
        controls=control,
        groups={
            name: Counter("+".join(signals(got[k])) for k in group) for name, group in groups.items()
        },
    )


def translations(n):
    """All arrays have identical equality classes and relative ordering."""
    base = ([4, 1, 4, 7, 2, 9, 7, 3, 1, 9] * 5)[:n]
    require(n in (10, 50), "Bad size")
    return {
        "base": base,
        "negative": [v - 20 for v in base],
        "zero": [v - 1 for v in base],
        "large": [v * 100000 for v in base],
    }


def value_controls():
    yield from ((k, s) for k, s in controls() if k in {"set/clean", "set/zero", "set/sort"})
    template = """#include <iostream>
#include <set>
#include <vector>
int main(){
    int n; std::cin>>n;
    std::set<int> seen;
    std::vector<int> out;
    int buf[32]={};
    for (int i=0;i<n;i++){
        int v; std::cin>>v;
        INSERT
    }
    std::cout<<out.size();
    for(int v:out) std::cout<<" "<<v;
}
"""
    yield "mark", template.replace("INSERT", "if(!buf[v]++) out.push_back(v);")
    # Negative control: no value indexing, only a buffer for distinct keys.
    yield "short_output", template.replace("32", "2").replace(
        "INSERT", "if(seen.insert(v).second){buf[out.size()]=v; out.push_back(buf[out.size()]);}"
    )


def value_profile(item):
    k, src = item
    with TemporaryDirectory(dir="/tmp") as tmp:
        folder = Path(tmp)
        if not build_checked(folder, src):
            return k, "build_failed"
        profiles = []
        for n in (10, 50):
            result = {}
            for label, values in translations(n).items():
                stdin = str(n) + "\n" + " ".join(map(str, values)) + "\n"
                seen = set()
                for _ in range(3):
                    rc, out = sandbox(folder, ["./main"], stdin)
                    status = outcome(values, rc, out, len(src.splitlines()))
                    # Compare outputs in memory only. Sanitizer addresses can vary.
                    seen.add((rc, status, tuple(out.split()) if not rc else ()))
                if len(seen) != 1:
                    return k, "unstable"
                result[label] = seen.pop()[1]
            profiles.append(result)
        if profiles[0] != profiles[1]:
            return k, "length_sensitive"
        return k, "/".join(profiles[0].values())


def value_study(groups):
    examples = dict(value_controls())
    source = examples | {k: src for cohort in groups.values() for k, src in cohort.items()}
    with ThreadPoolExecutor(5) as pool:
        profiles = dict(pool.map(value_profile, source.items()))
    controls = {k: profiles[k] for k in examples}
    require(
        controls
        == {
            "set/clean": "ok/ok/ok/ok",
            "set/zero": "ok/ok/omits_zero/ok",
            "set/sort": "sorted/sorted/sorted/sorted",
            "mark": "ok/bounds/ok/bounds",
            "short_output": "bounds/bounds/bounds/bounds",
        },
        "Value controls failed",
    )
    return dict(
        n=[10, 50],
        repeats=3,
        order=list(translations(50)),
        controls=controls,
        groups={name: Counter(profiles[k] for k in cohort) for name, cohort in groups.items()},
    )
