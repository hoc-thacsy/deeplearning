"""Independent release and rule checks. No student inputs or network needed."""

import unittest
from fractions import Fraction as F

from src.experiments.course_audit import ids_of
from src.experiments.round20 import FILES, REPORT, VERSIONS, check, revise, rubric
from src.experiments.task1_v15_bounds import LIMITS, check_margin
from src.grading.feedback_audit import audit
from src.grading.guided_feedback import leakage
from src.probes.digit_loop import PANEL, variant
from src.probes.robust20 import SEEDS, REPEAT, panel, arm_goal
from src.probes.synthetic_data_generator import NAMES
from src.quickcheck import read, validate
from src.verify_submissions import current_files


class Trials(unittest.TestCase):
    def compare(self, task):
        path = current_files()[task - 1]
        ids = {r["sample_id"] for r in read(path)}
        return [validate(read(f), ids, task, LIMITS, NAMES) for f in (path, FILES[task - 1])]

    def test_archive(self):
        check()
        report = read(REPORT)
        self.assertEqual(report["controls"], [True] * 4)
        self.assertEqual([report["public"][n]["changed"] for n in VERSIONS], [10, 1, 13])
        self.assertEqual(report["sample"][VERSIONS[0]]["before"], report["sample"][VERSIONS[0]]["after"])
        for split in ("sample", "synthetic"):
            for r in ("gcc11_cache", "gcc15_cache"):
                branch = report[split][VERSIONS[1]] if split == "sample" else report[split]
                self.assertEqual(branch[r]["V13"], branch[r]["V14"])

    def test_grade_limits(self):
        a, b = self.compare(1)
        self.assertEqual(sum(a[k] != b[k] for k in a), 10)
        for k in a:
            self.assertLessEqual(abs(a[k]["total_score"] - b[k]["total_score"]), 1)
            for name in ("compilable", "io_format", "code_quality"):
                self.assertEqual(a[k]["rubric"][name], b[k]["rubric"][name])
        pred = [[v[k]["total_score"] for k in a] for v in (a, b)]
        for sign, target, weights in [(1, "0.93034", (0, 101289, 13214)), (-1, "0.90935", (99304, 0, 8255))]:
            margin = check_margin(pred, [(F("0.918"), F("0.8323"))], sign, F(target), [weights])
            self.assertLess(margin, 0)

    def test_grade_abstains(self):
        row = dict(x=dict(multi=True), v5=[1, 0, 0, 0, 0, 0])
        self.assertIsNone(rubric(row, [{}, {}], [[1, 1, 1, 1]] * 2))
        row["x"] = dict(
            multi=False, compiled=True, hard=False, pow=False, counts={"time": 0}, kind="uniq", loop=True
        )
        row["v5"] = [1, 1, 4, 2, 1, 1]
        ok = dict(ordinary=["ok"] * 5, boundary=["ok"] * 9, large=["ok"] * 5)
        fail = dict(ok, boundary=["wrong"] + ["ok"] * 8)
        self.assertIsNone(rubric(row, [ok, fail], [[1, 4, 2, 1]] * 2))
        self.assertEqual(rubric(row, [fail, fail], [[1, 4, 2, 1]] * 2)[1], {3: 1})

    def test_panel_inputs(self):
        self.assertEqual(len(set(PANEL)), 55)
        for seed in SEEDS + REPEAT:
            for label, n in panel("arm", seed):
                self.assertTrue(1 <= n <= 10**9)
                if label == "positive":
                    self.assertEqual(arm_goal(n), "True")
            for _, pair in panel("name", seed):
                self.assertTrue(all(1 <= len(w) <= 10 and w.isalpha() and w.islower() for w in pair))
            for _, arr in panel("uniq", seed):
                self.assertTrue(1 <= len(arr) <= 10000 and max(map(abs, arr)) <= 10**9)

    def test_loop_boundary(self):
        self.assertIsNone(variant("while (n > 0) n /= 10;"))
        self.assertIsNone(variant("// while(n%10>0)"))
        self.assertNotIn("%", variant("while (n%10 != 0) n /= 10;"))
        a, b = self.compare(2)
        self.assertEqual(sum(4 in ids_of(row["taxonomy_error"]) for row in a.values()), 20)
        (k,) = [k for k in a if a[k] != b[k]]
        self.assertEqual(ids_of(b[k]["taxonomy_error"]), ids_of(a[k]["taxonomy_error"]) | {4})

    def test_feedback_changes(self):
        a, b = self.compare(3)
        changed = [k for k in a if a[k] != b[k]]
        self.assertEqual(len(changed), 13)
        self.assertEqual(sum(b[k]["taxonomy_error"] != a[k]["taxonomy_error"] for k in changed), 5)
        for k in changed:
            labels = ids_of(b[k]["taxonomy_error"])
            if labels == {2}:
                self.assertEqual(ids_of(a[k]["taxonomy_error"]), {2, 3})
                self.assertIn("đầu ra trống", b[k]["feedback"])
            else:
                self.assertEqual(labels, {3})
                self.assertTrue(a[k]["feedback"].startswith(b[k]["feedback"] + " Kiểm tra riêng"))
                self.assertIn("P1 là câu tiên quyết", b[k]["feedback"])
        old = dict(taxonomy_error=[NAMES[1], NAMES[2]], feedback="old")
        x = [dict(compiled=True, counts={"silent": 28})] * 2
        for level in (1, 2, 3):
            self.assertEqual(revise(old, level, x, [{"g": ["empty"]}, {"g": ["wrong"]}]), (None, old))
            rule, new = revise(old, level, x, [{"g": ["empty"]}] * 2)
            if level == 1:
                self.assertEqual(new, old)
            else:
                self.assertEqual(rule, "empty_output")
                self.assertFalse(audit(new["feedback"], level, [2]))
                self.assertFalse(leakage(new["feedback"], level))
