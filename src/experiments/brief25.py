"""Audit the original instructions locally. No submissions, grading changes or external calls."""

from collections import Counter
from hashlib import sha256
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from src.experiments.debate24 import checks, outputs
from src.experiments.focus24 import function, masked
from src.experiments.grade24 import BEST
from src.experiments.precision25 import report_score
from src.experiments.research24 import READERS, TRIALS, CONTRAST, pass_state, tags
from src.experiments.task3_v18 import feedback_input, inputs
from src.grading.feedback_audit import CODE, audit
from src.grading.refined import write
from src.models.joint_llm import KINDS, PRIVATE
from src.paths import SAMPLE, RELEASE, RESULTS_DIR
from src.probes.control_task1_v4 import control
from src.probes.probe_cpp import sandbox
from src.probes.synthetic_data_generator import EDGE
from src.probes.task1_recheck import grading_inputs
from src.quickcheck import read, require

OUT = RESULTS_DIR / "portable/next25/brief_checks.json"
# All keys refer to synthetic records with different birth dates.
# D(B(A,C),G(E(_,F),H)). In the first case E has no child.
CASES = {
    "leaf_successor": ("D", "ABCEGH", "EBA..C..G.H.."),
    "successor_has_right": ("D", "ABCEFGH", "EBA..C..GF..H.."),
    "remove_both": ("DE", "ABCFGH", None),
    "internal": ("B", "ACDEFGH", "DCA...GE.F..H.."),
    "keep_all": ("", "ABCDEFGH", "DBA..C..GE.F..H.."),
}


def driver(src):
    # Build a valid tree directly, without calling P2, and never modify the submission.
    return "#define main student_main\n" + src + r"""
#undef main
#include <iostream>
#include <string>
#include <vector>
using namespace std;
int main(int argc, char** argv) {
    string remove = argv[1];
    vector<Node*> v;
    for(int i=0;i<8;i++) {
        Node* x=new Node();
        x->left=x->right=nullptr;
        General g{};
        g.name=string(1,'A'+i);
        g.nationality="Example";
        g.born.year=1800+i; g.death.year=1860+i;
        g.born.era=g.death.era="AD";
        g.born.day=g.born.month=g.death.day=g.death.month=1;
        g.known_battles.push_back(remove.find(g.name)==string::npos ? "Keep" : "Other");
        x->general=g;
        v.push_back(x);
    }
    Node* root=v[3];
    v[3]->left=v[1]; v[3]->right=v[6];
    v[1]->left=v[0]; v[1]->right=v[2];
    v[6]->left=v[4]; v[6]->right=v[7];
    if(string(argv[2])=="full") v[4]->right=v[5];
    prob4(root, "Keep");
    vector<Node*> stack{root};
    string shape;
    while(!stack.empty()) {
        if(shape.size()>=17) return 73;
        Node *x=stack.back(); stack.pop_back();
        if(!x) {shape+='.'; continue;}
        if(x->general.name.size()!=1) return 74;
        shape+=x->general.name;
        stack.push_back(x->right); stack.push_back(x->left);
    }
    cout<<"\n@tree "<<shape<<endl;
}
"""


def inorder(shape):
    # Bounded parsing also rejects missing subtrees and repeated or invalid keys.
    if not re.fullmatch(r"[A-H.]{1,17}", shape):
        return None
    stream = iter(shape)

    def visit():
        c = next(stream)
        return "" if c == "." else visit() + c + visit()

    try:
        keys = visit()
    except StopIteration:
        return None
    return keys if next(stream, None) is None and len(set(keys)) == len(keys) else None


def verdict(name, shape):
    _, keys, expected = CASES[name]
    if inorder(shape) != keys:
        return "wrong_keys_or_order"
    if expected and shape != expected:
        return "inorder_only"
    # Multiple deletions may have more than one legitimate order.
    return "ok"


def exercise(src):
    profiles = []
    with TemporaryDirectory(dir="/tmp") as tmp:
        folder = Path(tmp)
        (folder / "main.cpp").write_text(driver(src), encoding="utf8")
        for opt in ("-O0", "-O2"):
            status, _ = sandbox(
                folder,
                ["g++", "-std=c++11", opt, "-w", "-fmax-errors=3", "main.cpp", "-o", "main"],
                compile=True,
            )
            require(status in (0, 1), "Compiler resource error")
            if status:
                return {k: "driver_failed" for k in CASES}
            results = {}
            for name, (remove, _, _) in CASES.items():
                rc, text = sandbox(
                    folder, ["./main", remove, "short" if name == "leaf_successor" else "full"]
                )
                match = re.findall(r"^@tree ([A-H.]{1,17})$", text, re.M)
                results[name] = (
                    verdict(name, match[0]) if not rc and len(match) == 1 else "runtime_or_missing"
                )
            profiles.append(results)
    return {k: profiles[0][k] if profiles[0][k] == profiles[1][k] else "unstable" for k in CASES}


def control_programs():
    good = control("tree")
    pred = (
        good.replace("if(!r){x=l;return;}", "if(!l){x=r;return;}")
        .replace("Node **s=&r;", "Node **s=&l;")
        .replace("while((*s)->left)s=&(*s)->left;", "while((*s)->right)s=&(*s)->right;")
        .replace("*s=x->right;", "*s=x->left;")
    )
    lost = good.replace("*s=x->right;", "*s=nullptr;")
    return {"successor": good, "predecessor": pred, "lost_right": lost}


