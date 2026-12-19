"""Verify trial decisions and the aggregate QWK bound, with no student data."""

from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import product
from unittest import TestCase

from src.experiments.score_ceiling import target_margin, compare
from src.experiments.task1_v14 import multipart, partial
from src.paths import RESULTS_DIR
from src.probes.round17 import complete, evaluate_array, evaluate_name, panel
from src.probes.round17_multi import classify
from src.quickcheck import read
from src.verify_submissions import current_files


class TrialEvidence(TestCase):
    def test_panel_and_classification(self):
        self.assertEqual(len(list(panel("name", 27))), 48)
        self.assertEqual(len(list(panel("uniq", 27))), 54)
        self.assertEqual(evaluate_name(("aca", "cz"), "ac"), "ok")
        self.assertEqual(evaluate_name(("aca", "cz"), "a c"), "layout")
        self.assertEqual(evaluate_array([1, 2, 1, 3], "3 1 2 3 3"), "extra_tail")
        self.assertEqual(evaluate_array([1, 2, 1, 3], "3123"), "compact")
        self.assertEqual(classify("@V4[||A|B]", ["A", "B"]), "sentinel")
        self.assertEqual(classify("@V4[|B|A]", ["A", "B"]), "reversed")
        self.assertEqual(classify("@V4[|A|B]", ["A", "B"]), "ok")

    def test_partial(self):
        groups = {
            k: ["ok" if i < 4 else "valid"] * 16
            for i, k in enumerate(("one", "take", "cut", "equal", "skip", "long"))
        }
        self.assertTrue(complete("name", [groups, groups]))
        self.assertFalse(complete("name", [groups, dict(groups, cut=["ok"] * 15)]))
        x = dict(
            kind="name",
            multi=False,
            blocked=False,
            compiled=True,
            hard=False,
            pow=False,
            counts=Counter(),
            f=0.5,
        )
        row = dict(x=x, v5=[1, 1, 2, 1, 1, 1])
        votes = [[1, 2, 1, 1]] * 2
        self.assertEqual(partial(row, groups, votes), ("prefix_groups", {2: 3}))
        self.assertIsNone(partial(row, groups, [[1, 1, 1, 1], votes[0]]))
        self.assertIsNone(partial(row, dict(groups, one=["valid"] * 16), votes))
        self.assertIsNone(partial(row, dict(groups, skip=["crash"] * 16), votes))
        x["blocked"] = True
        self.assertIsNone(partial(row, groups, votes))

    def test_p3_requires_p1_and_independent_confirmation(self):
        x = dict(kind="list", compiled=True, multi=True, blocked=False, pass1=True, missing=[])
        row = dict(x=x, v5=[1, 1, 2, 1, 0, 1])
        success = dict(p1=True, p3=[True] * 6)
        self.assertEqual(multipart(row, [success] * 2, True), ("p3_confirmed", {4: 1}))
        self.assertIsNone(multipart(row, [success] * 2, False))
        self.assertIsNone(multipart(row, [success, dict(success, p1=False)], True))
        x["blocked"] = True
        self.assertIsNone(multipart(row, [success] * 2, True))


class QwkBound(TestCase):
    def test_exact_bound_on_toy_data(self):
        before = [0, 1, 2, 1]
        after = [0, 2, 1, 2]
        t, q, mae, b = map(Fraction, ("0.85", "0.8", "0.5", "0.156"))
        upper = target_margin(before, after, q, mae, t, b, 2)
        n = len(before)

        def residual(x, y, threshold):
            e = Fraction(sum((a - v) ** 2 for a in x for v in y), n)
            return (1 - threshold) * e - sum((a - v) ** 2 for a, v in zip(x, y))

        count = 0
        for y in product(range(3), repeat=n):
            if sum(abs(p - v) for p, v in zip(before, y)) <= mae * n and residual(before, y, q) <= 0:
                count += 1
                self.assertLessEqual(residual(after, y, t), upper)
        self.assertGreater(count, 0)

    def test_saved_candidate(self):
        trial = RESULTS_DIR / "NOP_BAI/02_THU_NGHIEM/Task1_V14/predictions.json"
        report = read(RESULTS_DIR / "runs/experiments/task1_v14/report.json")["public"]
        self.assertIsNone(report["public_score"])
        self.assertEqual(sha256(trial.read_bytes()).hexdigest(), report["sha256"])
        a, b = [
            {r["sample_id"]: r["output"]["total_score"] for r in read(p)} for p in (current_files()[0], trial)
        ]
        self.assertEqual(set(a), set(b))
        self.assertEqual(Counter(b[k] - a[k] for k in a), {0: 308, 1: 19, -1: 1})
        bound = target_margin(list(a.values()), [b[k] for k in a], 0.91465, 0.85675, 0.9284, 0.156)
        self.assertLess(bound, 0)
        self.assertEqual(str(bound), report["v14"]["certificate"]["margin"])
        self.assertEqual(compare("Task1_V14"), 0.9284)
