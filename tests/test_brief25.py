"""Offline checks for the reviewed brief and related counterexamples."""

from hashlib import sha256
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from src import carbon_context, gemini_lab
from src.experiments.brief25 import CASES, inorder, metric_controls, source_flags, verdict
from src.experiments.task3_v18 import inputs
from src.paths import RELEASE, PROJECT_ROOT


class ReviewedContextTest(unittest.TestCase):
    def test_review_blocks_unexpected_edits(self):
        with tempfile.TemporaryDirectory() as d:
            file = Path(d) / "debaifull.md"
            file.write_text("unreviewed material", encoding="utf8")
            with self.assertRaises(ValueError):
                carbon_context.reviewed(file)

    @unittest.skipUnless(
        (RELEASE / "exams.json").exists() and (PROJECT_ROOT / "debaifull.md").exists(),
        "Course data missing",
    )
    def test_matches_discussion(self):
        context = carbon_context.build()
        self.assertEqual(context.count("ĐỀ LẬP TRÌNH · "), 6)
        self.assertNotRegex(context, r'Class\d+|"sample_id":\s*"(?!DEMO")')
        archive = json.loads(gemini_lab.BRIEF_DEBATE.read_bytes())
        self.assertEqual(sha256(context.encode()).hexdigest(), archive["context_sha256"])
        self.assertEqual(len(archive["rounds"]), 4)
        for item in archive["rounds"]:
            self.assertEqual(item["answer"]["version"], gemini_lab.CARBON)
            self.assertEqual(item["answer"]["finish"], "STOP")

    def test_fail_before_network(self):
        with patch.object(gemini_lab, "build_opener") as op, patch.object(
            carbon_context, "build", side_effect=ValueError
        ) as build:
            with self.assertRaises(gemini_lab.LabError):
                gemini_lab.ask(gemini_lab.PRO, "question", include_brief=True)
            build.assert_not_called()
            with self.assertRaises(gemini_lab.LabError):
                gemini_lab.ask(gemini_lab.CARBON, "question", include_brief=True)
            op.assert_not_called()

    def test_attachment_only_on_request(self):
        answer = {"candidates": [{"content": {"parts": [{"text": "ok"}]}}]}
        with patch.dict(os.environ, {"GEMINI_API": "dummy-value-12345678"}), patch.object(
            gemini_lab, "build_opener"
        ) as op, patch.object(carbon_context, "build", return_value="approved") as build:
            for attach in (False, True):
                op.return_value.open.return_value = io.BytesIO(json.dumps(answer).encode())
                gemini_lab.ask(gemini_lab.CARBON, "question", include_brief=attach)
                body = json.loads(op.return_value.open.call_args.args[0].data)
                prompt = body["contents"][0]["parts"][0]["text"]
                self.assertEqual("approved" in prompt, attach)
                self.assertTrue(prompt.endswith("question"))
            build.assert_called_once()


class BriefControlsTest(unittest.TestCase):
    def test_shapes(self):
        for name, (_, keys, shape) in CASES.items():
            if shape:
                self.assertEqual(inorder(shape), keys)
                self.assertEqual(verdict(name, shape), "ok")
        self.assertEqual(verdict("successor_has_right", "CBA...GE.F..H.."), "inorder_only")
        self.assertEqual(verdict("successor_has_right", "EBA..C..G.H.."), "wrong_keys_or_order")
        for bad in ("", "A.", "A...", "AA...", "X..", "." * 18):
            self.assertIsNone(inorder(bad))

    def test_flags_ignore_comments_and_definitions(self):
        self.assertEqual(source_flags('// int main() {}\nconst char *s="main(){";', "list"), [])
        self.assertEqual(source_flags("int main() {}", "list"), ["main_definition"])
        self.assertEqual(
            source_flags("double pow(int x,int y){return 0;}", "arm"), ["pow_with_definition"]
        )

    def test_absent_label(self):
        scores = metric_controls([{1}, {1, 2}, set()])
        self.assertEqual(scores["self"]["macro"], scores["extra_edge"]["macro"])
        self.assertGreater(scores["self"]["micro"], scores["extra_edge"]["micro"])
        self.assertEqual(scores["extra_edge"]["fp"], 3)
        with self.assertRaises(ValueError):
            metric_controls([{7}])

    def test_reader_ignores_labels(self):
        x = {"exam_id": "E", "target_feedback_level": "Level 1", "test_report": {}}
        space = {"feedback_level": [{"level": "Level 1"}], "taxonomy_error": ["test"]}
        for extras in ({}, {"taxonomy_error": ["wrong"], "feedback": "trap"}, {"taxonomy_error": None}):
            table = {"samples": [{"sample_id": "demo", "input": dict(x, **extras)}], "n_samples": 1}
            with patch("src.experiments.task3_v18.read", side_effect=[table, space]):
                data, levels, _ = inputs(Path("mock"))
                self.assertEqual(data, {"demo": x})
                self.assertEqual(levels, {"demo": 1})


class Ground25IntegrationTest(unittest.TestCase):
    def test_replay_with_irrelevant_labels(self):
        from src.experiments import next25 as model
        from src.quickcheck import read

        cache = [
            model.OUT / name
            for name in ("compile.json", "behaviour.json", "challenge.json", "loops.json")
        ]
        saved = model.TRIALS / "Task3_Ground25/predictions.json"
        if not all(
            path.is_file() for path in [*cache, model.TIES, saved, RELEASE / "task3_feedback.json"]
        ):
            self.skipTest("Needs local Ground25 replay cache")
        records, probes, challenge, loops = map(read, cache)
        ties = read(model.TIES)
        expected = read(saved)

        def add_noise(path):
            obj = read(path)
            if path == RELEASE / "task3_feedback.json":
                for row in obj["samples"]:
                    row["input"]["taxonomy_error"] = ["noise"]
            return obj

        # Rebuild the Ground25 stage from Contrast twice, without publishing either output.
        for reader in (read, add_noise):
            with patch("src.experiments.task3_v18.read", side_effect=reader), patch.object(
                model, "publish"
            ) as publish:
                model.task3(probes, challenge, loops, ties, records)
                publish.assert_called_once()
                rows = publish.call_args.args[2]
                self.assertEqual(len(rows), 328)
                self.assertTrue(rows == expected, "Changed Ground25 output")
