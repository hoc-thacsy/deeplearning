import unittest
from collections import Counter

from src.experiments.task1_v12 import proposal
from src.probes.task1_v12 import SEEDS, cases, classify
from src.probes.task1_v12_validation import holdout, pattern


def trial(kind, **overrides):
    x = dict(kind=kind, multi=False, blocked=False, compiled=True, hard=False,
             pow=False, counts=Counter(), f=.70)
    x.update(overrides)
    return dict(x=x, v5=[1, 1, 2, 0, 1, 1])


class V12Tests(unittest.TestCase):
    def test_reference_and_holdout(self):
        for kind in ("name", "uniq"):
            examples = [row for seed in SEEDS for row in cases(kind, seed)] + list(holdout(kind))
            self.assertEqual(len({s for s, _ in examples}), 104)
            for stdin, target in examples:
                if kind == "name":
                    a, b = stdin.split()
                    self.assertTrue(1 <= min(len(a),len(b)) <= max(len(a),len(b)) <= 10)
                    i = 1
                    while i < len(a) and a[i] < b[0]:
                        i += 1
                    self.assertEqual(target, a[:i]+b[0])
                    value = target
                else:
                    n, *values = map(int, stdin.split())
                    self.assertEqual(n, len(values))
                    self.assertTrue(1 <= n <= 10_000 and all(abs(v) <= 10**9 for v in values))
                    self.assertEqual(target, sorted(set(values), key=values.index))
                    value = " ".join(map(str, [len(target)] + target))
                self.assertEqual(classify(kind, stdin, target, value), "ok")

    def test_agreement_and_position_required(self):
        a = (["ok"]*16 + ["extended"]*8 + ["ok"]*8)*2
        self.assertEqual(pattern("name", (a, a)), "tie")
        b = a.copy()
        b[60] = "filtered"
        for pair in [(a,b), (b,b), (a[:32],a[:32]), (a[::-1],a[::-1])]:
            self.assertIsNone(pattern("name", pair))
        self.assertIsNone(pattern("arm", (a,a)))

    def test_proposal_safety(self):
        good = ["extended"]*8 + ["ok"]*32
        for flags in ({"blocked":True}, {"multi":True}, {"hard":True}, {"compiled":False},
                      {"f":.5}, {"counts":Counter(crash=1)}):
            self.assertIsNone(proposal(trial("name", **flags), "tie", (good,good)))
        self.assertEqual(proposal(trial("name"), "tie", (good,good)), ("tie", {2:3}))
        self.assertIsNone(proposal(trial("name"), "tie", (good,good[::-1])))
        self.assertIsNone(proposal(trial("name"), "after_cut", (good,good)))
        mixed = ["ok"]*20 + ["extended"]*20
        self.assertIsNone(proposal(trial("name"), "tie", (mixed,mixed)))
        bad = ["concatenated"]*40
        self.assertEqual(proposal(trial("name", f=.2), "join_all", (bad,bad)), ("join_all", {2:1}))

    def test_off_by_one(self):
        data = "5\n4 5 4 2 5\n"
        expected = [4,5,2]
        self.assertEqual(classify("uniq",data,expected,"3\n5 2"), "no_first")
        self.assertEqual(classify("uniq",data,expected,"3\n4 5 2 4"), "extra_last")
        self.assertNotEqual(classify("uniq",data,expected,"2\n5 2"), "no_first")
        ok = ["no_first"]*40
        self.assertEqual(proposal(trial("uniq"), "no_first", (ok,ok)), ("no_first",{2:3}))


if __name__ == "__main__":
    unittest.main()
