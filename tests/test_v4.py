import unittest

from src.grading.v4 import EDGE, FUNC, compiler_excerpt, feedback_v3, refine_v4
from src.grading.guided_feedback import leakage


def row(**kw):
    x = dict(kind="list", multi=True, compiled=True, blank=False, commented=False, missing=[],
             data=[1, 1, 1.0], parts={"1": [1, 1, 1.0], "2": "ok", "3": "ok", "4": "ok"},
             pass1=True, raw={"compile": True}, good=False, counts={}, hard=False, blocked=False,
             pow=False, main=False)
    x.update(kw)
    return x


class RefineV4(unittest.TestCase):
    def test_edge_case_is_never_predicted(self):
        self.assertEqual(refine_v4(row(multi=False, kind="arm"), {}, {3, EDGE}), {3})

    def test_missing_part_is_not_a_function_error(self):
        x = row(missing=["4"], parts={"1": [1, 1, 1.0], "2": "ok", "3": "ok"})
        self.assertEqual(refine_v4(x, {}, {FUNC}), set())

    def test_placeholder_return_compile_error_keeps_only_compile(self):
        x = row(compiled=False, raw={"err": "return-statement with no value, in function returning 'Node*'", "line": 9})
        self.assertEqual(refine_v4(x, {}, {1, FUNC}), {1})

    def test_signature_mismatch_keeps_function_error(self):
        x = row(compiled=False, raw={"err": "no matching function for call to 'getline'", "line": 9})
        self.assertEqual(refine_v4(x, {}, {1, FUNC}), {1, FUNC})

    def test_conversion_failure_keeps_function_error(self):
        x = row(pass1=False, missing=["2", "3", "4"], data="crash")
        self.assertEqual(refine_v4(x, {"issues": {"1": ["conversion", None]}}, {FUNC}), {FUNC})

    def test_return_issue_only_counts_for_written_parts(self):
        x = row(missing=["2"])
        self.assertEqual(refine_v4(x, {"issues": {"2": ["return", 5]}}, {FUNC}), set())
        self.assertEqual(refine_v4(x, {"issues": {"3": ["return", 5]}}, {FUNC}), {FUNC})

    def test_single_problem_function_label_untouched(self):
        self.assertEqual(refine_v4(row(multi=False, kind="arm"), {}, {FUNC}), {FUNC})


class FeedbackV3(unittest.TestCase):
    def test_part_status_and_level_two_compliance(self):
        x = row(missing=["4"], parts={"1": [1, 1, 1.0], "2": "ok", "3": "wrong"})
        text = feedback_v3(x, {3}, {}, 2)
        self.assertTrue(text.startswith("P1 đúng. P2 đúng."))
        self.assertIn("P4 chưa làm.", text)
        self.assertFalse(leakage(text, 2))

    def test_compiler_excerpt_has_no_code_symbols(self):
        x = row(compiled=False, raw={"err": "expected ';' after struct definition", "line": 15})
        text = compiler_excerpt(x)
        self.assertIn("dòng 15", text)
        self.assertFalse(leakage(text, 2))

    def test_compiler_excerpt_strips_library_prefixes(self):
        x = row(compiled=False, raw={"err": "could not convert 'g' from 'std::vector<General>' to 'General'", "line": 3})
        self.assertNotIn("std::", compiler_excerpt(x))


if __name__ == "__main__":
    unittest.main()
