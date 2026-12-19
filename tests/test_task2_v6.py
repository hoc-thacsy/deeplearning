import unittest

from src.grading.task2_v6 import refine_v6


def record(**kwargs):
    return dict(multi=True, compiled=True, pass1=True, missing=["3"],
                parts={}, data=[1, 1, 1]) | kwargs


class RefineV6Tests(unittest.TestCase):
    def test_missing_secondary_is_logic(self):
        original = {6, 7, 8}
        self.assertEqual(refine_v6(record(), {"issues": {}}, original), {3, 7, 8})
        self.assertEqual(original, {6, 7, 8})

    def test_preserve_separate_function_evidence(self):
        for key, fault in [("2", "return"), ("1", "conversion")]:
            self.assertEqual(refine_v6(record(), {"issues": {key: [fault, 12]}}, {6}), {3, 6})

    def test_empty_body_return_is_not_independent_evidence(self):
        self.assertEqual(refine_v6(record(), {"issues": {"3": ["return", 42]}}, {6}), {3})

    def test_keep_v3_outside_scope(self):
        for fields in [dict(multi=False), dict(compiled=False), dict(pass1=False), dict(missing=[]),
                       dict(missing=["1", "3"]), dict(parts={"limited": True})]:
            with self.subTest(fields=fields):
                self.assertEqual(refine_v6(record(**fields), {"issues": {}}, {6, 7}), {6, 7})

    def test_failed_probe_is_inconclusive(self):
        for detail in [{}, {"probe_error": True, "issues": {}}]:
            self.assertEqual(refine_v6(record(), detail, {6}), {6})
