import unittest
from collections import Counter

from src.experiments.task1_v9 import rule, multi
from src.probes.task1_v9 import fresh, status


def record(kind="uniq", fraction=.8, pts=(1, 1, 3, 1, 1, 1)):
    x = dict(multi=False, kind=kind, blank=False, compiled=True, hard=False, pow=False,
             f=fraction, counts=Counter())
    return dict(x=x, v5=pts, detail=dict(checks=[["ok", None]] * 25))


def pair(values):
    return dict(plain=values, optimized=values)


class Task1V9Tests(unittest.TestCase):
    def test_new_cases_and_oracles(self):
        for kind in ("name", "uniq"):
            self.assertEqual(len(fresh(kind)), 24)
            for stdin, answer in fresh(kind):
                self.assertEqual(status(kind, stdin, answer, 0, answer), "ok")
                if kind == "uniq":
                    n, *values = map(int, stdin.split())
                    self.assertEqual(n, len(values))
                    expected = sorted(set(values), key=values.index)
                    self.assertEqual(list(map(int, answer.split())), [len(expected), *expected])
                else:
                    a, b = stdin.split()
                    keep = a[0]
                    for letter in a[1:]:
                        if letter >= b[0]:
                            break
                        keep += letter
                    self.assertEqual(keep + b[0], answer)

    def test_require_exact_comparison_after_nul(self):
        self.assertEqual(status("name", "aa b", "aab", 0, "aa\0b"), "nul")
        self.assertNotEqual(status("name", "aa b", "aab", 0, "zaa\0b"), "nul")
        self.assertNotEqual(status("name", "aa b", "aab", 1, "aa\0b"), "nul")

    def test_core_requires_44_successes(self):
        r = record()
        old, hold, new = ["ok"] * 24, ["ok"] * 16, ["ok"] * 20 + ["wrong"] * 4
        self.assertEqual(rule(r, pair(old), hold, new), ("core_uniq", {2: 4}))
        for block in (old, hold, new):
            block[0] = "wrong"
            self.assertIsNone(rule(r, pair(old), hold, new))
            block[0] = "ok"
        self.assertIsNone(rule(r, dict(plain=old, optimized=[]), hold, new))
        self.assertIsNone(rule(r, pair(old), hold, ["ok"] * 16 + ["crash"] * 8))

    def test_no_reduction_for_correct_but_nonminimal_prefix(self):
        r = record("name", .2, (1, 1, 2, 1, 1, 1))
        self.assertIsNone(rule(r, pair(["invalid"] * 24), [], ["nonminimal"] * 24))
        self.assertEqual(rule(r, pair(["invalid"] * 24), [], ["invalid"] * 24),
                         ("invalid_prefix", {2: 1}))

    def test_peak_credit_requires_both_large_cases(self):
        r = record(pts=(1, 1, 4, 1, 0, 1))
        old = ["ok"] * 22 + ["wrong"] * 2
        new = ["ok"] * 24
        self.assertEqual(rule(r, pair(old), ["ok"] * 16, new), ("peak_completed", {4: 1}))
        new[-1] = "wrong"
        self.assertIsNone(rule(r, pair(old), ["ok"] * 16, new))

    def test_p1_gate_and_missing_weight(self):
        x = dict(compiled=True, blocked=False, pass1=True, missing=["3"], kind="list",
                 data=[1, 1, 1], small=[1, 1, 1])
        row = dict(x=x, v5=[1, 1, 2, 1, 1, 1], p2=["ok"] * 5)
        self.assertEqual(multi(row, ["ok"]*5, ["ok"]*3), ("p2_limits", {3: 2}))
        for flag in (dict(pass1=False), dict(blocked=True), dict(compiled=False),
                     dict(missing=["4"]), dict(small=[1, 1, 0])):
            self.assertIsNone(multi(dict(row, x=dict(x, **flag)), ["ok"]*5, ["ok"]*3))

    def test_reverse_credit_excludes_record_loss(self):
        x = dict(compiled=True, blocked=False, pass1=True, missing=[], kind="battle",
                 data=[1, 1, 1], small=[1, 1, 1])
        row = dict(x=x, v5=[1, 1, 2, 0, 0, 1], p2=["wrong", "ok"] + ["wrong"] * 3)
        tests = ["reverse", "ok"] + ["reverse"] * 3
        self.assertEqual(multi(row, tests, []), ("p2_reversed", {4: 1}))
        tests[2] = "wrong"
        self.assertIsNone(multi(row, tests, []))
