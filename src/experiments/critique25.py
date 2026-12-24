"""Falsification checks for Gemini's post-Proof25 suggestions. No public labels or uploads."""

from math import comb, log2
from pathlib import Path
from tempfile import TemporaryDirectory
from itertools import combinations

from src.experiments.precision25 import REPORT, report_score
from src.experiments import task2_v12 as v13
from src.experiments.task1_v6 import GCC11
from src.experiments.research24 import ORDER, tags, outputs
from src.grading.refined import write
from src.models.joint_llm import PRIVATE, KINDS
from src.paths import SAMPLE, RELEASE, RUNS
from src.probes.capacity25 import compare
from src.probes.detail_probes import build_checked, symptom, signature
from src.probes.probe_cpp import sandbox
from src.probes.synthetic_data_generator import LOGIC, ARRAY, ALGO, EDGE
from src.probes.task1_recheck import grading_inputs
from src.quickcheck import require, read
from src.submission_archive import digest

PRIORITY = (ALGO, ARRAY, LOGIC)


def exclude(labels):
    other = labels - set(PRIORITY)
    for tag in PRIORITY:
        if tag in labels:
            return other | {tag}
    return other


def association(samples, a, b):
    """Descriptive PMI and one-sided Fisher test for negative association."""
    n = len(samples)
    na = sum(a in y for y in samples)
    nb = sum(b in y for y in samples)
    overlap = sum({a, b} <= y for y in samples)
    require(na * nb > 0, "No marginal support")
    left = sum(
        comb(na, i) * comb(n - na, nb - i) for i in range(max(0, nb + na - n), overlap + 1)
    ) / comb(n, nb)
    return dict(
        total=n,
        a=na,
        b=nb,
        both=overlap,
        expected=na * nb / n,
        pmi_bits=log2(n * overlap / (na * nb)) if overlap else None,
        fisher_less=left,
    )


def overlap(a, b):
    return dict(
        predicted=len(a),
        diagnostics=len(b),
        both=len(a & b),
        union=len(a | b),
        jaccard=len(a & b) / len(a | b) if a | b else None,
    )


def cohort():
    old = outputs(ORDER)
    subset = {
        k: (tags(old[k]), src) for k, e, src in grading_inputs(RELEASE) if KINDS[e["exam_id"]] == "uniq"
    }
    require(len(subset) == 73, "Expected 73 distinct-value exercises")
    found = []
    for root in (GCC11, RUNS):
        bounds = set()
        for k, (_, src) in subset.items():
            result = read(root / "refined/probes" / (k + ".json"))
            require(result["key"] == signature(src, "uniq"), "Stale C++ evidence")
            if any(sym == "bounds" for sym, _ in result.get("checks", [])):
                bounds.add(k)
        found.append(bounds)
    return subset, found


def unresolved(subset, found):
    return {k: src for k, (t, src) in subset.items() if ARRAY in t and k not in (found[0] | found[1])}


def diagnostic_stats():
    subset, found = cohort()
    return dict(
        total=len(subset),
        different=len(found[0] ^ found[1]),
        capacity=compare(unresolved(subset, found)),
        **{
            label: overlap({k for k, (t, _) in subset.items() if i in t}, found[0] & found[1])
            for label, i in (("array", ARRAY), ("edge", EDGE))
        },
    )


def controls():
    """Same legal input, static array and count. No student code in these fixtures."""
    out = {}
    for name, size, start, omit in (
        ("zero_based", 10000, 0, 0),
        ("one_based", 10000, 1, 0),
        ("one_based_safe", 10005, 1, 0),
        ("drop_last", 10005, 0, 1),
    ):
        program = f"""#include <iostream>
#include <set>
#include <vector>
int main(){{
    int n,a[{size}];
    std::cin>>n;
    std::set<int> seen;
    std::vector<int> distinct;
    for (int i={start}; i<n+{start}; ++i){{
        int v; std::cin>>v;
        a[i]=v;
        if(seen.insert(a[i]).second) distinct.push_back(a[i]);
    }}
    std::cout<<distinct.size();
    for (int i=0; i<int(distinct.size())-{omit}; ++i) std::cout<<" "<<distinct[i];
}}
"""
        with TemporaryDirectory(dir="/tmp") as tmp:
            folder = Path(tmp)
            require(build_checked(folder, program), "Control did not compile")
            results = {}
            for n in (1, 9999, 10000):
                values = [x % 7 - 3 for x in range(n)]
                first = list(dict.fromkeys(values))
                expected = list(map(str, [len(first), *first]))
                code, stdout = sandbox(
                    folder, ["./main"], str(n) + "\n" + " ".join(map(str, values)) + "\n"
                )
                reason = symptom(code, stdout, len(program.splitlines()))[0]
                results[str(n)] = reason or ("ok" if stdout.split() == expected else "wrong")
            out[name] = results
    return out


def compute():
    require(not PRIVATE, "Development only")
    sample = [tags(r["output"]) for r in read(SAMPLE / "task2_error_taxonomy.json")["samples"]]
    require(len(sample) == 32, "Unexpected training set")
    report = dict(
        base_sha256=digest(ORDER),
        associations={f"{a}-{b}": association(sample, a, b) for a, b in combinations(PRIORITY, 2)},
        true_multilabel_exceptions=sum(exclude(y) != y for y in sample),
        diagnostics=diagnostic_stats(),
        controls=controls(),
        scores={},
    )
    for version, root in (("gcc11", GCC11), ("gcc15", RUNS)):
        rows = v13.sources(root, "sample", {})
        v13.proposals(rows)
        y = [r["gold"] for r in rows.values()]
        pred = [r["V13"] for r in rows.values()]
        report["scores"][version] = {
            k: report_score(y, p)
            for k, p in [
                ("before", pred),
                ("hierarchy", [exclude(t) for t in pred]),
                ("only_algo_over_logic", [t - {LOGIC} if ALGO in t else t for t in pred]),
            ]
        }
    return report


if __name__ == "__main__":
    result = compute()
    write(REPORT.with_name("critique.json"), result)
    print(result)
