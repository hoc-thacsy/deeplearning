from unittest import TestCase

from src.experiments.task1_v7 import challenges, decide, proposal


def example(marker, *, multi=False):
    raw = "time" if marker == "timeout" else marker
    points = [1, 0, 2, 1, 0, 1] if raw == "time" else [1, 0, 0, 0, 1, 1]
    return dict(x=dict(kind="arm", compiled=True, multi=multi, blank=False,
                       raw=dict(tests=[raw]*3)),
                v5=points, retry=dict(results=[marker]*2), detail=dict(checks=[(marker, None)]*2))


class V7Tests(TestCase):
    def test_never_edit_multi_or_partially_successful(self):
        silent = example("silent")
        self.assertEqual(proposal(silent, silent), "complexity")
        self.assertIsNone(proposal(silent, example("silent", multi=True)))
        for marker in ("wrong", "ok", "format"):
            self.assertIsNone(proposal(silent, example(marker)))
        other = example("silent")
        other["retry"]["results"].append("wrong")
        self.assertIsNone(proposal(silent, other))

    def test_require_deadline_failures_on_every_challenge(self):
        data = example("timeout")
        self.assertEqual(proposal(data, data), "edge_case")
        self.assertTrue(decide("edge_case", ["timeout"] * 5))
        for marker in ["crash", "silent", "output"]:
            self.assertFalse(decide("edge_case", ["timeout", marker]))
        self.assertFalse(decide("edge_case", []))

    def test_no_output_rule(self):
        self.assertTrue(decide("complexity", ["silent", "crash"]))
        self.assertFalse(decide("complexity", ["crash", "output"]))
        self.assertFalse(decide("complexity", []))

    def test_challenges_respect_specification(self):
        for raw in challenges("uniq"):
            n, *vals = map(int, raw.split())
            self.assertEqual(n, len(vals))
            self.assertTrue(1 <= n <= 10000 and max(map(abs,vals)) <= 10**9)
        for raw in challenges("name"):
            a,b = raw.split()
            self.assertTrue(all(x.isalpha() and x.islower() and 1 <= len(x) <= 10 for x in (a,b)))
        self.assertEqual({1, 10**9}, {min(map(int,challenges("arm"))), max(map(int,challenges("arm")))})
        with self.assertRaises(ValueError):
            challenges("list")
