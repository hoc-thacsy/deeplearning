"""Independent oracles, protected rows and aggregate checks for the two trials."""

from collections import Counter
from itertools import product
from statistics import mean
from unittest import TestCase
from unittest.mock import patch

from src.experiments.task1_v13 import proposal, variance_bound
from src.experiments.task3_v15 import paired_note, propose, overflow_only, quoted_parameter
from src.grading.feedback_audit import audit
from src.grading.guided_feedback import leakage
from src.paths import RESULTS_DIR
from src.probes.round16 import SEEDS, classify, panel
from src.probes.round16_pairs import pairs
from src.quickcheck import read
from src.submission_archive import digest


class PanelTests(TestCase):
    def test_pair_oracles(self):
        for kind in ("name", "arm", "uniq"):
            counts = Counter()
            for _, label, inp, goal in pairs(kind):
                counts[label] += 1
                if kind == "name":
                    a, b = inp.split()
                    expect = min(a[:i] + b[:j] for i in range(1, len(a) + 1) for j in range(1, len(b) + 1))
                elif kind == "uniq":
                    n, *values = inp.split()
                    self.assertEqual(int(n), len(values))
                    expect = " ".join([str(len(set(values))), *dict.fromkeys(values)])
                else:
                    num = int(inp)
                    expect = str(sum(pow(int(d), len(str(num))) for d in str(num)) == num)
                self.assertEqual(expect, goal)
            self.assertEqual(sorted(counts.values()), [12] * 4)

    def test_fixed_seeds(self):
        for kind in ("name", "arm", "uniq"):
            data = [list(panel(kind, s)) for s in SEEDS]
            self.assertEqual([len(d) for d in data], [20, 20])
            self.assertNotEqual(*data)
            for a, b in data[0] + data[1]:
                self.assertEqual(classify(kind, a, b, b + "\n"), "ok")

    def test_labels(self):
        self.assertEqual(classify("name", "ab b", "ab", "ab\0"), "nul")
        self.assertEqual(classify("name", "ab b", "ab", "abb"), "nonminimal")
        self.assertEqual(classify("arm", "1", "True", "true"), "case")
        self.assertEqual(classify("arm", "1", "True", "Input data: True"), "prompt")
        self.assertNotEqual(classify("arm", "1", "True", "False True"), "prompt")
        self.assertEqual(classify("uniq", "2\n9 0", "2 9 0", "2 0 9"), "order")


class GradeTests(TestCase):
    def test_variance_bound_exhaustive_small_scale(self):
        def qwk(p, y):
            scale = sum((a - b) ** 2 for a in p for b in y) / len(p)
            return 1 - sum((a - b) ** 2 for a, b in zip(p, y)) / scale

        p = (0, 1, 2, 3, 4)
        trials = 0
        for y in product(range(5), repeat=len(p)):
            q = round(qwk(p, y), 4)
            if not 0.1 < q < 0.98:
                continue
            mae = mean(abs(a - b) for a, b in zip(p, y))
            for new in ((1, 1, 2, 3, 4), (0, 0, 2, 3, 3), (0, 1, 3, 3, 4)):
                r = variance_bound(p, new, q, mae, 0.98, maximum=4)
                self.assertLessEqual(qwk(new, y), r["upper"] + 1e-10)
                if qwk(new, y) >= 0.98:
                    reduction = sum((x - z) ** 2 - (b - z) ** 2 for x, b, z in zip(p, new, y))
                    self.assertLessEqual(r["required_sse_reduction"], reduction + 1e-10)
                trials += 1
        self.assertGreater(trials, 1000)

    def test_eligibility(self):
        x = dict(
            multi=False, blocked=False, compiled=True, hard=False, pow=False, counts=Counter(), kind="name"
        )
        pf = {"test": ["nul"] * 48}
        r = dict(x=x, v5=[1, 0, 2, 1, 1, 1])
        self.assertEqual(proposal(r, ["nul"] * 40, pf), ("nul_payload", {2: 3}))
        for flag in ("multi", "blocked", "pow", "hard"):
            self.assertIsNone(proposal(dict(r, x={**x, flag: True}), ["nul"] * 40, pf))
        self.assertIsNone(proposal(r, ["nul"] * 39, pf))
        self.assertIsNone(proposal(r, ["nul"] * 39 + ["crash"], pf))

    def test_performance(self):
        x = dict(
            multi=False,
            blocked=False,
            compiled=True,
            hard=False,
            pow=False,
            counts=Counter(),
            kind="uniq",
            f=0.8,
        )
        r = dict(x=x, v5=[1, 1, 4, 1, 0, 1], detail=dict(checks=[["ok", 0]] * 25))
        a = ["ok"] * 40
        obs = {"p": ["ok"] * 48}
        self.assertEqual(proposal(r, a, obs)[1], {4: 1})
        a[19] = "other"
        self.assertIsNone(proposal(r, a, obs))
        r["detail"]["checks"][0] = ["bounds", 5]
        self.assertIsNone(proposal(r, ["ok"] * 40, obs))


