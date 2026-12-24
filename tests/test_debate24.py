"""Offline regression checks for the review and its negative controls."""
import unittest

from src.paths import RESULTS_DIR
from src.quickcheck import read

STORED = RESULTS_DIR / "portable/diagnosis24"


class DebateTests(unittest.TestCase):
    def test_macro_ceiling(self):
        from src.experiments.debate24 import focus_limits, upper

        for p, m in ((20, 3), (11, 2)):
            for k in range(m + 1):
                self.assertAlmostEqual(upper(p, m, k), 2 * k / (10 * (p + m + k)))
        grid = focus_limits()["macro_upper_delta_by_correct_loop_and_hard"]
        self.assertLess(0.38205 + grid["3+0"], 0.41545)
        self.assertLess(0.38205 + grid["2+1"], 0.41545)
        with self.assertRaises(ValueError):
            upper(20, 3, 4)

    def test_archive_and_swaps(self):
        from src.experiments.debate24 import blind_pairs, decode, prefix_control

        calls = read(STORED / "debate.json")["calls"]
        checks = read(STORED / "debate_checks.json")
        self.assertEqual(len(calls), checks["calls"])
        self.assertEqual(sum(r["tokens"]["totalTokenCount"] for r in calls.values()), checks["reported_tokens"])
        self.assertEqual(calls["pro_followup"]["finish"], "STOP")
        self.assertEqual(blind_pairs(calls), checks["task3"]["synthetic_pairs"])
        self.assertEqual(prefix_control(), {"total": 468, "proposed_wrong": 440})
        self.assertEqual(prefix_control(), checks["task2"]["prefix_control"])
        with self.assertRaises(ValueError):
            decode('{"A1":"A"}', False)

    def test_transfer_results(self):
        data = read(STORED / "dual24.json")
        self.assertEqual(sum(r["test"] for r in data["folds"].values()), 32)
        self.assertEqual(set(data["metrics"]), {"real", "pooled", "dual", "dual_shuffled"})
        for result in data["metrics"].values():
            self.assertEqual(len(result["runs"]), len(data["seeds"]))
            for key in ("macro", "micro"):
                value = sum(r[key] for r in result["runs"]) / len(data["seeds"])
                self.assertAlmostEqual(result["mean"][key], value, delta=0.0000051)
