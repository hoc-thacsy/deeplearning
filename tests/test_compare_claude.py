"""Hybrid decisions can be tested without the private course archive."""
import unittest

from src.experiments.compare_claude import (
    NAMES, allow_filter, changes, large_ok, level_one_hint, passed, per_example_f1, stable,
)
from src.grading.feedback_audit import audit
from src.grading.guided_feedback import leakage


def panel(kind="uniq", one=("ok","wrong"), two=None):
    return {"kind":kind, "runs":{"-O0":{"case":one}, "-O2":{"case":two if two is not None else one}}}


class Comparison(unittest.TestCase):
    def test_complete(self):
        self.assertFalse(passed([]))
        self.assertFalse(stable(panel()))
        self.assertTrue(stable(panel(one=["ok"])))
        self.assertFalse(stable(panel(one=["ok"], two=[])))
        self.assertFalse(stable({"runs":{"-O0":{"case":["ok"]}}}))
        self.assertFalse(large_ok([True]*5))
        self.assertFalse(large_ok([True]*5 + [False]))

    def test_deletion_only_on_strong_evidence(self):
        params = dict(score={"total_score":10}, tags=[NAMES[7]], proposal=[], panel=panel(one=["ok"]),
                      clean=True, large=[True]*6)
        self.assertTrue(allow_filter(**params))
        for key,val in (("tags",[NAMES[2]]),("tags",[NAMES[7],NAMES[2]]),("clean",False),
                        ("large",[]),("proposal",[NAMES[1]]),("score",{"total_score":9}),
                        ("panel",panel("name"))):
            self.assertFalse(allow_filter(**{**params,key:val}))

    def test_no_praise_without_support(self):
        self.assertIsNone(level_one_hint(panel(), []))
        for p in (panel(one=["ok"]),panel(one=["wrong"]),panel(two=["ok"]),
                  panel(one=["ok","timeout"]),panel(two=["ok","runtime"])):
            self.assertIsNone(level_one_hint(p, [NAMES[2]]))

    def test_hints_do_not_reveal_a_fix(self):
        for p in (panel(), panel("name"), panel("arm"), panel(one=["ok","runtime"])):
            hint = level_one_hint(p, [NAMES[2]])
            self.assertGreaterEqual(len(hint), 50)
            self.assertFalse(audit(hint, 1, [3]))
            self.assertFalse(leakage(hint, 1))

    def test_count_text_and_tags_separately(self):
        left = {"k":{"taxonomy_error":["a","b"],"feedback":"x"}}
        right = {"k":{"taxonomy_error":["b","c"],"feedback":"y"}}
        self.assertEqual(changes(left,right),dict(rows=1,removed={"a":1},added={"c":1},texts=1))
        self.assertEqual(per_example_f1([],[]), 1)
        self.assertEqual(per_example_f1(["a","b"],["b","c"]), .5)
        self.assertEqual(per_example_f1(["a"],[]), 0)
