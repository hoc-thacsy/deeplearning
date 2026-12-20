"""No student code is compiled in these checks."""
import unittest
from src.experiments.task1_after_v16 import check_trial, timeout_rule, tree_rule, VARIANTS
from src.grading.evidence import multi_rubric
from src.probes.task1_recheck import classify, driver
from src.probes.task1_tree import shape
from src.probes.task1_zero import pairs


class AfterV16(unittest.TestCase):
    def test_frozen_trial(self):
        check = check_trial()
        self.assertEqual(check["min_sse_drop"], 97)
        self.assertEqual(check["sse_drop_if_edits_exact"], 112)
        self.assertEqual(check["lower_exclusive"], "0.89280")
        self.assertEqual(check["sse_increase"], [46, 82])
        self.assertLess(check["common_fraction_gain_upper"], 0.001)
        self.assertNotIn("mixed", VARIANTS["v17"])
        self.assertNotIn("capacity", VARIANTS["v17"])

    def test_early_names_do_not_pass_after_crash(self):
        target = [["Alice", "Paris", "a", "b", "1", "Fred"]]
        keys = "@N 1\n@K Alice\n"
        self.assertEqual(classify(target, "battle", -11, keys, False), [True, "runtime"])
        self.assertEqual(classify(target, "battle", 0, keys, True), [True, "interface"])
        raw = keys + "@V Alice\tParis\ta\tb\t1\tFred\n"
        self.assertEqual(classify(target, "battle", 0, raw, False), [True, "ok"])
        self.assertEqual(classify(target, "battle", 0, raw.replace("Fred", "Eve"), False),
                         [True, "nested_list"])
        code = "int main(){return 0;}"
        self.assertIn(code + "\n#undef main", driver("tree", code))

    def test_tree_shape_and_gate(self):
        self.assertEqual(shape([2, 1, 3]), "AB..C..")
        self.assertEqual(shape([1, 2, 3]), "A.B.C..")
        self.assertIsNone(tree_rule("unknown", {}, {"group": "public_blocked"}, {"total_score": 9}))
        for total in range(11):
            self.assertEqual(sum(multi_rubric(total)), total)

    def test_timeout_veto(self):
        old = [["time"]*3, ["crash"]*3]
        repeated = {"plain": {"timeout": 8}, "ubsan": {"timeout": 7, "wrong": 1}}
        self.assertTrue(timeout_rule(old, ["timeout", "wrong"], repeated))
        self.assertFalse(timeout_rule(old, ["ok", "timeout"], repeated))
        self.assertFalse(timeout_rule(old, ["timeout"], repeated | {"plain": {"timeout": 7, "ok": 1}}))
        self.assertFalse(timeout_rule([["case"]*3, old[1]], ["timeout"], repeated))

    def test_fresh_zero(self):
        for a, b in pairs():
            self.assertEqual(a[:-1], b[:-1])
            self.assertEqual((a[-1], b[-1]), (1, 0))
            self.assertFalse(set(a[:-1]) & {0, 1})


if __name__ == "__main__":
    unittest.main()
