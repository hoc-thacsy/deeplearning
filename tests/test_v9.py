import unittest
from unittest.mock import patch
from pathlib import Path
from tempfile import TemporaryDirectory

from src.probes.probe_v9 import cases, with_zero, classify_output
from src.tasks.task2_v9 import drop_io
from src.models.run_bandit import f1
from src.models.joint_llm import make_prompt
from src.experiments.eda_v9 import constraint_audit
from src.reproduce_best import feedback_level
from src import verify_submissions


class ReleaseTests(unittest.TestCase):
    def test_damaged_math_counts_programs_once(self):
        exams = {"x": {"statement": "$1  n  10000$ and $-10^9  a_i  10^9$"},
                 "y": {"statement": "$1 <= n <= 10^9$ and $1 < i < 10$"}}
        rows = {i: {"input": {"exam_id": k}} for i,k in enumerate("xxy")}
        self.assertEqual(constraint_audit(exams,rows), dict(exams=2, affected_exams=1,
            ranges_without_operators=2, affected_programs=2, explicit_armstrong_bounds=1))

    def test_public_best_only(self):
        with TemporaryDirectory() as tmp, patch.object(verify_submissions,"RESULTS_DIR",Path(tmp)):
            rows = list(verify_submissions.catalog())
            self.assertEqual([r[0] for r in rows], [1, 2, 3])
            self.assertEqual([r[2] for r in rows], [verify_submissions.V4_SHA,
                             verify_submissions.V9_SHA, verify_submissions.EXPECTED[2]])
            self.assertTrue(all(r[1].is_relative_to(Path(tmp)/"NOP_BAI/01_TOT_NHAT") for r in rows))
            bad = Path(tmp)/"runs/reproduced/task3/predictions.json"
            bad.parent.mkdir(parents=True)
            bad.write_bytes(b"[]")
            with self.assertRaises(ValueError):
                verify_submissions.restore_v6()
            self.assertFalse(rows[2][1].exists())
            with self.assertRaises(ValueError):
                verify_submissions.verify(3,bad)

    def test_prompt_excludes_unrelated_fields(self):
        exam = dict(exam_id="EX02", exam_type="single_problem")
        code = "int main() {}"
        clean = make_prompt(exam, code)
        exam.update(feedback="forbidden", taxonomy_error=["forbidden"], target_feedback_level="Level 3")
        self.assertEqual(clean, make_prompt(exam, code))

    def test_unknown_or_unsupported_feedback_level(self):
        space = dict(feedback_level=[dict(level=v) for v in ("Level 1", "Level 4", "Level 11")])
        self.assertEqual(feedback_level("Level 1", space), 1)
        for level in ("Level 2", "Level 4", "Level 11"):
            with self.assertRaises(ValueError):
                feedback_level(level, space)


class CounterfactualTests(unittest.TestCase):
    def test_paired_inputs(self):
        positives = list(cases())
        zeros = list(with_zero())
        self.assertEqual(len(positives),18)
        self.assertEqual(len(zeros),18)
        for a,b in zip(positives,zeros):
            self.assertGreater(min(a), len(a))
            self.assertEqual(len(set(a)),len(set(b)))
            self.assertEqual(min(b),0)

    def test_count_is_ambiguous_for_zero(self):
        self.assertEqual(classify_output([0],"0"),"drops_zero")
        self.assertEqual(classify_output([0],"1 0"),"exact")
        self.assertEqual(classify_output([0,33],"1 33"),"drops_zero")
        self.assertEqual(classify_output([31,33],"31 33"),"no_header")
        self.assertEqual(classify_output([31,33],"n=2 31 33"),"other")

    def test_inconclusive_preserves_io(self):
        detail = dict(checks=[("ok",None)]*8+[("missing_count",None),("wrong_count",None)])
        self.assertTrue(drop_io(detail,dict(exact=18,drops_zero=18)))
        for counts in ({},dict(exact=36),dict(exact=17,drops_zero=19),
                       dict(exact=18,drops_zero=17,no_header=1),dict(exact=18,drops_zero=1)):
            self.assertFalse(drop_io(detail,counts))
        self.assertFalse(drop_io({},dict(exact=32,drops_zero=4)))

    def test_macro_fixed_label_space(self):
        gold = [{n} for n in range(1,10)]
        self.assertEqual(f1(gold,gold),(0.9,1.0))
        self.assertEqual(f1(gold,gold[:-1]+[set()])[0],0.8)
