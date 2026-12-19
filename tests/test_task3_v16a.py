"""Checks for the 20 December candidate, including on a checkout without course input files."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from src.experiments.task3_v16a import BASE, FILE, OUT, check, revise
from src.paths import RESULTS_DIR
from src.quickcheck import read
from src.submission_archive import digest


class FeedbackTrial(unittest.TestCase):
    def test_only_strip_trailing_diagnostic_at_level_two(self):
        diagnosis = (
            "Lỗi biên dịch ở P1 tại dòng 9, cột 2. Cách khởi tạo mảng không phù hợp với kiểu khai báo."
        )
        quote = " GCC báo “array must be initialized with a brace-enclosed initializer”."
        self.assertEqual(revise(diagnosis + quote, 2), diagnosis)
        self.assertEqual(revise(diagnosis + quote, 3), diagnosis + quote)
        self.assertEqual(revise(diagnosis, 2), diagnosis)
        for text in (
            "Chương trình chưa đúng." + quote,
            diagnosis + quote + " Câu sau.",
            diagnosis + " Did you mean",
        ):
            with self.assertRaises(ValueError):
                revise(text, 2)
        with self.assertRaises(ValueError):
            revise(diagnosis + quote, 1)

    def test_frozen_release_and_backup(self):
        check(FILE)
        with self.assertRaises(ValueError):
            check(BASE)
        backup = RESULTS_DIR / "NOP_BAI/03_DA_NOP/2026-12-19_1509/Task3_V15b_0.5198/predictions.json"
        self.assertEqual(digest(BASE), digest(backup))
        report = read(OUT / "report.json")["public"]
        self.assertIsNone(report["public_score"])
        self.assertEqual(report["levels"], {"1": 115, "2": 163, "3": 50})
        self.assertEqual(report["changed_feedback"], {"2": 38})
        self.assertEqual(sum("GCC báo" in r["output"]["feedback"] for r in read(FILE)), 1)
        index = read(RESULTS_DIR / "portable/index.json")
        self.assertEqual(index["files"][FILE.relative_to(RESULTS_DIR).as_posix()], digest(FILE))

    def test_downloaded_copy(self):
        with TemporaryDirectory() as tmp:
            copy = Path(tmp) / FILE.name
            copy.write_bytes(FILE.read_bytes())
            check(copy)
            copy.write_bytes(copy.read_bytes().replace(b"\r\n", b"\n"))
            with self.assertRaises(ValueError):
                check(copy)
