from collections import Counter
from fractions import Fraction as F
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from src.experiments.task1_v15 import proposal
from src.experiments.task1_v15_bounds import abs_sum, check_margin, verify, FILE, HISTORY
from src.probes.task1_v15 import SEEDS, HOLDOUT, classify, panel
from src.quickcheck import read


class Trial15Tests(unittest.TestCase):
    def test_names(self):
        for seed in (*SEEDS, *HOLDOUT):
            examples = list(panel("name", seed))
            self.assertEqual(len(examples), 32)
            for _, (a, b) in examples:
                self.assertTrue(all(1 <= len(x) <= 10 and x.islower() for x in (a, b)))
                i = 1
                while i < len(a) and a[i] < b[0]:
                    i += 1
                self.assertEqual(classify("name", (a, b), a[:i] + b[0]), "ok")
        self.assertEqual(classify("name", ("harry", "potter"), "ha\x00p"), "nul")
        self.assertEqual(classify("name", ("harry", "potter"), "hp"), "prefix")
        self.assertEqual(classify("name", ("harry", "potter"), "ha"), "left")

    def test_array_oracle(self):
        for seed in (*SEEDS, *HOLDOUT):
            examples = list(panel("uniq", seed))
            self.assertEqual(len(examples), 39)
            for _, a in examples:
                self.assertTrue(1 <= len(a) <= 10000 and max(map(abs, a)) <= 10**9)
                order = {v: i for i, v in reversed(list(enumerate(a)))}
                target = [len(order), *sorted(order, key=order.get)]
                self.assertEqual(classify("uniq", a, " ".join(map(str, target))), "ok")
        for raw, tag in [
            ("3 7 4 9", "ok"),
            ("3 4 7 9", "order"),
            ("7 4 9", "missing_count"),
            ("3 4 9", "drop_first"),
            ("3 7 4 9 42", "extra"),
            ("37 4 9", "compact"),
        ]:
            self.assertEqual(classify("uniq", [7, 4, 7, 9], raw), tag)

    def test_two_panels_and_gate(self):
        x = dict(
            kind="name",
            compiled=True,
            multi=False,
            blocked=False,
            pow=False,
            hard=False,
            counts=Counter(),
            f=0.8,
        )
        row = dict(x=x, source="", v5=[1, 1, 2, 1, 1, 1])
        old = {str(i): ["ok"] * 16 for i in range(6)}
        votes = [[1, 2, 1, 1]] * 2

        def change(n):
            return proposal(row, [old, old], {"test": ["ok"] * n + ["wrong"] * (64 - n)}, votes)

        self.assertEqual(change(48), ("prefix_core", {2: 3}))
        self.assertIsNone(change(47))
        for field, value in [("compiled", False), ("blocked", True), ("multi", True), ("hard", True)]:
            previous = x[field]
            x[field] = value
            self.assertIsNone(change(64))
            x[field] = previous
        self.assertIsNone(proposal(row, [old, {}], {"test": ["ok"] * 64}, votes))

    def test_integer_error_counts(self):
        self.assertEqual([abs_sum(328, F(m)) for _, _, m in HISTORY], [281, 297, 312])
        with self.assertRaises(ValueError):
            abs_sum(3, F("0.91"))

    def test_exact_bound_dominates_realized_margin(self):
        old = [0, 4, 7, 10]
        new = [1, 4, 6, 10]
        y = [2, 4, 6, 9]

        def den(p):
            return F(sum((a - b) ** 2 for a in p for b in y), len(p))

        q = 1 - F(sum((a - b) ** 2 for a, b in zip(old, y)), den(old))
        k = 1 - F(sum((a - b) ** 2 for a, b in zip(new, y)), den(new))
        mae = F(sum(abs(a - b) for a, b in zip(old, y)), 4)
        for sign in (-1, 1):
            for weights in [(100000, 0, -22000), (0, 90000, 17000)]:
                limit = check_margin(
                    [old, new], [(round(q, 4), mae)], sign, F("0.9"), [weights], direction_cap=(3, F("1.1"))
                )
                self.assertGreaterEqual(limit, sign * den(new) * (k - F("0.9")))
        with self.assertRaises(ValueError):
            check_margin([old, new], [(round(q, 4), mae)], 1, F("0.9"), [(-1, 0, 0)])

    def test_release_and_unchanged_multipart(self):
        result = verify()
        self.assertTrue(all(F(v["margin"]) < 0 for v in result.values()))
        self.assertEqual(result["target"]["max_directional_sum"], 89)
        baseline = {r["sample_id"]: r["output"] for r in read(HISTORY[0][0])}
        changes = Counter()
        for r in read(FILE):
            k, v = r["sample_id"], r["output"]
            if v != baseline[k]:
                changes[k.rsplit("-", 1)[0]] += 1
                self.assertEqual(sum(v["rubric"][d] != p for d, p in baseline[k]["rubric"].items()), 1)
        self.assertEqual(changes, {"Class03-Final-1": 10, "Class03-Midterm-2": 10})

    def test_checksum(self):
        with TemporaryDirectory() as tmp:
            target = Path(tmp) / "predictions.json"
            target.write_bytes(FILE.read_bytes() + b" ")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                verify(target)
