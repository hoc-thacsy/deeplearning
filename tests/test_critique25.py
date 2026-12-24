"""Offline checks for the post-Proof25 review. No credentials or course inputs."""

import unittest
from src.experiments.critique25 import association, exclude, overlap
from src.probes.capacity25 import SIZES, cases, verdict


class CritiqueTests(unittest.TestCase):
    def test_fisher_and_sparse_pairs(self):
        labels = [{8, 3}] + [{8}] * 3 + [{3}] * 11 + [set()] * 17
        stats = association(labels, 8, 3)
        self.assertEqual(stats["expected"], 1.5)
        self.assertAlmostEqual(stats["pmi_bits"], -0.5849625)
        self.assertAlmostEqual(stats["fisher_less"], 0.51515573)
        self.assertIsNone(association([{8}, {3}], 8, 3)["pmi_bits"])

    def test_hierarchy_retains_other_tags(self):
        self.assertEqual(exclude({3, 5, 8, 9}), {8, 9})
        self.assertEqual(exclude({3, 4, 5}), {4, 5})
        self.assertEqual(exclude({1, 4}), {1, 4})
        self.assertEqual(exclude(set()), set())

    def test_jaccard_not_accuracy(self):
        self.assertAlmostEqual(overlap(set(range(32)), set(range(20)))["jaccard"], 0.625)
        self.assertIsNone(overlap(set(), set())["jaccard"])

    def test_panels_are_legal(self):
        for n in SIZES:
            panel = dict(cases(n))
            self.assertEqual(len(panel), 4)
            self.assertTrue(all(len(x) == n and all(abs(v) <= 10**9 for v in x) for x in panel.values()))
            self.assertEqual(panel["last"][:-1], panel["zero"][:-1])
            self.assertEqual(panel["zero"][-1], 0)
            self.assertEqual(len(set(panel["distinct"])), n)

    def test_dont_call_a_crash_an_incorrect_output(self):
        good = {n: {"test": ("ok", b"abc")} for n in SIZES}
        bad = {**good, 10000: {"test": ("wrong", b"def")}}
        crash = {**good, 100: {"test": ("runtime", b"")}}
        self.assertEqual(verdict([good, bad]), "unstable")
        self.assertEqual(verdict([bad, bad]), "fails_large")
        self.assertEqual(verdict([crash, crash]), "runtime")
        self.assertEqual(verdict([good, good]), "passed")
