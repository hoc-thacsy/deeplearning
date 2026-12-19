from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from src.experiments import rebuild_public
from src.experiments.stability import check_feedback, compare


class StabilityTests(unittest.TestCase):
    def test_same_before_and_after_required(self):
        primary = dict(a=1, b=1, c=1, d=1)
        trial = dict(a=2, b=2, c=2, d=2)
        other = dict(d=1, c=1, b=0, a=1)
        other_trial = dict(d=1, c=3, b=2, a=2)
        out, stats = compare(primary, trial, other, other_trial)
        self.assertEqual(out, dict(a=2, b=1, c=1, d=1))
        self.assertEqual(list(out), list(primary))
        self.assertEqual(stats["common_ids"], 3)
        self.assertEqual(stats["stable_edits"], 1)
        self.assertEqual(primary["a"], 1)

    def test_different_ids(self):
        with self.assertRaises(ValueError):
            compare({"a":1}, {"b":1}, {"a":1}, {"a":1})

    def test_labels_levels_and_leakage(self):
        old = dict(taxonomy_error=[], feedback="Tốt.")
        for level, update in [(1, dict(feedback="Tốt lắm.")), (3, dict(feedback="Tốt lắm.")),
                              (2, dict(taxonomy_error=["logic"])), (2, dict(feedback="if (x)"))]:
            with self.subTest(level=level, update=update), self.assertRaises(ValueError):
                check_feedback({"x":old}, {"x":old | update}, {"x":level}, ["logic"])

    def test_new_hash_never_overwrites_or_creates_scored_file(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            protected = root / "best" / "predictions.json"
            catalog = [(2, protected, "a"*64, "scored")]
            ids = [str(k) for k in range(328)]
            rows = [dict(sample_id=k, output=dict(taxonomy_error=[])) for k in ids]
            with patch.object(rebuild_public, "OUT", root/"trial"), \
                    patch.object(rebuild_public, "catalog", return_value=catalog), \
                    patch("builtins.print"):
                for exists in (False, True):
                    if exists:
                        protected.parent.mkdir()
                        protected.write_text("original")
                    report = rebuild_public.save(2, rows, [None, ids], {}, [])
                    self.assertFalse(report["match"])
                    self.assertEqual(protected.exists(), exists)
                    if exists:
                        self.assertEqual(protected.read_text(), "original")
