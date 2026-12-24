"""Public archive checks. No GPU, compiler or course dataset needed."""

import json
from hashlib import sha256
import unittest

from src.paths import RESULTS_DIR
from src.quickcheck import validate
from src.probes.synthetic_data_generator import NAMES
from src.grading.feedback_audit import audit
from src.grading.guided_feedback import leakage

ROOT = RESULTS_DIR / "NOP_BAI"
LIMITS = dict(compilable=1, io_format=1, logic=4, edge_case=2, complexity=1, code_quality=1)


def load(path):
    return json.loads(path.read_bytes())


class Releases24(unittest.TestCase):
    def check_pair(self, task, base, name):
        old = ROOT / "01_TOT_NHAT" / base / "predictions.json"
        trial = ROOT / "02_THU_NGHIEM" / name
        new = trial / "predictions.json"
        m = load(trial / "manifest.json")
        if task == 2:
            entry = load(ROOT / "03_DA_NOP/2026-12-24_Order24/manifest.json")["Task2_Order24"]
            self.assertEqual((entry["public_score"], entry["micro_f1"], entry["rank"]), (0.3820, 0.5008, 4))
            self.assertEqual((RESULTS_DIR / entry["file"]).read_bytes(), new.read_bytes())
            for key in ("sha256", "base_sha256", "public_score", "micro_f1", "submitted_at"):
                self.assertEqual(m[key], entry[key])
        else:
            self.assertIsNone(m["public_score"])
        for path, key in [(old, "base_sha256"), (new, "sha256")]:
            self.assertEqual(sha256(path.read_bytes()).hexdigest(), m[key])
        ids = {r["sample_id"] for r in load(old)}
        self.assertEqual(len(ids), 328)
        rows = [validate(load(f), ids, task, LIMITS, NAMES) for f in (old, new)]
        changes = [(rows[0][k], rows[1][k]) for k in ids if rows[0][k] != rows[1][k]]
        self.assertEqual(m["changed"], len(changes))
        return m, changes

    def test_adapter_reloaded_on_public(self):
        model = RESULTS_DIR / "portable/diagnosis24"
        m = load(model / "report.json")
        self.assertEqual(
            sha256((model / "adapter.safetensors").read_bytes()).hexdigest(), m["checkpoint_sha256"]
        )
        self.assertEqual(m["verified_rows"], 328)
        self.assertEqual(m["labels"], NAMES)
        self.assertEqual(m["positions"], "relative_positions_v1")
        self.assertEqual(len(m["positive_counts"]), len(NAMES))
        self.assertEqual(m["positive_counts"][NAMES.index("Lỗi edge case")], 0)

    def test_scoring_restriction(self):
        m, changes = self.check_pair(1, "Task1_Claude_V4_0.9283", "Task1_Gate24")
        self.assertEqual(len(changes), 4)
        self.assertLess(m["conditional_qwk_ceiling"], 0.9320)
        for old, new in changes:
            self.assertEqual(old["total_score"], 2)
            self.assertEqual(new["total_score"], 1)
            self.assertEqual(new["rubric"], dict(old["rubric"], io_format=0))

    def test_algorithm_only(self):
        m, changes = self.check_pair(2, "Task2_Contrast_0.3798", "Task2_Order24")
        self.assertEqual((m["before"], m["after"], len(changes)), (29, 32, 3))
        self.assertEqual(sorted(r["strategy"] for r in m["changes"]), ["skip", "skip", "sorted"])
        for old, new in changes:
            self.assertIn(NAMES[2], old["taxonomy_error"])
            self.assertNotIn(NAMES[7], old["taxonomy_error"])
            self.assertEqual(set(new["taxonomy_error"]), set(old["taxonomy_error"]) | {NAMES[7]})
        for r in m["changes"]:
            self.assertEqual(r["challenge"]["match"], 120)
            self.assertGreaterEqual(r["classifier"], 0.5)

    def test_only_abbreviate_positive_text(self):
        m, changes = self.check_pair(3, "Task3_Contrast_0.5305", "Task3_Brief24")
        self.assertEqual(len(changes), 76)
        self.assertEqual(m["level"], 1)
        for old, new in changes:
            self.assertEqual(old, dict(taxonomy_error=[], feedback=m["old"]))
            self.assertEqual(new, dict(taxonomy_error=[], feedback=m["new"]))
            self.assertFalse(audit(new["feedback"], 1, []))
            self.assertFalse(leakage(new["feedback"], 1))

    def test_oracles_and_disagreement(self):
        from src.probes.order24 import comparison, signature
        from src.probes.strategy24 import targets

        self.assertEqual(comparison("name", ("aca", "b")), (["ab"], ["aab"], False))
        self.assertEqual(comparison("uniq", [3, 1, 3]), (["2", "3", "1"], ["2", "1", "3"], True))
        for x in [("aca", "b"), ("a", "z"), ("aaaa", "ab")]:
            gold, alt, _ = comparison("name", x)
            self.assertEqual(targets("name", x)["ok"], gold)
            self.assertEqual(targets("name", x)["skip"], alt)
        main = {"n": 4, "hits": {"sorted": 4, "ok": 1}}
        row = dict(kind="uniq", stable=True, result=dict(main, extra=main))
        self.assertTrue(signature(row))
        self.assertFalse(signature(dict(row, stable=False)))
        self.assertFalse(signature(dict(row, result=main)))
        disagree = dict(main, extra={"n": 4, "hits": {"ok": 4}})
        self.assertFalse(signature(dict(row, result=disagree)))

    def test_empty_label_required_for_praise(self):
        from src.experiments.brief24 import OLD, revise, passes

        row = dict(taxonomy_error=[NAMES[0]], feedback=OLD)
        self.assertEqual(revise(row, True), row)
        trace = dict(kind="arm", stable=True, result=dict(n=12, hits={"ok": 12}))
        run = dict(kind="arm", compile=True, tests=["ok"])
        self.assertTrue(passes(1, trace, [run, run]))
        self.assertFalse(passes(2, trace, [run, run]))
        self.assertFalse(passes(1, trace, [run, dict(run, tests=["wrong"])]))
