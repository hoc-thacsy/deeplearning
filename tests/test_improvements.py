import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from archive.experiments.probe_task1_v3 import distinct, new_cases
from src.submission_archive import digest, historical
from archive.experiments.task1_v3 import adjust, efficiency
from src.grading.task2_v7 import FUNC, function_change, variants
from src.tasks.task3_v6 import LABEL_SENTENCE, one_hint


class Task2V7(unittest.TestCase):
    def setUp(self):
        self.x = dict(compiled=True, multi=True, missing=[], pass1=True, blocked=False, data="ok")

    def test_bare_return_preserves_compilation_and_other_labels(self):
        self.x.update(compiled=False, raw={"err":"return-statement with no value"})
        self.assertEqual(variants(self.x, {}, {1, FUNC, 9})["v7"], {1, 9})
        self.x["raw"]["err"] = "different error"
        self.assertEqual(variants(self.x, {}, {1, FUNC})["v7"], {1, FUNC})

    def test_missing_return_requires_location(self):
        self.x["multi"] = False
        for line in (None, 0, 15):
            out = variants(self.x, {"checks":[("return", line)]}, {3})["v7"]
            self.assertEqual(out, {3, FUNC} if line else {3})

    def test_skip_unavailable_function_and_failed_probe(self):
        d = {"issues":{"2":["return", 23]}}
        self.assertIsNone(function_change(self.x | {"missing":["2"]}, d))
        self.assertIsNone(function_change(self.x, d | {"probe_error":True}))

    def test_blocked_p1(self):
        self.x.update(pass1=False, blocked=True, data="crash")
        self.assertIsNone(function_change(self.x, {"issues":{"2":["conversion", 12]}}))
        d = {"issues":{"1":["conversion", 12]}}
        self.assertEqual(function_change(self.x, d), "conversion")
        d["issues"]["3"] = ["timeout", None]
        self.assertIsNone(function_change(self.x, d))


class Task1V3(unittest.TestCase):
    def test_doubling(self):
        self.assertEqual(efficiency([10, 20, 40, 80]), 1)
        self.assertEqual(efficiency([10, 40, 160, 640]), 0)
        for values in ([], [0, 1, 2, 3], [10, 40, 80, 200], [10, 40, 160]):
            self.assertIsNone(efficiency(values))

    def test_preserve_unrelated_scores_and_handle_incomplete_checks(self):
        pts = [1, 1, 4, 2, 1, 1]
        p = dict(visits=[10, 40, 160, 640], n=2, checks=[["ok", "ok"], ["ok", "ok"]])
        self.assertEqual(adjust(pts, "uniq", p), [1, 1, 4, 2, 0, 1])
        self.assertEqual(adjust(pts, "arm", p), pts)
        self.assertEqual(adjust(pts, "uniq", p | {"n":3}), pts)
        self.assertEqual(adjust(pts, "uniq", p | {"checks":[["ok","stop"],["stop","ok"]]}), pts)

    def test_case_generation(self):
        self.assertEqual(distinct([9, 0, 9, -1, 0])[1], "3 9 0 -1")
        self.assertEqual([len(list(new_cases(k))) for k in ("arm", "uniq", "name")], [28,18,18])


class Task3V6(unittest.TestCase):
    def test_keep_diagnoses_and_single_hint(self):
        primary = "Sai ở ca đầu. Em thử kiểm tra số âm."
        diagnosis, hint = LABEL_SENTENCE[3]
        old = " ".join([primary, diagnosis, hint])
        for level in (1, 2):
            self.assertEqual(one_hint(old, primary, level), old)
        new = one_hint(old, primary, 3)
        self.assertEqual(new, "Sai ở ca đầu. " + diagnosis + " Em thử kiểm tra số âm.")
        self.assertEqual(one_hint(new, primary, 3), new)
        self.assertEqual(one_hint(old, "", 3), old)


class Archive(unittest.TestCase):
    def test_read_only_fallback_checks_hash_and_prefers_new_file(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            old, stored = root/"predictions.json", root/"archive.json"
            index = root/"danh_muc.csv"
            stored.write_bytes(b"[]")
            index.write_text("original,current,group,sha256\npredictions.json,archive.json,MAU,"
                             + digest(stored), encoding="utf8")
            with patch("src.submission_archive.RESULTS_DIR", root), patch("src.submission_archive.INDEX", index):
                self.assertEqual(historical(old), stored)
                stored.write_bytes(b"{}")
                with self.assertRaises(ValueError):
                    historical(old)
                old.write_bytes(b"[]")
                self.assertEqual(historical(old), old)
