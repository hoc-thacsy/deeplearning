import unittest

from src.experiments.task3_v9 import (
    CASES, check_change, common_cases, describe, edit, forbidden_power, observation,
)


class EvidenceTests(unittest.TestCase):
    def test_two_compilers_must_agree_on_case_and_line(self):
        first = [["bounds", 5], ["bounds", 7], ["wrong_count", None]]
        second = [["bounds", 8], ["bounds", 7], ["ok", None]]
        self.assertEqual(common_cases("uniq", first, second), [(1, "bounds", 7)])
        self.assertEqual(common_cases("uniq", first, []), [])

    def test_out_of_bounds_requires_an_actual_violation(self):
        stdin, expected = CASES["uniq"][0]
        for index in (-1, 2, 3):
            log = f"main.cpp:7:9: runtime error: index {index} out of bounds for type 'int [3]'"
            rec = observation("uniq", stdin, expected, 1, log, 7)
            self.assertEqual(rec["issue"], "bounds")
            self.assertEqual("index" in rec, index != 2)

    def test_unparsed_bound_is_not_invented(self):
        log = "main.cpp:7:9: runtime error: index -1 out of bounds for type 'array'"
        rec = observation("uniq", *CASES["uniq"][0], 1, log, 12)
        self.assertNotIn("index", rec)
        self.assertIsNone(describe("uniq", dict(rec,case=0)))

    def test_multiplication_overflow(self):
        log = "main.cpp:2:4: runtime error: signed integer overflow: 1000000 * 1000000 cannot be represented in type 'int'"
        rec = observation("arm", *CASES["arm"][0], 1, log, 5)
        self.assertEqual(rec, dict(issue="overflow", line=2, operation="nhân"))
        self.assertNotIn("operation", observation("arm", *CASES["arm"][0], 0, log, 5))

    def test_format_not_confused_with_impossible_prefix(self):
        rec = observation("name", "a b\n", "ab", 0, "Name: q", 3)
        self.assertEqual(rec["issue"], "unparsed")

    def test_length_and_count_are_distinct(self):
        short = observation("uniq", *CASES["uniq"][1], 0, "3 2 4", 3)
        over = observation("uniq", *CASES["uniq"][1], 0, "4 2 1 4", 3)
        self.assertEqual(short["length"], "ít")
        self.assertNotIn("direction", short)
        self.assertEqual(over["direction"], "nhiều")

    def test_forbidden_call_requires_both_rule_and_code(self):
        spec = "*Notes: Do not use* `pow`."
        source = '// x=pow(2,3);\ncout<<"a=pow(1,2)";\na += std::pow(x,n);'
        self.assertEqual(forbidden_power(source, spec), 3)
        self.assertIsNone(forbidden_power(source, "Compute integer powers"))
        self.assertIsNone(forbidden_power(source.rsplit("\n",1)[0], spec))
        self.assertIsNone(forbidden_power("#define pow(x,y) mine(x,y)\na=pow(2,3);", spec))


class GenerationTests(unittest.TestCase):
    rec = dict(issue="bounds", line=5, index=-1, size=4, case=23)
    before = "Ở phần loại trùng, chỉ số truy cập vượt giới hạn của mảng hoặc chuỗi."

    def test_no_level_one_or_unlabelled_edit(self):
        for level, tags in ((1,[5]), (3,[])):
            self.assertEqual(edit(self.before, "uniq", level, tags, self.rec), self.before)

    def test_no_inferred_io_fault_from_bounds(self):
        tags = [2,3,4,5]
        self.assertEqual(edit(self.before, "uniq", 3, tags, self.rec), self.before)
        rec = dict(self.rec, secondary=dict(issue="silent",line=None,case=2))
        changed = edit(self.before, "uniq", 3, tags, rec)
        self.assertIn("không in kết quả", changed)
        self.assertIn("chỉ số âm", changed)
        self.assertEqual(changed.count("Em thử "), 1)
        check_change("uniq", 3, tags, changed, rec)

    def test_level_two_no_hint_or_unrelated_edit(self):
        changed = edit(self.before, "uniq", 2, [5], self.rec)
        self.assertIn("chỉ số âm", changed)
        self.assertNotIn("Em thử ", changed)
        self.assertEqual(edit("Một lỗi khác.", "uniq", 2, [5], self.rec), "Một lỗi khác.")
        check_change("uniq", 2, [5], changed, self.rec)

    def test_grounding_blocks_invented_numbers_and_code(self):
        text = edit(self.before, "uniq", 3, [5], self.rec)
        for suffix in (" Dòng 991.", " cout << x;"):
            with self.assertRaises(ValueError):
                check_change("uniq", 3, [5], text + suffix, self.rec)


if __name__ == "__main__":
    unittest.main()
