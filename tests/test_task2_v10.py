import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from src.experiments import task2_v10 as v10


class NameComparisonTests(unittest.TestCase):
    def setUp(self):
        self.detail = {"checks": [(v, None) for v in v10.PROFILE]}
        self.code = "if (first[i] > last[0]) break;"
        self.tags = {v10.LOGIC, v10.ALGO}

    def test_new_triplets_straddle_a_single_letter(self):
        self.assertEqual(len(set(v10.FRESH)), 27)
        self.assertFalse(set(v10.FRESH) & set(v10.HISTORY))
        for index in range(0, len(v10.FRESH), 3):
            group = v10.FRESH[index:index+3]
            self.assertEqual([v10.tie_oracle(s) != ref for s, ref in group], [False, True, False])
            names = [s.split() for s, _ in group]
            self.assertTrue(all(1 <= len(part) <= 10 for row in names for part in row))
            self.assertEqual(len({last for first, last in names}), 1)
            self.assertEqual(sum(len(set(chars)) > 1 for chars in zip(*(a for a, b in names))), 1)

    def test_only_one_local_edit(self):
        self.assertEqual(v10.change_comparison(self.code), "if (first[i] >= last[0]) break;")
        self.assertEqual(v10.change_comparison("a[idx] <= b[0]"), "a[idx] < b[0]")
        for text in (self.code * 2, "a[i] >= b[0]", "a[i] < b[0]", "a[i] <= b[j]"):
            self.assertIsNone(v10.change_comparison(text))

    @patch.object(v10, "matches")
    def test_gate_requires_exact_order_and_complete_evidence(self, check):
        reverse = {"checks": self.detail["checks"][::-1]}
        self.assertNotEqual(self.detail, reverse)
        for d in (reverse, {}, dict(self.detail, probe_error=True),
                  {"checks": self.detail["checks"][:-1]}):
            self.assertEqual(v10.revise(self.code, "name", d, self.tags), self.tags)
        for tags in ({8}, {3}, {3, 8, 7}, {3, 8, 5}):
            self.assertEqual(v10.revise(self.code, "name", self.detail, tags), tags)
        self.assertEqual(v10.revise(self.code, "arm", self.detail, self.tags), self.tags)
        check.assert_not_called()

    @patch.object(v10, "matches")
    def test_both_real_and_edited_code_must_match(self, check):
        for answers in ([False], [True, False]):
            check.side_effect = answers
            self.assertEqual(v10.revise(self.code, "name", self.detail, self.tags), self.tags)
        check.side_effect = [True, True]
        new = v10.revise(self.code, "name", self.detail, self.tags | {10})
        self.assertEqual(new, {3, 10})
        self.assertEqual(self.tags, {3, 8})

    def test_missing_baseline_never_writes_predictions(self):
        row = dict(exam="name")
        with patch.object(v10, "without_qwen", return_value={"v9":self.tags, "v10":{3}}), \
                patch.object(v10, "write") as write, patch.object(v10.Path, "is_file", return_value=False):
            report = v10.public({"a":row})
        self.assertFalse(report["v9_sha_verified"])
        self.assertEqual(report["changed"], 1)
        write.assert_not_called()

    def test_unverified_rebuild_is_diagnostic_only(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = folder / "rebuilt.json"
            data = [dict(sample_id="a", output=dict(taxonomy_error=[v10.NAMES[2], v10.NAMES[7]]))]
            v10.write(path, data)
            row = dict(exam="name", source=self.code, detail=self.detail)
            with patch.multiple(v10, ARCHIVE=folder/"missing", REBUILT=path, OUT=folder), \
                    patch.object(v10, "matches", return_value=True):
                report = v10.public({"a":row})
            self.assertEqual(report["baseline"]["selected"], "rebuilt")
            self.assertFalse(report["v9_sha_verified"])
            self.assertEqual(report["changed"], 1)
            self.assertFalse((folder/"predictions.json").exists())
            self.assertEqual(report["candidate_source"], "unverified_rebuild")
            trial = v10.read(folder/"rebuilt"/"predictions.json")
            self.assertEqual(trial[0]["output"]["taxonomy_error"], [v10.NAMES[2]])
            self.assertEqual(v10.read(path), data)

    def test_comparison_is_by_id_and_treats_labels_as_sets(self):
        with TemporaryDirectory() as tmp:
            a, b = Path(tmp)/"a.json", Path(tmp)/"b.json"
            first = [dict(sample_id="a", output=dict(taxonomy_error=v10.NAMES[:2])),
                     dict(sample_id="b", output=dict(taxonomy_error=[]))]
            v10.write(a, first)
            first[0]["output"]["taxonomy_error"].reverse()
            first[1]["output"]["taxonomy_error"].append(v10.NAMES[-1])
            v10.write(b, first[::-1])
            with patch.multiple(v10, ARCHIVE=a, REBUILT=b):
                _, verified, info = v10.baseline({"a", "b"})
            self.assertFalse(verified)
            self.assertEqual(info["different_label_sets"], 1)


if __name__ == "__main__":
    unittest.main()