class FeedbackTests(TestCase):
    def test_quoted_path_guard(self):
        prefix = "int prob1(string dataPath, int& n) {"
        self.assertTrue(quoted_parameter(prefix + 'ifstream f("dataPath");}'))
        for arg in ("dataPath", '"data.csv"', '"anotherPath"'):
            self.assertFalse(quoted_parameter(prefix + "ifstream f(" + arg + ");}"))

    def test_paired_level(self):
        profile = dict(tie=["ok", "nonminimal"] * 6, resume=["ok", "invalid"] * 6, tail=["ok"] * 12)
        self.assertIsNone(paired_note("name", {3}, 1, profile, Counter()))
        branch, text = paired_note("name", {3, 8}, 2, profile, Counter())
        self.assertEqual(branch, "prefix_equal")
        self.assertFalse(audit(text, 2, [3, 8]) or leakage(text, 2))
        profile["tie"][0] = "invalid"
        self.assertIsNone(paired_note("name", {3, 8}, 2, profile, Counter()))

    def test_prompt_has_to_pass_separate_controls(self):
        x = dict(kind="name", multi=False, hard=False, compiled=True, counts=Counter(format=28))
        ev = [(x, Counter(), ["presentation"] * 36)] * 2
        args = ("source", 1, {2}, "previous", ev, ["prompt"] * 40, {"p": ["prompt"] * 48})
        with patch("src.experiments.task3_v15.prompt_verified", return_value=False):
            self.assertIsNone(propose(*args))
        with patch("src.experiments.task3_v15.prompt_verified", return_value=True):
            branch, tags, text = propose(*args)
            self.assertEqual((branch, tags), ("input_prompt", set()))
            self.assertFalse(audit(text, 1, tags) or leakage(text, 1))
            self.assertIsNone(propose(*args[:-1], {"p": ["prompt"] * 47 + ["silent"]}))

    def test_ub_is_retained(self):
        x = dict(kind="arm", multi=False, compiled=True, hard=False, pow=False, counts=Counter(ok=28))
        ev = [(x, Counter(ok=38, overflow=2), ["ok"] * 40)] * 2
        a, p = ["ok"] * 40, ["ok"] * 48
        self.assertTrue(overflow_only(ev, a, p))
        self.assertIsNone(propose("", 1, {3}, "previous", ev, a, {"p": p}))
        a[3] = "miss"
        self.assertFalse(overflow_only(ev, a, p))

    def test_blocked_path_requires_two_observations(self):
        x = dict(kind="battle", multi=True, compiled=True, blocked=True, data=[1, 0, 0])
        other = {**x, "blocked": False}
        old = "P1 sai. P1 là câu tiên quyết nên P2–P4 không được chấm. Kiểm tra riêng"

        def candidate(b):
            return propose("", 2, {3, 9}, old, [(r, Counter(), []) for r in (x, b)], [], {})

        with patch("src.experiments.task3_v15.reader_style", return_value="path"):
            self.assertIsNone(candidate(other))
            self.assertEqual(candidate(x)[1], {9})


class TrialTests(TestCase):
    def test_public_diff(self):
        trial = RESULTS_DIR / "NOP_BAI/02_THU_NGHIEM"
        for old, new, expected in (
            ("Task1_V11", "Task1_V13", 9),
            ("Task3_V13", "Task3_V15", 73),
            ("Task3_V13", "Task3_V15b", 73),
        ):
            before, after = [trial / v / "predictions.json" for v in (old, new)]
            report = read(RESULTS_DIR / "runs/experiments" / new.lower() / "report.json")["public"]
            self.assertIsNone(report["public_score"])
            self.assertEqual(digest(after), report["sha256"])
            x, y = [{r["sample_id"]: r["output"] for r in read(p)} for p in (before, after)]
            self.assertEqual(x.keys(), y.keys())
            self.assertEqual(len(y), 328)
            self.assertEqual(sum(x[k] != y[k] for k in x), expected)
            if new.startswith("Task1"):
                self.assertLess(report["v13"]["upper"], 0.92855)
                self.assertGreater(
                    report["v13"]["required_sse_reduction"], report["v13"]["max_sse_reduction"]
                )
