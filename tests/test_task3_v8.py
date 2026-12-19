import unittest

from src.experiments.task3_v8 import (
    CONDITION, PREFIX, csv_edit, csv_symptoms, later_edit, prefix_edit, repeated_prefix, revise,
)
from src.grading.feedback_audit import audit
from src.grading.guided_feedback import RESULTS, leakage
from src.grading.v4 import LABEL_SENTENCE


def name_text(bug="invalid_prefix"):
    return f"Ở phần ghép tên, {RESULTS[bug][0]}. " + LABEL_SENTENCE[3][0]


class PrefixTests(unittest.TestCase):
    def test_distinct_inputs_only(self):
        pair = ("equal", ("zz", "zy"), "excess_prefix")
        other = ("equal", ("yy", "yz"), "excess_prefix")
        self.assertEqual(repeated_prefix([pair, pair]), [])
        self.assertEqual(repeated_prefix([pair, other]), [("equal", "excess_prefix", 2)])
        self.assertEqual(repeated_prefix([pair, ("less", other[1], other[2])]), [])
        self.assertEqual(repeated_prefix([pair, ("equal", other[1], "nonminimal")]), [])

    def test_no_confirmed_symptom(self):
        old = name_text()
        self.assertEqual(prefix_edit(old, [("equal", "invalid_prefix", 1)]), old)
        self.assertEqual(prefix_edit(old, []), old)
        self.assertEqual(prefix_edit("Không có câu chung.", [("equal", "invalid_prefix", 2)]),
                         "Không có câu chung.")

    def test_new_witness_keeps_distinct_primary(self):
        old = name_text("excess_prefix")
        text = prefix_edit(old, [("equal", "excess_prefix", 3), ("greater", "invalid_prefix", 2)])
        self.assertIn(RESULTS["excess_prefix"][0], text)
        self.assertIn(PREFIX["invalid_prefix"], text)
        self.assertIn(CONDITION["greater"], text)
        self.assertNotIn(LABEL_SENTENCE[3][0], text)
        self.assertFalse(audit(text, 2, [3, 8]))
        self.assertFalse(leakage(text, 2))

    def test_level_and_compilation_guard(self):
        old = name_text()
        row = dict(x=dict(compiled=True, kind="name", blank=False, multi=False))
        obs = [("equal", "invalid_prefix", 3)]
        for n in (1, 3):
            self.assertEqual(revise(row, {3}, n, old, obs, {}, "ABC"), old)
        self.assertNotEqual(revise(row, {3}, 2, old, obs, {}, "ABC"), old)
        self.assertEqual(revise(row, set(), 2, old, obs, {}, "ABC"), old)
        row["x"]["compiled"] = False
        self.assertEqual(revise(row, {3}, 2, old, obs, {}, "ABC"), old)


class FileTests(unittest.TestCase):
    rows = [[n, "Location", "01-01-1900", "01-01-1901", "", "", "G1;G2"] for n in ("A", "B")]
    output = ("@N 2\n@R 0|A|Location|01-01-1900|01-01-1901|2\n@F 0|G1\n"
              "@R 1|B|Location|01-01-1900|01-01-1901|2\n@F 1|G1\n")

    def check(self, msg):
        return csv_symptoms("battle", self.rows, msg)

    def test_distinct_diagnostics(self):
        self.assertEqual(self.check(self.output), [])
        self.assertEqual(self.check("@N 1\n"), ["short"])
        self.assertEqual(self.check("@N 3\n"), ["extra"])
        changed = self.output.replace("|A|", "|X|")
        self.assertEqual(self.check(changed), ["name"])
        swapped = changed.replace("|B|", "|A|").replace("|X|", "|B|")
        self.assertEqual(self.check(swapped.replace("Location", "Unknown")), ["order"])
        self.assertEqual(self.check(self.output.replace("Location", "Unknown")), ["location"])
        self.assertEqual(self.check(self.output.replace("G1", "G2")), ["item_first"])
        self.assertEqual(self.check(self.output.replace("|2", "|1")), ["item_count"])

    def test_fail_closed_on_missing_or_ambiguous_records(self):
        for out in ("", "@N 2\n", self.output * 2, self.output.replace("@R 0", "@R 1")):
            self.assertIsNone(self.check(out))

    def test_explain_only_confirmed_field(self):
        old = "P1 đọc đủ bản ghi, đúng tên và thứ tự, nhưng danh sách tướng chưa khớp với tệp."
        self.assertEqual(csv_edit(old, "battle", []), old)
        self.assertEqual(csv_edit(old, "battle", ["birth"]), old)
        self.assertIn("số lượng tướng", csv_edit(old, "battle", ["item_count"]))
        self.assertIn("tướng đầu tiên", csv_edit(old, "battle", ["item_first"]))


class IndependentParts(unittest.TestCase):
    x = dict(pass1=True, blocked=False, parts={}, missing=[], kind="list")
    old = "P1 đúng trên các tệp thử."

    def test_respects_prerequisite_and_known_states(self):
        for override in (dict(pass1=False), dict(blocked=True), dict(parts={"2":"ok"}), dict(missing=["2"])):
            self.assertEqual(later_edit(self.old, dict(self.x, **override), {"2":"wrong"}), self.old)
        for value in ("unsupported", None):
            self.assertEqual(later_edit(self.old, self.x, {"2":value}), self.old)

    def test_result_distinct_from_runtime_error(self):
        text = later_edit(self.old, self.x, {"2":"ok", "3":"wrong", "4":"crash"})
        self.assertIn("P2 cho kết quả đúng", text)
        self.assertIn("P3, tên người có tuổi thọ cao nhất", text)
        self.assertIn("P4 dừng bất thường", text)
        self.assertFalse(audit(text, 2, [3, 6]))
        self.assertFalse(leakage(text, 2))

    def test_insert_before_missing_later_parts(self):
        text = later_edit(self.old + " P3 chưa làm. P4 chưa làm.", self.x, {"2":"wrong"})
        self.assertLess(text.index("P2"), text.index("P3"))
        self.assertTrue(text.endswith("P3 chưa làm. P4 chưa làm."))


if __name__ == "__main__":
    unittest.main()
