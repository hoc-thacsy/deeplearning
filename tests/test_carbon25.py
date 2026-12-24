"""Counterexamples for the Carbon review. Pure tests, no class data, API or C++ toolchain."""

import unittest
from unittest.mock import patch

from src.experiments import carbon25 as review
from src.probes import carbon25 as probe


class CarbonReviewTest(unittest.TestCase):
    def test_mask_only_the_new_vote(self):
        with patch.object(review, "refine", side_effect=lambda *a: a[-1] | {5}):
            info = {"checks": [["bounds", 12]]}
            self.assertEqual(review.no_bounds_vote("", {}, [], info, {3}), {3})
            self.assertEqual(review.no_bounds_vote("", {}, [], info, {3, 5}), {3, 5})
            with self.assertRaises(ValueError):
                review.no_bounds_vote("", {}, [], {}, {3})

    def test_intersection_can_lose_a_real_secondary_label(self):
        left = {1: dict(gold={1, 6}, V13={1, 6}), 2: dict(gold=set(), V13=set())}
        right = {2: left[2], 1: dict(gold={1, 6}, V13={1})}
        report = review.compare_samples(left, right)
        self.assertEqual(report["differing_rows"], 1)
        self.assertEqual(report["union"]["fn"], 0)
        self.assertEqual(report["intersection"]["fn"], 1)
        self.assertEqual(review.strong_mask({1, 6}), {1})
        self.assertEqual(review.strong_mask({2, 6}), {2, 6})

    def test_domains_preserve_order_and_multiplicity(self):
        for n in (10, 50):
            panels = probe.translations(n)
            for values in panels.values():
                self.assertEqual(len(values), n)
                self.assertTrue(all(-(10**9) <= x <= 10**9 for x in values))
                for x, a in zip(values, panels["base"], strict=True):
                    for y, b in zip(values, panels["base"], strict=True):
                        self.assertEqual((x < y, x == y), (a < b, a == b))

    def test_singleton_and_zero_are_different(self):
        states = {key: "ok" for key in probe.panel()}
        states["one_zero"] = probe.outcome([0], 0, "0", 1)
        self.assertEqual(probe.signals(states), ["unclassified"])
        states["one"] = probe.outcome([17], 0, "0", 1)
        self.assertEqual(probe.signals(states), ["singleton"])
        states["two_zero"] = "omits_zero"
        states["zero"] = "omits_zero"
        states["permuted"] = "sorted"
        self.assertEqual(probe.signals(states), ["drops_zero", "sorts"])

    def test_distinguish_length_sweep_from_value_test(self):
        states = {key: "ok" for key in probe.panel()}
        states["negative"] = "bounds"
        self.assertEqual(probe.signals(states), ["bounds_other_input"])
        states["10000"] = "bounds"
        self.assertEqual(probe.signals(states), ["bounds_from_10000"])
        states["100"] = "bounds"
        self.assertEqual(probe.signals(states), ["bounds_irregular"])
