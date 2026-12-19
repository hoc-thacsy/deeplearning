import unittest
from unittest.mock import patch

from src.experiments.task1_v6 import (
    apply_rule, boundary_credit, choose, peak_size, prompt_body, suggest, tests_for,
)
from src.grading.evidence import features
from src.probes.probe_cpp import cases


class Task1V6Tests(unittest.TestCase):
    def test_prompt_requires_a_full_answer(self):
        self.assertEqual(prompt_body("arm", "Input n: True\n"), ("Input n: ", "True"))
        self.assertEqual(prompt_body("name", "Enter name: ab\n")[1], "ab")
        self.assertEqual(prompt_body("uniq", "Input values: 2\n-4 8")[1], "2 -4 8")
        for text in (" True", "TRUE", "Input n: TRUE", "Input n: False True",
                     "Input n: 3 True", "Input n: True debug", "answer: False"):
            self.assertIsNone(prompt_body("arm", text))
        self.assertIsNone(prompt_body("uniq", "Input values: 3\n1 2"))
        self.assertIsNone(prompt_body("name", "Input name: A B"))

    def test_extremes_must_be_present_and_correct(self):
        for kind in ("arm", "name", "uniq"):
            checks = ["ok"] * len(tests_for(kind))
            self.assertTrue(boundary_credit(kind, checks))
            self.assertFalse(boundary_credit(kind, checks[:-1]))
        source = [stdin for stdin, _ in tests_for("arm")]
        for n in (1, 10**9):
            checks = ["ok"] * len(source)
            checks[source.index(str(n) + "\n")] = "wrong"
            self.assertFalse(boundary_credit("arm", checks))

    def test_p1_blocks_even_p2_that_passes_all_fixtures(self):
        x = dict(multi=True, compiled=True, blocked=False, pass1=True, missing=["3"],
                 parts={"2": "ok"}, data=[1, 1, 1], small=[1, 1, 1])
        row = dict(x=x, p2=["ok"] * 5, v5=[1, 1, 2, 0, 0, 1])
        self.assertEqual(suggest(row), "p2_boundary")
        self.assertIsNone(suggest(dict(row, p2=["ok"] * 4 + ["wrong"])))
        self.assertIsNone(suggest(dict(row, x=dict(x, small=[1, 1, 0]))))
        self.assertIsNone(suggest(dict(row, x=dict(x, missing=["3", "4"]))))
        for flags in (dict(pass1=False), dict(blocked=True), dict(compiled=False)):
            self.assertIsNone(suggest(dict(row, v5=[1, 0, 0, 0, 0, 0], x=dict(x, **flags))))

    def test_peak_size_needs_all_large_cases_and_checked_build(self):
        raw = dict(tests=["ok"] * len(list(cases("uniq"))))
        details = dict(checks=[["ok", None]] * len(tests_for("uniq")))
        self.assertTrue(peak_size(raw, details))
        for i, (stdin, _) in enumerate(cases("uniq")):
            if stdin.startswith("10000\n"):
                broken = raw["tests"].copy()
                broken[i] = "wrong"
                self.assertFalse(peak_size(dict(tests=broken), details))
        details["checks"][0] = ["bounds", 10]
        self.assertFalse(peak_size(raw, details))

    def test_confirmed_timeout_only_affects_performance(self):
        before = [1, 0, 2, 1, 1, 1]
        probe = dict(kind="arm", compile=True, tests=["time"] * 3)
        row = dict(x=features("int main(){}", probe, None), v5=before,
                   retry=dict(results=["timeout"] * 2), detail=dict(checks=[["timeout", None]] * 2))
        self.assertEqual(suggest(row), "repeat_timeout")
        self.assertIsNone(suggest(dict(row, retry=dict(results=["ok", "timeout"]))))
        out = apply_rule(before, suggest(row))
        self.assertEqual(out["total_score"], sum(before) - 1)
        self.assertEqual(out["rubric"]["complexity"], 0)
        self.assertEqual(out["rubric"]["logic"], before[2])
        self.assertEqual(before[4], 1)

    @patch("src.experiments.task1_v6.confirm_prompt")
    def test_dual_build_and_fresh_run_must_agree(self, confirm):
        x = features("int main(){}", dict(kind="arm", compile=True, tests=["format"] * 28), None)
        row = dict(x=x, v5=[1, 0, 4, 2, 1, 1], retry=dict(results=["presentation"] * 40), source="cpp")
        self.assertIsNone(choose(row, row, False))
        self.assertIsNone(choose(row, dict(row, v5=[1, 1, 4, 2, 1, 1]), True))
        self.assertIsNone(choose(row, dict(row, retry={}), True))
        confirm.assert_not_called()
        confirm.return_value = False
        self.assertIsNone(choose(row, row, True))
        confirm.return_value = True
        self.assertEqual(choose(row, row, True), "prompt")
