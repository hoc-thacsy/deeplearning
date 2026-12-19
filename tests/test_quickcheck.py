import unittest
from src.quickcheck import audit_levels, grading, limit_feedback, prompt, validate


class QuickCheckTest(unittest.TestCase):
    def setUp(self):
        self.limits = {"a": 1, "b": 2}
        self.output = {"rubric": {"a": 1, "b": 2}, "total_score": 3}
        self.row = {"sample_id": "demo", "output": self.output}

    def check(self, task=1):
        return validate([self.row], {"demo"}, task, self.limits, ["E"])

    def test_correct(self):
        self.assertEqual(self.check()["demo"], self.output)

    def test_invalid_totals(self):
        for value in (False, 0, 3.1, float("nan")):
            self.output["total_score"] = value
            with self.assertRaises(ValueError):
                self.check()

    def test_rubric_domain(self):
        for value in (True, -1, 2):
            self.output.update(rubric={"a": value, "b": 0}, total_score=int(value))
            with self.assertRaises(ValueError):
                self.check()

    def test_ids(self):
        for rows in ([], [self.row, self.row]):
            with self.assertRaises(ValueError):
                validate(rows, {"demo", "other"}, 1, self.limits, [])

    def test_labels_and_feedback(self):
        self.row["output"] = {"taxonomy_error": []}
        self.check(2)
        for labels in (["unknown"], ["E", "E"]):
            self.row["output"] = {"taxonomy_error": labels}
            with self.assertRaises(ValueError):
                self.check(2)
        self.row["output"] = {"taxonomy_error": ["E"], "feedback": " "}
        with self.assertRaises(ValueError):
            self.check(3)
        self.row["output"]["feedback"] = "Em thử kiểm tra lại."
        self.check(3)

    def test_metrics(self):
        self.assertEqual(grading([0, 10], [0, 10])["qwk"], 1)
        self.assertEqual(grading([0, 10], [10, 0])["qwk"], -1)
        self.assertEqual(grading([0, 10], [5, 5])["mae"], 5)
        self.assertIsNone(grading([7], [7])["qwk"])

    def test_no_feedback_in_grading(self):
        exam = {"statement": "demo", "grading_policy": "policy", "feedback": "SECRET"}
        for task in (1, 2):
            text, _ = prompt(task, exam, "code", "SECRET", {"taxonomy_error": ["E"]},
                             self.limits, "base")
            self.assertNotIn("SECRET", text)

    def test_levels(self):
        output = {"taxonomy_error": ["E"], "feedback": "Dòng 3 cần sửa thành return 0;"}
        limit_feedback("Level 1", output)
        self.assertNotIn("Dòng", output["feedback"])
        self.assertNotIn("return", output["feedback"])
        output["feedback"] = "Hàm `prob4` bỏ sót nút cuối."
        limit_feedback("Level 2", output)
        self.assertEqual(output["feedback"], "Hàm prob4 bỏ sót nút cuối.")

    def test_requested_levels_match_by_id(self):
        definitions = [{"level": "Level 1 - Hint"}, {"level": "Level 2 - Diagnosis"}]
        task3 = {"demo": {"input": {"target_feedback_level": definitions[1]["level"]}}}
        rows = [{"sample_id": "extra", "requested_level": 1},
                {"sample_id": "demo", "requested_level": 2}]
        report = audit_levels(rows, task3, definitions)
        self.assertEqual((report["matched"], report["extra"]), (1, 1))
        self.assertEqual(report["extra_levels"], {1: 1})
        self.assertEqual(list(task3), ["demo"])

    def test_requested_levels_reject_bad_input(self):
        definitions = [{"level": "Level 1"}, {"level": "Level 2"}]
        task3 = {"demo": {"input": {"target_feedback_level": "Level 1"}}}
        ok = {"sample_id": "demo", "requested_level": 1}
        for rows in ([], [ok, ok], [dict(ok, requested_level=2)], [dict(ok, requested_level=5)],
                     [dict(ok, requested_level=True)], [dict(ok, requested_level="1")]):
            with self.assertRaises(ValueError):
                audit_levels(rows, task3, definitions)


if __name__ == "__main__":
    unittest.main()
