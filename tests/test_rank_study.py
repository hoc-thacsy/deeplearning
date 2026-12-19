from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZipFile

import numpy as np

from src.experiments.diagnosis_study import label_sets
from src.experiments.feedback_pairs import preference
from src.experiments.package_trials import archive, publish
from src.experiments.task3_v9b import adds_detail, edit


class ResearchTrialsTests(TestCase):
    def test_keep_only_specific_observations(self):
        for trace in (dict(issue="bounds", line=5, index=-1, size=9),
                      dict(issue="bounds", line=2, index=9, size=9),
                      dict(issue="overflow", line=3, operation="nhân"),
                      dict(issue="different_values", length="ít"),
                      dict(issue="wrong_count", direction="nhiều"),
                      dict(issue="pow", line=2)):
            self.assertTrue(adds_detail(trace), trace)
        for trace in ({}, dict(issue="bounds", line=3, index=8, size=9),
                      dict(issue="bounds", line=3, index=True, size=1),
                      dict(issue="bounds", index=-1, size=9),
                      dict(issue="overflow", line=4), dict(issue="wrong_count"),
                      dict(issue="different_values", length="bằng"), dict(issue="pow")):
            self.assertFalse(adds_detail(trace), trace)
            self.assertEqual(edit("giữ nguyên", "name", 3, [], trace), "giữ nguyên")

    def test_blind_order(self):
        self.assertEqual(preference("A", "B"), "previous")
        self.assertEqual(preference("B", "A"), "candidate")
        self.assertEqual(preference("tie", "tie"), "tie")
        for first, second in (("A","A"), ("B","B"), ("A","tie"), ("tie","B")):
            self.assertEqual(preference(first, second), "inconsistent")

    def test_disentangle_rule_and_classifier(self):
        probabilities = np.array([[0., .8, .94, .95, 1., 0., 1., 0., 0., 0.]])
        rules = [[1,7]]
        self.assertEqual(label_sets(probabilities, rules, None), [{1}])
        self.assertEqual(label_sets(probabilities, rules, .8), [{1,2,3,4,5}])
        self.assertEqual(label_sets(probabilities, rules, .95), [{1,4,5}])
        self.assertEqual(rules, [[1,7]])

    def test_reproducible_bundle(self):
        files = {"b/predictions.json":b"[1]\r\n", "a/predictions.json":b"[2]\r\n"}
        result = archive(files)
        self.assertEqual(result, archive(dict(reversed(files.items()))))
        with ZipFile(BytesIO(result)) as z:
            self.assertEqual({k:z.read(k) for k in z.namelist()}, files)

    def test_do_not_mix_releases(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            publish(root, {"one":b"first"})
            publish(root, {"one":b"first"})
            with self.assertRaises(ValueError):
                publish(root, {"two":b"next", "one":b"changed"})
            self.assertEqual((root/"one").read_bytes(), b"first")
            self.assertFalse((root/"two").exists())
