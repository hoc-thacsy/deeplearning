from fractions import Fraction
import unittest

from src.experiments import task2_v15 as trial
from src.probes import task2_v15 as probe
from src.quickcheck import read


class Task2V15(unittest.TestCase):
    def test_saved_file_and_floor(self):
        self.assertEqual(trial.check(), Fraction("0.37175") - Fraction(1, 210))
        info = read(trial.MANIFEST)
        self.assertIsNone(info["public_score"])
        self.assertEqual(info["loop_before"], 20)
        self.assertEqual(info["synthetic"]["families"], ["nameA"])
        for cache in ("gcc11_cache", "gcc15_cache"):
            results = info["synthetic"][cache]
            for metric in ("macro", "micro"):
                self.assertGreater(results["V15"][metric], results["V13"][metric])

    def test_reject_wrong_task_and_extra_label(self):
        with self.assertRaises(ValueError):
            trial.check(trial.DEST.parent / "Task3_V18a/predictions.json")
        base, rows = trial.baseline(), read(trial.FILE)
        changed = trial.audit(base, rows)
        row = next(r for r in rows if r["sample_id"] in changed)
        row["output"]["feedback"] = "test"
        with self.assertRaises(ValueError):
            trial.audit(base, rows)
        del row["output"]["feedback"]
        row["output"]["taxonomy_error"].append(trial.NAMES[0])
        with self.assertRaises(ValueError):
            trial.audit(base, rows)

    def test_same_line_and_two_compilers_required(self):
        _, _, bad, _ = next(probe.controls())
        line, fixed = probe.shift_edit(bad)
        ok = ({"compile": True}, {"checks": [["bounds", line]] * 2})
        other = ({"compile": True}, {"checks": [["bounds", line+1]] * 2})
        self.assertTrue(trial.proposals("uniq", bad, [ok, ok]))
        self.assertFalse(trial.proposals("uniq", bad, [ok]))
        self.assertFalse(trial.proposals("uniq", bad, [ok, other]))
        self.assertFalse(trial.proposals("uniq", fixed, [ok, ok]))
        self.assertIsNone(probe.shift_edit(bad + bad))

    def test_two_factors_and_stability(self):
        def modes(flag):
            return {opt: [flag] * 36 for opt in ("-O0", "-O2")}
        runs = dict(original=modes("bounds"), loop_only=modes("ok"),
                    capacity_only=modes("bounds"), both=modes("ok"))
        self.assertTrue(probe.supported("uniq", runs))
        runs["both"]["-O2"][0] = "error"
        self.assertFalse(probe.supported("uniq", runs))
        runs["both"] = modes("ok")
        runs["capacity_only"] = modes("ok")
        self.assertFalse(probe.supported("uniq", runs))

    def test_terminator_needs_effect_in_both_panels(self):
        old = {opt: ["null"] * 100 for opt in ("-O0", "-O2")}
        fixed = {opt: ["ok"] * 100 for opt in old}
        self.assertTrue(probe.compare("name", old, fixed))
        old["-O2"][0] = "ok"
        self.assertFalse(probe.compare("name", old, fixed))
        for opt in old:
            old[opt] = ["null"] * 64 + ["ok"] * 36
        self.assertFalse(probe.compare("name", old, fixed))
