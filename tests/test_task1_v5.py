import unittest

from src.experiments.task1_v5 import ARRAYS, array_result, independent_v4, proposal, reference_patch
from src.grading.evidence import DIMS, features


class Task1V5Tests(unittest.TestCase):
    def test_array_controls(self):
        for array in ARRAYS:
            ref = list(map(str, dict.fromkeys(array)))
            expected = " ".join([str(len(ref)), *ref])
            self.assertEqual(array_result(array, expected), "exact")
            for bad in ("", str(len(ref)), "value " + expected, expected + " 0 0"):
                self.assertEqual(array_result(array, bad), "invalid")
        array = [7, 4, 7, 9, 2, 4]
        for text, kind in (("7 4 9 2", "no_count"), ("4 4 9 2", "off_by_one"),
                           ("4 7 4 9 2 0", "off_by_one"), ("0 7 4 9 2", "wrong_count"),
                           ("4 2 4 7 9", "unordered"), ("2 4 7 9", "unordered")):
            self.assertEqual(array_result(array, text), kind)

    def test_array_requires_corroboration_on_nontrivial_inputs(self):
        row = dict(x=dict(multi=False), v4=[1, 0, 0, 0, 1, 1])
        checks = ["unordered"] * 3 + ["invalid"] * 7 + ["exact", "exact"]
        self.assertIsNone(proposal(dict(row, array=checks))[1])
        checks[3] = "off_by_one"
        self.assertEqual(proposal(dict(row, array=checks)), ([1, 0, 2, 0, 1, 1], "array_partial"))
        self.assertEqual(row["v4"][2], 0)

    def test_p1_gate_and_p4_negative_control(self):
        x = dict(multi=True, compiled=True, pass1=True, blocked=False, parts={"4": "crash"})
        checks = ["crash"] * 5 + ["ok", "crash", "ok", "ok", "crash"]
        row = dict(x=x, v4=[1, 1, 1, 1, 1, 1], checks={"4": checks})
        self.assertEqual(proposal(row), ([1, 1, 2, 1, 1, 1], "p4_partial"))
        for flags in (dict(pass1=False), dict(blocked=True), dict(compiled=False)):
            gated = dict(row, x=dict(x, **flags), v4=[1, 0, 0, 0, 0, 0])
            self.assertIsNone(proposal(gated)[1])
        for i in (5, 7, 8):
            bad = checks.copy()
            bad[i] = "crash"
            self.assertIsNone(proposal(dict(row, checks={"4": bad}))[1])

    def test_compiler_retry_never_changes_compilable(self):
        row = dict(x=dict(multi=False, compiled=False), v4=[0, 0, 0, 0, 0, 1])
        checks = ["ok"] * 40
        self.assertEqual(proposal(dict(row, compat={"results": checks}))[0], [0, 0, 2, 0, 0, 1])
        checks[0] = "wrong"
        self.assertIsNone(proposal(dict(row, compat={"results": checks}))[1])

    def test_self_defined_power_and_library(self):
        source = "int pow(int x, int y){return x;} int main(){return pow(1,1);}"
        probe = dict(kind="arm", compile=True, tests=["ok"] * 28)
        x = features(source, probe, None)
        row = dict(x=x, source=source, retry={}, detail={})
        row["v4"] = independent_v4(row, {})
        self.assertEqual(proposal(row)[1], "local_pow")
        for code in ("#include <cmath>\n" + source, "int main(){return std::pow(1,1);}",
                     "/*int pow(int n,int x) {*/ int main(){return pow(1,1);}"):
            self.assertIsNone(proposal(dict(row, source=code))[1])

    def test_unknown_p1_cannot_be_scored_without_model(self):
        x = features("int prob1(){return 1;}", dict(kind="list", compile=True,
                                                   parts={"1": "unknown"}), None)
        with self.assertRaisesRegex(ValueError, "P1"):
            independent_v4(dict(x=x), {})

    def test_patch_does_not_override_disagreement_with_recorded_version(self):
        base = [1, 0, 0, 0, 0, 1]
        new = [1, 0, 2, 0, 0, 1]
        scored = [dict(sample_id=k, output=dict(rubric=dict(zip(DIMS, base)), total_score=2))
                  for k in ("a", "b")]
        rerun = {"a": base, "b": [1, 1, 0, 0, 0, 1]}
        patched = reference_patch(scored, rerun, {"a": new, "b": new})
        self.assertEqual([r["output"]["total_score"] for r in patched], [4, 2])
        self.assertEqual(scored[0]["output"]["total_score"], 2)
