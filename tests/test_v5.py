"""Unit tests for v5. Modules that need numpy are skipped on interpreters without it."""
import importlib.util
import unittest

HAS_NP = importlib.util.find_spec("numpy") is not None
HAS_SK = importlib.util.find_spec("sklearn") is not None


def row(**kw):
    x = dict(kind="list", multi=True, compiled=True, blank=False, commented=False, missing=[],
             data=[1, 1, 1.0], parts={"1": [1, 1, 1.0], "6": [1, 1, 1.0], "2": "ok", "3": "ok", "4": "ok"},
             pass1=True, raw={"compile": True}, good=False, counts={}, hard=False, blocked=False,
             pow=False, main=False)
    x.update(kw)
    return x


class Audit(unittest.TestCase):
    def test_code_and_fix_flagged_at_level_two(self):
        from src.grading.feedback_audit import audit
        self.assertIn("code", [h[0] for h in audit("Ở P3, dùng cur = cur->next; để đi tiếp.", 2, [3])])
        self.assertIn("fix", [h[0] for h in audit("Em nên đổi thành vòng lặp khác.", 2, [4])])

    def test_no_false_positive_on_language_name_or_description(self):
        from src.grading.feedback_audit import is_safe
        self.assertTrue(is_safe("Trình biên dịch C++11 báo lỗi gần dòng 4.", 2, [1]))
        self.assertTrue(is_safe("Bài gán cứng tên tệp thay vì xử lý tổng quát. P1 là câu tiên quyết nên P2–P4 không được chấm.", 2, [9]))

    def test_compiler_suggestion_flagged(self):
        from src.grading.feedback_audit import audit
        hits = audit("Thông báo: “error: 's' was not declared, did you mean 'ss'”.", 2, [1])
        self.assertIn("compiler", [h[0] for h in hits])

    def test_level_one_location_and_cause(self):
        from src.grading.feedback_audit import audit
        kinds = [h[0] for h in audit("Lỗi ở dòng 5 vì tràn số.", 1, [3])]
        self.assertIn("location", kinds)
        self.assertIn("cause", kinds)

    def test_safe_level_two_text(self):
        from src.grading.feedback_audit import is_safe
        self.assertTrue(is_safe("P1 sai. Ở P1, số bản ghi trả về khác số dòng dữ liệu trong tệp thử.", 2, [3]))

    def test_praise_with_labels_is_inconsistent(self):
        from src.grading.feedback_audit import audit
        self.assertIn("praise", [h[0] for h in audit("P1 đúng. P2 đúng. P3 đúng. P4 đúng.", 2, [3])])

    def test_coverage(self):
        from src.grading.feedback_audit import audit
        self.assertIn(("coverage", "label 9 not mentioned"), audit("Ở P2, kết quả sai.", 2, [3, 9]))


class Task3V4(unittest.TestCase):
    def test_runtime_error_outweighs_matching_output(self):
        from src.grading.task3_v4 import later_parts
        notes = later_parts(row(), {"issues": {"2": ["return", 12]}}, True)
        self.assertNotIn("P2 đúng", " ".join(notes))
        self.assertIn("dòng 12", " ".join(notes))

    def test_p1_success_cannot_hide_failures_in_other_runs(self):
        from src.grading.task3_v4 import p1_status
        for opt, value in (("1", "crash"), ("6", "time"), ("5", [0, 0, 0]), ("7", [1, 1, 0])):
            with self.subTest(opt=opt):
                x = row()
                x["parts"][opt] = value
                self.assertNotIn("P1 đúng", p1_status(x, {}))
        self.assertNotIn("P1 đúng", p1_status(row(), {"issues": {"5": ["bounds", 3]}}))
        self.assertNotIn("P1 đúng", p1_status(row(parts={}), {}))

    def test_p1_claim_is_graded_by_fields(self):
        from src.grading.task3_v4 import p1_status
        x = row(data=[1, 1, 0.0], parts={"1": [1, 1, 0.0], "6": [1, 1, 0.0], "2": "ok"})
        text = p1_status(x, {"fields": {"1": ["death"]}})
        self.assertNotIn("P1 đúng", text)
        self.assertIn("năm mất", text)
        self.assertEqual(p1_status(row(), {}), "P1 đúng trên các tệp thử.")

    def test_parameter_dependence(self):
        from src.grading.task3_v4 import p1_status
        x = row(parts={"1": [0, 0.0, 0.0], "6": [1, 1, 1.0], "2": "ok"})
        self.assertIn("giá trị ban đầu", p1_status(x, {}))

    def test_blocked_p1_keeps_independent_faults(self):
        from src.grading.task3_v4 import feedback_v4
        x = row(pass1=False, blocked=True, data=[0, 0.0, 0.0],
                parts={"1": [0, 0.0, 0.0], "6": [0, 0.0, 0.0], "2": "ok", "3": "time", "4": "ok"})
        text = feedback_v4(x, {3, 4}, {}, 2)
        self.assertIn("tiên quyết", text)
        self.assertIn("Kiểm tra riêng", text)
        self.assertIn("P3", text)

    def test_edge_case_never_in_task3_text(self):
        from src.grading.task3_v4 import feedback_v4
        text = feedback_v4(row(), {7}, {}, 2)
        self.assertNotIn("biên", text)


