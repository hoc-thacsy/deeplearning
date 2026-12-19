from collections import Counter
import unittest

from src.grading.feedback_audit import audit
from src.grading.improve_task13 import feedback, grade, tags_for
from src.probes.probe_task13 import normalized_answer, unwrap


def example(**overrides):
    x = dict(kind="uniq", compiled=True, multi=False, blocked=False, blank=False, data="unknown",
             commented=False, model=[0]*7, counts=Counter(wrong=4), good=False,
             hard=False, pow=False, eff=True, f=0)
    x.update(overrides)
    return dict(x=x, detail={}, v3={3})


class Task13Tests(unittest.TestCase):
    def test_no_count_only_credit(self):
        self.assertFalse(normalized_answer("uniq", "2 8 3", "2"))
        self.assertFalse(normalized_answer("uniq", "1 1", "1"))
        self.assertFalse(normalized_answer("uniq", "2 8 3", "3 8"))
        self.assertTrue(normalized_answer("uniq", "2 8 3", "8 3"))
        self.assertTrue(normalized_answer("uniq", "2 -8 3", "values: 2 -8 3"))
        self.assertFalse(normalized_answer("arm", "True", "True False"))

    def test_unwrap_only_whole_commented_program(self):
        comment = "// #include<iostream>\n// int main(){}"
        self.assertIn("main", unwrap(comment))
        self.assertFalse(unwrap(comment + "\nint main(){}"))
        self.assertFalse(unwrap("// description"))

    def test_original_not_compilable_when_recovered_copy_runs(self):
        r = example(compiled=False, blank=True, commented=True)
        retry = dict(unwrapped=True, results=["ok"]*10)
        self.assertEqual(grade(r, retry)[0], [0, 0, 4, 0, 0, 1])
        self.assertEqual(sum(grade(r, retry, comment_credit=False)[0]), 0)
        self.assertEqual(sum(grade(r, dict(unwrapped=True, results=["silent"]*10))[0]), 0)

    def test_gate_survives_retry(self):
        r = example(multi=True, blocked=True, kind="list")
        self.assertEqual(sum(grade(r, dict(results=["ok"]*10))[0]), 1)

    def test_partial_credit_and_io_separate(self):
        r = example()
        points, reason = grade(r, dict(results=["presentation"]*8 + ["wrong_count"]*2))
        self.assertEqual(reason, "partial_output")
        self.assertEqual(points[1:3], [0, 3])
        self.assertEqual(grade(r, dict(results=["presentation"] + ["wrong_count"]*9))[1], "original")

    def test_extra_failure_requires_agreement(self):
        r = example(good=True, counts=Counter(ok=2), raw=dict(tests=["ok"]*2))
        retry = dict(results=["ok", "ok", "wrong_count"])
        self.assertEqual(grade(r, retry)[1], "original")
        r["detail"]["checks"] = [("ok", None), ("ok", None), ("wrong_count", None)]
        self.assertEqual(grade(r, retry)[0][3], 1)

    def test_return_and_timeout(self):
        r = example(counts=Counter(time=3))
        r["detail"]["checks"] = [("return", 12)]*5
        self.assertEqual(sum(grade(r, dict(results=["timeout"]*2))[0]), 2)
        self.assertEqual(grade(r, dict(results=["timeout", "ok"]))[1], "original")

    def test_levels_and_hint(self):
        r = example()
        r["detail"]["checks"] = [("duplicate", None)]
        for level in (1, 2, 3):
            t = feedback(r, tags_for(r), level, {})
            self.assertFalse(audit(t, level, [3]))
            self.assertEqual(t.count("Em thử"), int(level == 3))
            self.assertEqual("giá trị lặp" in t, level != 1)

    def test_no_compiler_repair(self):
        r = example(compiled=False, raw={"err": "not declared; did you mean 'fix'?", "line": 12}, main=True)
        t = feedback(r, {1}, 2, {})
        self.assertNotIn("did you mean", t)
        self.assertFalse(audit(t, 2, [1]))
