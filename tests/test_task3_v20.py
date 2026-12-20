"""The trial remains comparable to the best file even on a PC without course data."""

from collections import Counter
import unittest

from src.experiments import task3_v20 as trial
from src.probes.task3_v20 import PRIMARY, classify, holdout
from src.probes.synthetic_data_generator import NAMES
from src.quickcheck import read, validate
from src.submission_archive import digest
from src.verify_submissions import current_files


class DiagnosisTests(unittest.TestCase):
    def test_one_case_does_not_distinguish_count_from_value(self):
        self.assertIsNone(classify([(3, 2, 1)], [[3, 2, 1]]))
        panel = [(3, 2, 1), (7, 6, 7)]
        self.assertEqual(classify(panel, [[3, 2, 1], [2, 6]]), "count_then_drop_first")
        self.assertEqual(classify(panel, [[3, 2, 1], [7, 6]]), "missing_count")
        self.assertIsNone(classify(panel, [[3, 2, 1], [42]]))

    def test_reordering_only(self):
        panel = [(7, 7, 6), (7, 6, 7)]
        self.assertEqual(classify(panel, [[2, 7, 6], [3, 7, 6, 7]]), "adjacent_only")
        self.assertEqual(classify(panel, [[2, 7, 6], [2, 7, 6]]), "correct")
        self.assertEqual(classify(panel, [[37, 7, 6], [37, 6, 7]]), "glued_raw")
        self.assertEqual(classify(panel, [[7], [7]]), "first_only")
        self.assertFalse(set(PRIMARY).intersection(holdout()))
        self.assertEqual(len(set(holdout())), 24)

    def test_abstain_and_preserve_prior_bounds_warning(self):
        original = "Với mảng, phép truy cập sai cho mảng nhỏ. Em thử lại."
        for reason in (None, "missing_count", "correct", "unchanged", "glued_raw"):
            self.assertEqual(trial.revise(reason, original), original)
        self.assertTrue(trial.revise("adjacent_only", original).startswith(original.split(". ")[0]))

    def test_saved_release_excludes_v19(self):
        base_path = current_files()[2]
        trial_path = trial.DEST / "predictions.json"
        manifest = read(trial.DEST / "manifest.json")
        self.assertEqual(digest(base_path), manifest["base_sha256"])
        self.assertEqual(digest(trial_path), manifest["sha256"])
        self.assertIsNone(manifest["public_score"])
        base = {r["sample_id"]: r["output"] for r in read(base_path)}
        self.assertEqual(len(base), 328)
        v19 = validate(read(trial.TRIAL / "Task3_V19/predictions.json"), set(base), 3, {}, NAMES)
        v20 = validate(read(trial_path), set(base), 3, {}, NAMES)
        reasons = Counter()
        for key, prior in base.items():
            if v20[key] == prior:
                continue
            self.assertEqual(v19[key], prior)
            self.assertEqual(v20[key]["taxonomy_error"], prior["taxonomy_error"])
            text = v20[key]["feedback"]
            (rule,) = [r for r in trial.MESSAGES if trial.revise(r, prior["feedback"]) == text]
            reasons[rule] += 1
            self.assertFalse(trial.CODE.search(text))
            self.assertFalse(trial.audit(text, 3, [NAMES.index(tag) + 1 for tag in prior["taxonomy_error"]]))
        self.assertEqual(reasons, manifest["rules"])
        self.assertEqual(sum(reasons.values()), 6)


if __name__ == "__main__":
    unittest.main()
