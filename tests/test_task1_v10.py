import unittest

from src.experiments.task1_v10 import proposal
from src.probes.task1_v10 import expected_record, queries


class Task1V10Tests(unittest.TestCase):
    def setUp(self):
        self.good = dict(p1=["zero"], p3=[True] * 6)
        self.row = dict(x=dict(multi=True, compiled=True, blocked=False, pass1=True, missing=[]),
                        v5=[1, 1, 2, 1, 1, 1])

    def test_all_fields_and_item_order(self):
        general = ["A", "B", "07-08-0100 BC", "01-01-0020 AD", "C|D"]
        self.assertEqual(expected_record("list", general), "@V A|B|7|8|100|BC|1|1|20|AD|C|D")
        self.assertEqual(expected_record("battle", ["a","b","c","d","e","f","g;h"]), "@V a|b|c|d|g|h")

    def test_query_targets(self):
        for kind, expected in (("list", "A A A B C B"), ("tree", "2 1 1 1 0 0"),
                               ("battle", "2 6 4 0 1 2")):
            code, values = queries(kind, "int sentinel;")
            self.assertIn("int sentinel;", code)
            self.assertEqual(values, ["@V " + v for v in expected.split()])

    def test_just_one_point(self):
        self.assertEqual(proposal(self.row, self.good, self.good), ("p3_logic", {2: 3}))
        self.row["v5"][3] = 0
        self.assertEqual(proposal(self.row, self.good, self.good), ("p3_limits", {3: 1}))

    def test_never_release_p1_or_mismatched_checks(self):
        for flags in (dict(compiled=False), dict(pass1=False), dict(blocked=True), dict(missing=["4"])):
            row = dict(self.row, x=dict(self.row["x"], **flags))
            self.assertIsNone(proposal(row, self.good, self.good))
        for trial in (dict(self.good, p1=[]), dict(self.good, p3=[True]*5),
                      dict(self.good, p3=[True]*5+[False])):
            self.assertIsNone(proposal(self.row, trial, trial))
            self.assertIsNone(proposal(self.row, trial, self.good))
