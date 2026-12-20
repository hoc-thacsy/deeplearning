"""Offline integrity checks for the three experimental files. No student files needed."""

from fractions import Fraction
import unittest

from src.experiments.reader_trials import GATE, TRIAL, LIMITS, gate_state, note
from src.experiments.task2_v16 import loss_bound, remove_logic
from src.grading.feedback_audit import audit
from src.grading.guided_feedback import leakage
from src.probes.paired_boundary import all_positive, panel, zero_pairs
from src.probes.reader_contract import caller, mismatch
from src.probes.synthetic_data_generator import NAMES
from src.quickcheck import read, validate
from src.submission_archive import digest
from src.verify_submissions import current_files


class Contracts(unittest.TestCase):
    def test_prototype_and_ambiguity(self):
        declaration = "General* prob1(string file, int &n);"
        self.assertEqual(mismatch("list", declaration), ("declaration", None))
        self.assertIsNone(mismatch("list", "// " + declaration))
        self.assertIsNone(mismatch("list", declaration + " General* prob1(string file,int&n){}"))
        self.assertIsNone(mismatch("battle", "Battle* pro1(string file,int n){}"))
        self.assertEqual(
            mismatch("battle", "void readFile(string file,LinkedList &l){}"), ("linked_list", None)
        )

    def test_typo_only_changes_harness(self):
        for kind, source, name in [
            ("tree", "vector<General> porb1(string file){}", "porb1"),
            ("battle", "Battle* pro1(string f, int &n){}", "pro1"),
        ]:
            self.assertEqual(mismatch(kind, source), ("spelling", name))
            harness = caller(kind, source, True, name=name)
            self.assertIn(source + "\n#undef main", harness)
            self.assertIn("auto a=" + name + "(", harness)
            self.assertIsNone(mismatch(kind, source + "\n" + source))

    def test_diagnostic_requires_corroboration(self):
        rec = dict(group="public_blocked", runs={"-O0": {}, "-O2": {}}, issue="spelling")
        self.assertIsNone(note(rec, 2, {6}, GATE))
        rec["counterfactual"] = {"runtime": 12}
        self.assertIn("tên hàm", note(rec, 2, {6}, GATE))
        for level in (1, 3):
            self.assertIsNone(note(rec, level, {6}, GATE))
        rec["runs"]["-O2"]["original_zero"] = [False, "runtime"]
        self.assertEqual(gate_state(rec), "mixed")
        self.assertIsNone(note(rec, 2, {6}, GATE))

    def test_paired_cases_and_armstrong_oracle(self):
        self.assertEqual(len(all_positive()), 31)
        self.assertEqual(len(list(panel("arm"))), 75)
        for label, n in panel("arm"):
            self.assertEqual(label == "positive", sum(int(d) ** len(str(n)) for d in str(n)) == n)
        pairs = list(zero_pairs())
        self.assertEqual(len(pairs), 11)
        for left, right in pairs:
            self.assertEqual(max(left), 0)
            self.assertEqual(right, [x - 1 for x in left])

    def test_four_views_must_agree(self):
        scores = [0.0, 0.0, 0.09, 0.0, 0.9, 0.0, 0.0, 0.0, 0.0, 0.0]
        pair = [dict(rule={3, 5}, score_group=scores, score_kind=scores) for _ in range(2)]
        self.assertTrue(remove_logic(pair))
        pair[1]["score_kind"] = [0.5] * 10
        self.assertFalse(remove_logic(pair))
        pair[1]["score_kind"] = scores
        pair[1]["rule"] = {3}
        self.assertFalse(remove_logic(pair))
        pair[0]["rule"] = {3}
        self.assertFalse(remove_logic(pair))

    def test_macro_bound(self):
        self.assertEqual(loss_bound(115, 2), Fraction(2, 585))
        for p in range(2, 8):
            for m in range(1, p):
                for t in range(9):
                    for hits in range(min(p, t) + 1):
                        loss = Fraction(2 * hits, p + t) - Fraction(2 * max(0, hits - m), p + t - m)
                        self.assertLessEqual(loss / 10, loss_bound(p, m))


class SavedTrials(unittest.TestCase):
    def test_scopes(self):
        for task, (version, count) in enumerate((("Task1_V18", 1), ("Task2_V16", 2), ("Task3_V19", 6)), 1):
            with self.subTest(task=task):
                base = current_files()[task - 1]
                folder = TRIAL / version
                trial = folder / "predictions.json"
                report = read(folder / "manifest.json")
                self.assertIsNone(report["public_score"])
                self.assertEqual(report["base_sha256"], digest(base))
                self.assertEqual(report["sha256"], digest(trial))
                before = {r["sample_id"]: r["output"] for r in read(base)}
                self.assertEqual(len(before), 328)
                after = validate(read(trial), set(before), task, LIMITS, NAMES)
                changes = [(v, after[k]) for k, v in before.items() if v != after[k]]
                self.assertEqual(len(changes), count)
                for old, new in changes:
                    if task == 1:
                        self.assertEqual(new["rubric"], dict(old["rubric"], edge_case=1))
                        self.assertEqual(new["total_score"], old["total_score"] - 1)
                    elif task == 2:
                        self.assertEqual(
                            new["taxonomy_error"], [n for n in old["taxonomy_error"] if n != NAMES[2]]
                        )
                        self.assertTrue(new["taxonomy_error"])
                    else:
                        self.assertEqual(old["taxonomy_error"], new["taxonomy_error"])
                        tags = [NAMES.index(t) + 1 for t in new["taxonomy_error"]]
                        self.assertFalse(audit(new["feedback"], 2, tags))
                        self.assertFalse(leakage(new["feedback"], 2))
                        self.assertIn(GATE, new["feedback"])
