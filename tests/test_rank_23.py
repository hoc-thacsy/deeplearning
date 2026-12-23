import unittest

from src.experiments.rank_23 import BEST, LIVE, scenario
from src.experiments.label_audit_23 import proposal


class December23(unittest.TestCase):
    def test_restore(self):
        self.assertEqual(scenario(LIVE), ((5, 5, 4), (4, 4)))
        self.assertEqual(scenario(BEST), ((5, 4, 4), (4, 4)))

    def test_podium_changes(self):
        self.assertEqual(scenario((9315, 3813, 5679)), ((3, 3, 3), (3, 4)))
        self.assertEqual(scenario((9345, 3813, 5679)), ((2, 3, 3), (3, 3)))
        self.assertEqual(scenario((9380, 3813, 5282)), ((1, 3, 4), (3, 3)))
        self.assertEqual(scenario((9345, 3907, 5893)), ((2, 2, 2), (1, 1)))

    def test_unanimous_only(self):
        row = dict(rule={8}, score_group=[0.9]*10, score_kind=[0.9]*10)
        self.assertEqual(proposal((row, row), 4, .85), {4, 8})
        self.assertIsNone(proposal((row, dict(row, score_group=[.1]*10)), 4, .85))
        self.assertIsNone(proposal((row, dict(row, rule={2})), 4, .85))
        negative = dict(row, score_group=[.1]*10, score_kind=[.1]*10)
        self.assertEqual(proposal((negative, negative), 8, .7), set())
        self.assertEqual(row["rule"], {8})
