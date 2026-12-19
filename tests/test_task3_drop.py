from itertools import combinations
import unittest

from archive.experiments.audit_task3_drop import changes, f1_drop_bound


class Task3DropTests(unittest.TestCase):
    def test_changes_ignore_tag_order(self):
        a = dict(taxonomy_error=["a", "b"], feedback="old")
        self.assertEqual(changes(a, dict(a, taxonomy_error=["b", "a"])), "unchanged")
        self.assertEqual(changes(a, dict(a, feedback="new")), "text_only")
        self.assertEqual(changes(a, dict(a, taxonomy_error=[])), "labels_only")
        self.assertEqual(changes(a, dict(taxonomy_error=[], feedback="new")), "both")

    def test_bound_matches_exhaustive_toy_example(self):
        def score(pred, actual):
            n = len(pred) + len(actual)
            return 2 * len(pred & actual) / n if n else 1

        possible = [set(c) for n in range(5) for c in combinations(range(4), n)]
        for a in possible:
            for b in possible:
                if b <= a:
                    expected = max(score(a, g) - score(b, g) for g in possible)
                    self.assertAlmostEqual(f1_drop_bound(len(a), len(b), 4), expected)
