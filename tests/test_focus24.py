"""Verify the release decisions and the two competing Task 2 ablations."""

from hashlib import sha256
import unittest

from src.paths import RESULTS_DIR
from src.probes.synthetic_data_generator import NAMES, HARD, LOOP
from src.quickcheck import read, validate


class FocusTest(unittest.TestCase):
    def test_release_scope(self):
        root = RESULTS_DIR / "NOP_BAI"
        base = root / "01_TOT_NHAT/Task2_Order24_0.3820/predictions.json"
        ids = {r["sample_id"] for r in read(base)}
        self.assertEqual(len(ids), 328)
        old = validate(read(base), ids, 2, {}, NAMES)
        diffs = []
        for name, n in [("Task2_LoopFile24", 7), ("Task2_Focus24", 5)]:
            p = root / "02_THU_NGHIEM" / name
            info = read(p / "manifest.json")
            self.assertIsNone(info["public_score"])
            self.assertEqual(info["base_sha256"], sha256(base.read_bytes()).hexdigest())
            self.assertEqual(info["sha256"], sha256((p / "predictions.json").read_bytes()).hexdigest())
            new = validate(read(p / "predictions.json"), ids, 2, {}, NAMES)
            changed = {}
            for k in ids:
                tags = set(old[k]["taxonomy_error"])
                current = set(new[k]["taxonomy_error"])
                self.assertTrue(tags <= current)
                for label in current - tags:
                    self.assertNotIn(k, changed)
                    changed[k] = NAMES.index(label) + 1
            self.assertEqual(len(changed), n)
            self.assertEqual(sorted(changed.values()), [LOOP] * 3 + [HARD] * (n - 3))
            diffs.append(changed)
        self.assertTrue(diffs[1].items() < diffs[0].items())

    def test_evidence(self):
        from src.experiments.review24 import exhaustive, DEST

        review = read(DEST)
        self.assertEqual(len(set(x for x, _ in exhaustive())), 468)
        self.assertEqual([r["passing_edits"] for r in review["name_checks"]], [1, 1, 1])
        self.assertEqual(review["calibration"]["seed_groups"], 15)
        self.assertEqual(review["calibration"]["samples"], 32)

    def test_csv_flow(self):
        from src.experiments.focus24 import fixed_reader

        reader = "A* prob1(string f, int& n){ifstream stream(f);return nullptr;}"

        def call(body):
            return reader + "void prob2(A *a, int n){" + body + "}"

        self.assertTrue(fixed_reader(call('a=prob1("ab.csv",n);')))
        for body in [
            "a=prob1(f,n);",
            '// prob1("ab.csv",n);\n',
            'string s="my.csv";',
            'std::cout << "a.csv";',
        ]:
            self.assertFalse(fixed_reader(call(body)))
        self.assertFalse(fixed_reader(reader + 'int main(){a=prob1("test.csv",n);}'))
        self.assertFalse(fixed_reader(call('a=prob1("ab.csv",n);').replace("stream(f)", "stream(input)")))

    def test_threshold_and_stability(self):
        from src.experiments.loop_file24 import confirmed
        from src.experiments.review24 import thresholds, metrics
        import numpy as np

        p = dict(edits=["upper"], wrong=[2, 3])
        self.assertTrue(confirmed(p))
        self.assertFalse(confirmed(dict(p, edits=["guard", "upper"])))
        self.assertFalse(confirmed(dict(p, wrong=[4, 0])))
        y = np.array([[1, 0], [1, 0], [0, 0]])
        prob = np.array([[0.4, 0.1], [0.8, 0.3], [0.1, 0.1]])
        self.assertTrue(np.allclose(thresholds(y, prob), [0.4, 0.5]))
        self.assertEqual(metrics(y, prob >= thresholds(y, prob))["macro"], 0.5)