def tree_check():
    controls = {k: exercise(src) for k, src in control_programs().items()}
    require(set(controls["successor"].values()) == {"ok"}, "Reference failed")
    require(controls["predecessor"]["successor_has_right"] == "inorder_only", "Predecessor not detected")
    require(
        controls["lost_right"]["successor_has_right"] == "wrong_keys_or_order", "Subtree loss missed"
    )
    readers = read(READERS)
    cohort = Counter()
    results = []
    for k, exam, src in grading_inputs(RELEASE):
        if KINDS[exam["exam_id"]] != "tree":
            continue
        cohort["total"] += 1
        if not all(c["compile"] for c in checks(k)):
            continue
        cohort["compiled"] += 1
        require(readers[k]["source"] == sha256(src.encode()).hexdigest(), "Stale P1")
        if pass_state(readers[k]) != "complete":
            continue
        cohort["complete_measured_p1"] += 1
        if not masked(function(src, "prob4")[1]).strip():
            continue
        cohort["p4_nonempty"] += 1
        results.append(exercise(src))
    return dict(
        controls=controls,
        cohort=cohort,
        public={k: Counter(r[k] for r in results) for k in CASES},
        passes_single_fails_double=sum(
            r["successor_has_right"] == "ok" and r["remove_both"] == "wrong_keys_or_order"
            for r in results
        ),
    )


def source_flags(src, kind):
    text = masked(src)
    if kind == "arm":
        if not re.search(r"\bpow\s*\(", text):
            return []
        own = re.search(r"\bpow\s*\([^(){};]*\)\s*\{", text)
        return ["pow_with_definition" if own else "pow_without_visible_definition"]
    if kind not in ("list", "tree", "battle"):
        return []
    allow = {"iostream", "fstream", "sstream", "string", "cstring", "cmath"}
    if kind == "tree":
        allow.add("vector")
    includes = set(re.findall(r"^\s*#\s*include\s*<([^>]+)>", text, re.M))
    flags = []
    if includes - allow:
        flags.append("outside_header_list")
    if re.search(r"\bmain\s*\([^;{}()]*\)\s*\{", text):
        flags.append("main_definition")
    return flags


def grade_check(root):
    grades = (
        outputs(BEST)
        if root == RELEASE
        else {r["sample_id"]: r["output"] for r in read(root / "task1_grading.json")["samples"]}
    )
    counts = {}
    for k, exam, src in grading_inputs(root):
        flags = source_flags(src, KINDS[exam["exam_id"]])
        if exam["exam_type"] == "multi_problem" and all(not c["compile"] for c in checks(k)):
            flags.append("compile_failed_multi")
        for flag in flags:
            v = counts.setdefault(flag, Counter())
            score = grades[k]["total_score"]
            v["count"] += 1
            v["positive_score"] += int(score > 0)
            v["score_ten"] += int(score == 10)
    return counts


def feedback_check():
    _, levels, _ = inputs(SAMPLE)
    _, public, _ = inputs(RELEASE)
    reference = {r["sample_id"]: r["output"] for r in read(SAMPLE / "task3_feedback.json")["samples"]}

    def flags(items, mapping):
        require(items.keys() == mapping.keys(), "Mismatched Task 3 keys")
        result = {}
        for k, item in items.items():
            level = mapping[k]
            if level > 2:
                continue
            count = result.setdefault(str(level), Counter())
            text = item["feedback"]
            count["n"] += 1
            hits = {flag for flag, _ in audit(text, level, [])} - {"consistency", "praise", "coverage"}
            count["flagged"] += int(bool(hits))
            count.update(sorted(hits))
            if m := CODE.search(text):
                count[{";": "first_semicolon", "->": "first_arrow"}.get(m[0], "first_other")] += 1
        return result

    files = {
        "Contrast": CONTRAST,
        **{n: TRIALS / f"Task3_{n}" / "predictions.json" for n in ("Evidence24", "Ground25")},
    }
    return dict(
        sample=flags(reference, levels), **{n: flags(outputs(f), public) for n, f in files.items()}
    )


def metric_controls(labels):
    # Pure metric test. Do not use Task 3 inputs to predict Task 2 labels.
    y = [set(r) for r in labels]
    require(all(EDGE not in r for r in y), "Edge cases now have support")
    return dict(n=len(y), self=report_score(y, y), extra_edge=report_score(y, [r | {EDGE} for r in y]))


def data_checks():
    gold = {
        r["sample_id"]: tags(r["output"]) for r in read(SAMPLE / "task2_error_taxonomy.json")["samples"]
    }
    report = {"task2_metric": metric_controls(gold.values())}
    for split, root in (("sample", SAMPLE), ("public", RELEASE)):
        raw = {r["sample_id"]: r["input"] for r in read(root / "task3_feedback.json")["samples"]}
        clean, _, _ = inputs(root)
        require(clean.keys() == raw.keys(), "Missing inputs")
        unchanged = sum(
            clean[k]
            == feedback_input(dict(row, taxonomy_error=["noise"]))
            == feedback_input({f: v for f, v in row.items() if f != "taxonomy_error"})
            for k, row in raw.items()
        )
        require(unchanged == len(raw), "Leaked Task 3 label")
        stats = dict(
            n=len(raw),
            taxonomy_present=sum("taxonomy_error" in r for r in raw.values()),
            invariant_to_label_changes=unchanged,
        )
        if root == SAMPLE:
            require(raw.keys() == gold.keys(), "Mismatched samples")
            stats["matches_task2"] = sum(
                "taxonomy_error" in row and tags(row) == gold[k] for k, row in raw.items()
            )
        report["task3_" + split] = stats
    return report


def run():
    require(not PRIVATE, "Development only")
    result = dict(
        sample_scores=grade_check(SAMPLE),
        v4_predictions=grade_check(RELEASE),
        tree=tree_check(),
        feedback=feedback_check(),
        **data_checks(),
    )
    write(OUT, result)
    print(result)


if __name__ == "__main__":
    run()
