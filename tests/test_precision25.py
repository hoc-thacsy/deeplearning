"""Offline tests for the post-Proof25 review. No course inputs, no GPU."""

import unittest
from itertools import product

from src.experiments import precision25 as study
from src.experiments.jury25 import parse, named_prompt, QUESTION
from src.experiments.stack25 import selected
from src.probes.prefix25 import valid, classify


class PrecisionTests(unittest.TestCase):
    def test_ignore_unobserved_pairs_and_retain_if_ambiguous(self):
        a = dict(V13={3, 8}, gold={8})
        b = dict(V13={3, 8}, gold={3, 8})
        self.assertEqual(study.learn([a]), {8})
        self.assertEqual(study.learn([a, b]), set())
        self.assertEqual(study.learn([dict(V13={3, 4, 8}, gold={8})]), set())
        with self.assertRaises(ValueError):
            study.learn([dict(V13={3, 8}, gold=None)])
        for labels in ({3}, {8}, {3, 6}, {3, 4, 8}):
            self.assertEqual(study.decision(labels, {8}, True), labels)
        self.assertEqual(study.decision({3, 8}, {8}, False), {3, 8})
        self.assertEqual(study.decision({3, 8}, {8}, True), {8})

    def test_reject_unstable_or_format_errors(self):
        good = dict(kind="arm", compile=True, tests=["ok", "wrong"])
        probe = dict(stable=True, panels=[{"interior": 3}] * 2)
        self.assertTrue(study.sufficient("arm", [good, good], probe, None, None))
        self.assertFalse(
            study.sufficient("arm", [good, dict(good, tests=["format", "wrong"])], probe, None, None)
        )
        self.assertFalse(study.sufficient("arm", [good, good], dict(probe, stable=False), None, None))
        self.assertFalse(study.sufficient("arm", [good], probe, None, None))

    def test_require_p1_and_same_part(self):
        good = dict(kind="tree", compile=True, parts={"2": "wrong", "3": "ok"})
        info = dict(kind="tree", runs={k: dict(original_zero=[True, "ok"]) for k in ("-O0", "-O2")})
        self.assertTrue(study.sufficient("tree", [good, good], None, info, None))
        self.assertFalse(
            study.sufficient("tree", [good, dict(good, parts={"3": "wrong"})], None, info, None)
        )
        info["runs"]["-O2"]["original_zero"] = [False, "runtime"]
        self.assertFalse(study.sufficient("tree", [good, good], None, info, None))

    def test_prefix_control(self):
        self.assertEqual(classify("ab c\n", ["abc"]), "optimal")
        self.assertEqual(classify("ab c\n", ["ac"]), "nonminimal")
        self.assertEqual(classify("ab c\n", ["a"]), "invalid")
        self.assertEqual(classify("ab c\n", ["abc", "extra"]), "invalid")
        p = dict(stable=True, initial={"nonminimal": 150}, extra={"optimal": 360, "nonminimal": 26})
        self.assertTrue(valid(p))
        self.assertFalse(valid(dict(p, extra={"invalid": 1, "optimal": 359, "nonminimal": 26})))

    def test_limits_with_exhaustive_small_counts(self):
        for p in range(2, 9):
            for removed in range(1, p):
                delta = []
                for tp, left, miss in product(range(removed + 1), range(p - removed + 1), range(9)):
                    positive = tp + left + miss
                    delta.append(
                        (2 * left / (p - removed + positive) - 2 * (tp + left) / (p + positive)) / 10
                    )
                limits = study.bounds(p, removed)
                self.assertAlmostEqual(limits["max_gain"], max(delta))
                self.assertAlmostEqual(limits["max_loss"], -min(delta))

    def test_prompt_and_vote_contract(self):
        self.assertEqual(parse("0"), [])
        self.assertEqual(parse("3 S 3"), [3, 10])
        with self.assertRaises(ValueError):
            parse("10")
        prompt = named_prompt(QUESTION + "\nAssignment: Test\nCodes:")
        self.assertIn("compile = compile or link failure", prompt)
        self.assertIn("algorithm = wrong algorithm", prompt)
        self.assertIn("style = serious style", prompt)

    def test_training_excludes_same_kind_and_public(self):
        r = lambda split, kind: dict(split=split, kind=kind, y=[] if split != "public" else None)
        rows = [r("sample", "arm"), r("sample", "list")] * 16 + [r("synthetic", "tree")] * 258
        sample, train = selected(
            rows + [r("synthetic", "arm"), r("synthetic", "list"), r("public", "tree")]
        )
        self.assertEqual(len(sample), 32)
        self.assertTrue(all(x["split"] == "synthetic" and x["kind"] == "tree" for x in train))

    def test_exact_artifact_changes(self):
        base = study.outputs(study.ORDER)
        p = study.TRIAL / "predictions.json"
        after = study.validate(study.read(p), set(base), 2, {}, study.NAMES)
        edits = [(study.tags(base[k]), study.tags(v)) for k, v in after.items() if v != base[k]]
        self.assertEqual(edits, [({3, 8}, {8})] * 8)
        info = study.read(study.REPORT)["candidate"]
        self.assertIsNone(info["public_score"])
        self.assertEqual(info["sha256"], study.digest(p))
        self.assertEqual(info["base_sha256"], study.digest(study.ORDER))
        self.assertLess(info["limits"]["max_gain"], 0.004)
