from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
from unittest import TestCase

from src.experiments import task2_v12 as experiment
from src.probes import task2_v12 as probes
from src.probes.synthetic_data_generator import NAME_A, UNIQ_A
from src.quickcheck import read
from src.verify_submissions import current_files, SNAPSHOT_2003, SNAPSHOT_2019, SNAPSHOT
from src.paths import RESULTS_DIR


class TrialRiskTests(TestCase):
    def test_all_small_confusion_matrices(self):
        # Double-check the bound even if some of the new guesses are true.
        for p in range(1, 10):
            for m in range(1, 4):
                worst = Fraction(0)
                for truth in range(16):
                    for tp in range(min(p, truth) + 1):
                        for added_tp in range(min(m, truth - tp) + 1):
                            old = Fraction(2 * tp, p + truth)
                            new = Fraction(2 * (tp + added_tp), p + truth + m)
                            worst = max(worst, (old - new) / 10)
                self.assertEqual(worst, experiment.loss_bound(p, m))

    def test_frozen_inputs_and_separate_changes(self):
        with redirect_stdout(StringIO()):
            experiment.check()
        backup = RESULTS_DIR / SNAPSHOT_2003 / "Task2_V11_0.3665/predictions.json"
        self.assertEqual(backup.read_bytes(), experiment.BASE.read_bytes())
        self.assertEqual(
            current_files()[1].read_bytes(), (experiment.TRIALS / "Task2_V13/predictions.json").read_bytes()
        )
        base = experiment.base_rows()
        affected = []
        for v, penalty in [("V12", Fraction(1, 730)), ("V13", Fraction(1, 390))]:
            rows = read(experiment.TRIALS / ("Task2_" + v) / "predictions.json")
            result = experiment.audit(base, rows, v)
            self.assertEqual(Fraction(result["loss_bound_exact"]), penalty)
            affected.extend(r["sample_id"] for r in rows if r["output"] != base[r["sample_id"]])
            self.assertIsNone(result["public_score"])
            with self.assertRaises(ValueError):
                experiment.audit(base, rows, "V13" if v == "V12" else "V12")
        self.assertEqual(len(set(affected)), 2)
        self.assertGreater(Fraction(1, 730) + Fraction(1, 390), experiment.SCORE - experiment.RUNNER_UP)

    def test_scored_versions(self):
        for folder, version, macro, micro, time in (
            (SNAPSHOT_2019, "Task2_V12", 0.3659, 0.4906, "20:19"),
            (SNAPSHOT, "Task2_V13", 0.3718, 0.4938, "20:21"),
        ):
            saved = RESULTS_DIR / folder
            row = read(saved / "manifest.json")[version]
            self.assertEqual(row["public_score"], macro)
            self.assertEqual(row["macro_f1"], macro)
            self.assertEqual(row["micro_f1"], micro)
            self.assertEqual(row["rank"], 1)
            self.assertEqual(row["submitted_at"], "2026-12-19T" + time + ":00+07:00")
            trial = experiment.TRIALS / version / "predictions.json"
            self.assertEqual((saved / row["file"]).read_bytes(), trial.read_bytes())

    def test_both_caches_and_limits_of_evidence(self):
        report = read(experiment.REPORT)
        for gcc in ("gcc11_cache", "gcc15_cache"):
            data = report[gcc]
            scores = data["synthetic"]["scores"]
            self.assertLess(scores["diagnostic"]["macro"], scores["v11"]["macro"])
            for version, seed in (("V12", "nameA"), ("V13", "uniqA")):
                self.assertEqual(data["sample"]["n"], 32)
                self.assertEqual(data["sample"]["checks"][version]["added"], 0)
                self.assertEqual(data["synthetic"]["n"], 439)
                self.assertGreater(scores[version]["macro"], scores["v11"]["macro"])
                self.assertEqual(
                    data["synthetic"]["checks"][version], dict(added=4, correct_additions=4, seeds=[seed])
                )
                self.assertEqual(data["leave_one_seed_out"][seed][version]["macro"], 0)


class CppRuleTests(TestCase):
    def test_local_edits_only(self):
        self.assertEqual(list(probes.edits("name", NAME_A)), [])
        self.assertEqual(
            list(probes.edits("name", NAME_A.replace("i<(int)", "i<=(int)"))), [("terminator", NAME_A)]
        )
        self.assertEqual(
            list(probes.edits("uniq", UNIQ_A.replace("i=0;i<m", "i=1;i<m"))), [("start", UNIQ_A)]
        )
        self.assertFalse(list(probes.edits("name", "for(int i=1;i<=a.size();i++){cout<<a.substr(0,i);}")))

    def test_no_extra_label_when_unstable_or_already_present(self):
        src = NAME_A.replace("i<(int)", "i<=(int)")
        probe = dict(kind="name", compile=True, tests=["wrong"])
        self.assertEqual(list(probes.eligible(src, probe, {3})), [("terminator", 5)])
        self.assertEqual(list(probes.eligible(src, probe, {3, 5})), [])
        for fail in ("silent", "time", "crash"):
            self.assertEqual(list(probes.eligible(src, dict(probe, tests=["wrong", fail]), {3})), [])

    def test_oracles_and_rejection(self):
        self.assertEqual(probes.array_case([8, 2, 8, -3, 0, 2])[1], "4 8 2 -3 0")
        self.assertEqual(len(list(probes.cases("name", 2))), 32)
        self.assertEqual(len(list(probes.cases("uniq", 2))), 35)
        cases = [("a b", "ab")] * 9
        self.assertTrue(probes.compare("name", cases, ["a\x00b"] * 9, ["ab"] * 9))
        self.assertFalse(probes.compare("name", cases, ["a\x00c"] * 9, ["ab"] * 9))
        self.assertFalse(probes.compare("uniq", cases, ["err"] * 9, ["ab"] * 8 + ["err"]))
