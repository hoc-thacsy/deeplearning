"""Offline regression checks. Neither public code nor an API key is needed."""

from collections import Counter
import unittest

from src.experiments import next25 as run
from src.probes.behaviour25 import TARGET, panel, assess, decision
from src.probes.holdout25 import challenge, previous


class EvidenceTests(unittest.TestCase):
    def test_distinct_panels_and_ambiguous_outcomes(self):
        for kind, alt in TARGET.items():
            rows = panel(kind)
            self.assertEqual(len({row[0] for row in rows}), len(rows))
            p = dict(kind=kind, stable=True, panels=assess(kind, [r[1] for r in rows]))
            self.assertEqual(decision(p), "correct")
            p["panels"] = assess(kind, [r[4][alt] for r in rows])
            self.assertEqual(len(p["panels"]), 2)
            self.assertEqual(decision(p), "algorithm")
            self.assertEqual(decision(dict(p, stable=False)), "unknown")
            p["panels"][0]["interior"] = 2
            self.assertEqual(decision(p), "abstain")

    def test_unseen_legal_names(self):
        prior = {row[0] for row in panel("name")} | {row[0] for row in previous()}
        fresh = {row[0] for row in challenge()}
        self.assertEqual(len(fresh), 386)
        self.assertFalse(prior & fresh)
        for line in fresh:
            self.assertRegex(line, r"^[a-z]{1,10} [a-z]{1,10}\n$")
        self.assertEqual(len({tuple(map(len, line.split())) for line in fresh}), 100)

    def test_tie_rejects_decoy_or_stale_measurements(self):
        p = dict(
            kind="name",
            source="src",
            split="public",
            stable=True,
            panels=assess("name", [r[4]["take_equal"] for r in panel("name")]),
        )
        c = dict(source="src", group="public", n=386, wrong=291, difference=0)
        t = dict(source="src", split="public", n=588, verified=True, edits=1, wrong=186)
        self.assertTrue(run.verified(p, c, t))
        self.assertFalse(run.verified(p, dict(c, difference=1), t))
        self.assertFalse(run.verified(p, c, dict(t, edits=2)))
        self.assertFalse(run.verified(p, dict(c, source="different"), t))
        self.assertFalse(run.verified(p, c, None))

    def test_blocked_reader_precedes_logic_and_format_is_not_wrong(self):
        old = dict(rubric=dict(compilable=1, io_format=1, logic=4), total_score=6)
        reader = dict(
            kind="tree", runs={o: {"original_zero": [False, "runtime"]} for o in ("-O0", "-O2")}
        )
        p = dict(stable=True, panels=[dict(interior=3), dict(interior=4)])
        history = [dict(tests=["wrong", "ok"]), dict(tests=["wrong"])]
        self.assertEqual(run.score(old, reader, p, history, True)["total_score"], 1)
        self.assertEqual(run.score(old, None, p, history, True)["total_score"], 5)
        history[0]["tests"].append("format")
        self.assertEqual(run.score(old, None, p, history, True), old)

    def test_files_and_exact_label_changes(self):
        report = run.read(run.REPORT / "summary.json")
        for number, name, base, count in [
            (2, "Task2_Proof25", run.ORDER, 7),
            (3, "Task3_Ground25", run.CONTRAST, 59),
        ]:
            path = run.TRIALS / name / "predictions.json"
            meta = report[f"task{number}"]
            self.assertEqual(meta["public_score"], 0.3779 if number == 2 else None)
            self.assertEqual(run.digest(path), meta["sha256"])
            self.assertEqual(run.digest(base), meta["base_sha256"])
            old = run.outputs(base)
            self.assertEqual(len(old), 328)
            trial = run.validate(run.read(path), set(old), number, {}, run.NAMES)
            self.assertEqual(sum(row != old[k] for k, row in trial.items()), count)
            if number == 2:
                added = Counter()
                for k, row in trial.items():
                    before, after = run.tags(old[k]), run.tags(row)
                    self.assertLessEqual(before, after)
                    added.update(after - before)
                self.assertEqual(added, {run.LOOP: 3, run.HARD: 2, run.ALGO: 2})
            else:
                self.assertEqual(sum(run.tags(row) != run.tags(old[k]) for k, row in trial.items()), 12)
                self.assertEqual(run.digest(path), run.read(run.REPORT / "blind.json")["sha256"])

    def test_reader_count_does_not_give_partial_credit(self):
        from src.probes.count25 import observe

        names = ["Alice", "Ben"]
        complete = "@N 2\n@K Alice\n@K Ben\n"
        self.assertEqual(observe(0, complete, names), "ordered")
        self.assertEqual(observe(0, complete, names[::-1]), "permuted")
        self.assertEqual(observe(0, "@N 2\n@K Name\n@K Alice\n", names), "shifted")
        self.assertEqual(observe(71, "@N 0\n", names), "zero")
        self.assertEqual(observe(124, complete, names), "runtime")

    def test_counterbalanced_review(self):
        from src.experiments.paired_review25 import assess

        summary = run.read(run.REPORT / "individual.json")
        self.assertEqual(summary["sha256"], run.digest(run.TRIALS / "Task3_Ground25/predictions.json"))
        for data in summary["results"].values():
            self.assertEqual(data, assess(data["votes"]))
            for group, label in data["stable"].items():
                self.assertEqual(data["votes"][group], [label, label])
