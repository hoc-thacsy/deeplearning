from collections import Counter
from unittest import TestCase

from src.experiments.audit_v11_policy import MODES, OUT, fields, match, verdict
from src.quickcheck import read
from src.submission_archive import digest
from src.verify_submissions import files_1201


class PolicyChecks(TestCase):
    def test_count_and_order_alone_are_insufficient(self):
        fields1 = fields("tree", ["An", "VN", "01-01-1900 AD", "01-01-1950 AD", "One|Two"])
        good = "@N 1\n@V " + "\t".join(fields1) + "\n"
        self.assertEqual(match("tree", [fields1], 0, good), "ok")
        self.assertEqual(match("tree", [fields1], 0, good.replace("1900", "1")), "dates")
        self.assertEqual(match("tree", [fields1], 0, good.replace("One\tTwo", "One|Two")), "nested_list")
        self.assertEqual(match("tree", [fields1], 0, good.replace("@N 1", "@N 0")), "record_count")
        self.assertEqual(match("tree", [fields1], 72, "@bad-count"), "nested_list")

    def test_requires_common_observation(self):
        cases = {
            "interface": "standard",
            "original_0": "ok",
            "lf_0": "ok",
            "original_20": "ok",
            "lf_20": "ok",
        }

        def compare(a, b=None):
            return verdict(dict(zip(MODES, [a, b or a], strict=True)))

        self.assertEqual(compare(cases), "full_match")
        conditional = dict(cases, original_0="record_count", lf_0="runtime")
        self.assertEqual(compare(conditional), "depends_on_input")
        self.assertEqual(compare(cases, conditional), "inconsistent")
        self.assertEqual(compare(dict(cases, interface="adapted")), "nonstandard_interface")
        self.assertEqual(compare(dict(conditional, original_20="dates", lf_20="dates")), "no_full_match")

    def test_aggregate_reconciles_with_frozen_v11(self):
        report = read(OUT / "report.json")
        t1, t2, _ = files_1201()
        self.assertEqual(report["scored_sha256"], [digest(t1), digest(t2)])
        grades = read(t1)
        tags = [r["output"]["taxonomy_error"] for r in read(t2)]
        self.assertEqual(Counter(t for row in tags for t in row), report["task2"]["public_counts"])
        self.assertEqual(Counter(str(len(row)) for row in tags), report["task2"]["public_cardinality"])
        totals = sum((Counter(v) for v in report["task1"].values()), Counter())
        self.assertEqual(totals["n"], 124)
        self.assertEqual(
            totals["all_zero"] + totals["compile_point_only"] + totals["passed_passed"], totals["n"]
        )
        self.assertEqual(
            totals["above_one"],
            sum(
                totals[k]
                for k in (
                    "full_match",
                    "nonstandard_interface",
                    "no_full_match",
                    "depends_on_input",
                    "inconsistent",
                )
            ),
        )
        self.assertEqual(len(grades), len(tags))
        self.assertGreater(report["task2"]["sample"]["macro"], report["task2"]["sample_top_two_only"])
