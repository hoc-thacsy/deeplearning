import unittest
from src.experiments.rank_23 import scenario
from src.experiments.task3_hybrid2 import choose, ids
from src.probes.synthetic_data_generator import NAMES
from src.replay_hybrid import MANIFEST, SCORED, scored_file
from src.quickcheck import read
from src.submission_archive import digest


class HybridTests(unittest.TestCase):
    def test_scored_files(self):
        for task, (score, sha) in SCORED.items():
            item = read(MANIFEST)[f"Task{task}_Hybrid"]
            self.assertEqual(digest(scored_file(task)), sha)
            self.assertEqual(float(score), item["public_score"])
            self.assertIsNone(item["rank"])
        self.assertEqual(scenario((9180,3727,5297)), ((5,4,4),(4,4)))

    def test_only_prune_broad_label(self):
        row = dict(taxonomy_error=[NAMES[1],NAMES[2]], feedback="Định dạng đầu ra chưa đúng.")
        updated = choose(row, 2, {2}, "logic")
        self.assertEqual(ids(updated), {2})
        self.assertEqual(updated["feedback"], row["feedback"])
        self.assertEqual(ids(row), {2,3})
        for tags in (set(), {3}, {4}, {2,3,4}):
            self.assertEqual(choose(row, 2, tags, "logic"), row)

    def test_guard_level_and_text(self):
        row = dict(taxonomy_error=[NAMES[1],NAMES[2]], feedback="Kết quả chưa đúng.")
        self.assertEqual(choose(row, 2, {2}, "logic"), row)
        row["feedback"] = "Em thay bằng một cách khác."
        self.assertEqual(choose(row, 1, {2}, "logic"), row)