@unittest.skipUnless(HAS_NP, "numpy required")
class Task2V5(unittest.TestCase):
    def test_mutation_audit_counts_each_pair_only_once_and_within_seed(self):
        from src.experiments.evaluate_v5 import mutation_audit
        ev = {"probe": {}, "detail": {}, "warnings": []}
        a = dict(seed="A", mutations=["a"], labels=[1], evidence=ev)
        b = dict(a, mutations=["b"], labels=[2])
        pair = dict(a, mutations=["a", "b"], labels=[1, 2])
        result = mutation_audit([a, b, pair, dict(pair, seed="B")])
        self.assertEqual(result, {"pairs": 2, "extra_labels_without_distinct_evidence": 1})

    def test_evaluation_requires_complete_predictions_and_disjoint_folds(self):
        from src.experiments.evaluate_v5 import check_folds, metrics
        with self.assertRaises(ValueError):
            metrics([{1}, {2}], [{1}])
        check_folds([[1], [0, 2]], 3)
        for folds in ([[0], [0, 2]], [[0], [2]], [[0, 1, 2], []]):
            with self.assertRaises(ValueError):
                check_folds(folds, 3)

    def test_changed_synthetic_code_rejected_before_using_evidence(self):
        import json
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from src.grading.task2_v5 import LABELS, synthetic_rows
        with TemporaryDirectory() as tmp, patch("src.grading.task2_v5.SYN", Path(tmp)):
            root = Path(tmp)
            (root / "programs").mkdir()
            (root / "programs/test.cpp").write_bytes(b"changed")
            data = {"labels": LABELS, "stats": {"kept": 1}, "rows": [{"id": "test", "sha256": "0" * 64}]}
            (root / "dataset.json").write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Changed or duplicate"):
                synthetic_rows()

    def test_unfinished_part_is_logic_only_after_p1(self):
        from src.grading.task2_v5 import incomplete_logic
        self.assertEqual(incomplete_logic(row(missing=["4"]), set()), {3})
        self.assertEqual(incomplete_logic(row(missing=["4"], pass1=False), set()), set())

    def test_evidence_vector_has_no_exam_identity(self):
        from src.grading.task2_v5 import evidence_vector
        f = evidence_vector("int main(){}", {"compile": True, "kind": "arm", "tests": ["ok", "wrong"]},
                            {"checks": [["ok", None], ["order", None]]}, ["unused-variable"])
        self.assertFalse(any("arm" in k or "kind" in k or "exam" in k for k in f))
        self.assertEqual(f["t_wrong"], 0.5)
        self.assertEqual(f["d_wrong"], 1.0)

    def test_fuse_extremes(self):
        import numpy as np
        from src.grading.task2_v5 import fuse
        p, r = np.array([[0.9, 0.1]]), np.array([[0, 1]])
        self.assertEqual(fuse(p, r, 0.0, 0.5).tolist(), [[0, 1]])
        self.assertEqual(fuse(p, r, 1.0, 0.5).tolist(), [[1, 0]])

    @unittest.skipUnless(HAS_SK, "scikit-learn required")
    def test_metrics_match_sklearn(self):
        import numpy as np
        from sklearn.metrics import f1_score
        from src.experiments.evaluate_v5 import metrics
        gold = [{1, 3}, set(), {3}, {2, 9}]
        pred = [{1}, {10}, {3, 4}, {2}]
        Y = np.array([[int(i in s) for i in range(1, 11)] for s in gold])
        P = np.array([[int(i in s) for i in range(1, 11)] for s in pred])
        m = metrics(gold, pred)
        self.assertAlmostEqual(m["macro"], f1_score(Y, P, average="macro", zero_division=0), places=4)
        self.assertAlmostEqual(m["micro"], f1_score(Y, P, average="micro", zero_division=0), places=4)


class Generator(unittest.TestCase):
    def test_edit_must_match_once_and_stub_empties_body(self):
        from src.probes.synthetic_data_generator import apply
        code = "int prob3(int a){ return a+1; }\nint main(){}"
        self.assertEqual(apply(code, [("@STUB prob3", "")]), "int prob3(int a){}\nint main(){}")
        with self.assertRaises(ValueError):
            apply(code, [("missing", "x")])

    def test_every_mutation_applies_to_its_seed(self):
        from src.probes.synthetic_data_generator import MUTATIONS, SEEDS, apply
        for kind, seeds in SEEDS.items():
            for sid, code in seeds.items():
                for name, edits, labels in MUTATIONS[sid]:
                    self.assertNotEqual(apply(code, edits), code, sid + ":" + name)
                    self.assertTrue(labels <= set(range(1, 11)))


if __name__ == "__main__":
    unittest.main()
