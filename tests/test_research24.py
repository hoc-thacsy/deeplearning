"""Guards for the held-out experiments and the public wording trial. No API or GPU."""

from hashlib import sha256
import unittest

from src.experiments import research24 as run
from src.probes.paired24 import mutations, oracle, KINDS_SINGLE
from src.probes.reader24 import complete_dates
from src.probes.synthetic_data_generator import NAMES, SEEDS
from src.probes.ties24 import tie_prediction
from src.quickcheck import read, validate
from src.submission_archive import digest


class ResearchTests(unittest.TestCase):
    def test_reader_same_initial_condition(self):
        ok, fail = [True, "ok"], [False, "runtime"]
        left = {"original_size": ok, "original_zero": fail}
        right = {"original_size": fail, "original_zero": ok}
        record = {"kind": "list", "runs": {"-O0": left, "-O2": right}}
        self.assertEqual(run.pass_state(record), "unstable")
        right["original_size"] = [True, "dates"]
        self.assertEqual(run.pass_state(record), "names")
        right["original_size"] = ok
        self.assertEqual(run.pass_state(record), "complete")
        del right["original_size"]
        self.assertEqual(run.pass_state(record), "unknown")

    def test_blocked_reader_independent_of_other_parts(self):
        priors = [
            dict(rubric=dict(compilable=1, io_format=1, logic=logic), total_score=2 + logic)
            for logic in (0, 4)
        ]
        for prior in priors:
            self.assertEqual(run.reader_score(prior, "blocked")["total_score"], 1)
            self.assertEqual(run.reader_score(prior, "names")["total_score"], 2)
            self.assertEqual(run.reader_score(prior, "unknown"), prior)

    def test_templates_and_controls(self):
        fixed = complete_dates(SEEDS["list"]["listB"])
        for field in ("born.day", "born.month", "death.day", "death.month"):
            self.assertIn("arr[i]." + field + "=stoi", fixed)
        variants = set()
        for kind in KINDS_SINGLE:
            for parent, src in SEEDS[kind].items():
                rows = list(mutations(kind, parent, src))
                self.assertEqual([v[1] for v in rows], ["algorithm"] * 2 + ["boundary"] * 2 + ["other"])
                variants.update([src] + [v[2] for v in rows])
        self.assertEqual(len(variants), 54)

    def test_prefix_counterexample_and_order(self):
        self.assertEqual(oracle("name", ("aa", "a")), ["aa"])
        self.assertEqual(tie_prediction("aa", "a"), "aaa")
        self.assertEqual(oracle("uniq", [2, 1, 2]), ["2", "2", "1"])
        self.assertEqual(oracle("arm", 153), ["True"])

    def test_feedback_needs_evidence(self):
        item = {"feedback": "X", "taxonomy_error": [NAMES[2]]}
        src = "example"
        one = {"n": 120, "hits": {"take_equal": 120, "ok": 72}}
        trace = {
            "source": sha256(src.encode()).hexdigest(),
            "kind": "name",
            "stable": True,
            "result": dict(one, extra=one),
        }
        self.assertEqual(run.revise(2, item, src, trace, None, False), (item, None))
        self.assertEqual(run.revise(1, item, src, trace, None, True), (item, None))
        self.assertEqual(run.revise(2, item, src, trace, None, True)[1], "take_equal")
        with self.assertRaises(ValueError):
            run.revise(2, item, "changed", trace, None, True)
        trace["result"] = one
        self.assertEqual(run.revise(2, item, src, trace, None, True), (item, None))

    def test_archive(self):
        base = run.outputs(run.CONTRAST)
        path = run.TRIALS / "Task3_Evidence24"
        new = validate(read(path / "predictions.json"), set(base), 3, {}, NAMES)
        info = read(path / "manifest.json")
        self.assertEqual(len(new), 328)
        self.assertEqual(digest(path / "predictions.json"), info["sha256"])
        self.assertEqual(digest(run.CONTRAST), info["base_sha256"])
        changes = [k for k in base if new[k] != base[k]]
        self.assertEqual(len(changes), info["changed"])
        self.assertEqual(len(changes), 8)
        for k in changes:
            self.assertEqual(new[k]["taxonomy_error"], base[k]["taxonomy_error"])
            self.assertFalse(run.audit(new[k]["feedback"], 2, sorted(run.tags(new[k]))))
            self.assertFalse(run.leakage(new[k]["feedback"], 2))
        report = read(run.PORTABLE / "checks.json")
        self.assertEqual(report["task3"], info)
        self.assertFalse(report["task2"]["candidate_gate"])
        self.assertEqual(report["task2"]["changed_by_ties"], 0)
        self.assertEqual(sum(info["level2_disagreements"].values()), 28)

    def test_paired_runs_and_adapters(self):
        main = read(run.PORTABLE / "partial24.json")
        extra = read(run.PORTABLE / "size24.json")
        more = read(run.PORTABLE / "transfer24.json")
        self.assertEqual(digest(run.PORTABLE / "partial24.safetensors"), main["sha256"])
        self.assertEqual(digest(run.PORTABLE / "exclude_listB.safetensors"), extra["sha256"])
        self.assertEqual(len(main["results"]), 6)
        for study in (main, extra, more):
            self.assertIsNone(study["public_score"])
        for mode in ("original", "exclude_listB"):
            self.assertEqual(
                extra["results"][mode]["draws"][0]["runs"],
                [s["macro"] for s in main["results"][mode]["runs"]],
            )
        for mode in ("masked", "exclude_listB"):
            self.assertEqual(
                more["results"][mode]["mean"]["macro"], main["results"][mode]["mean"]["macro"]
            )

    def test_blind_review_order_and_provenance(self):
        from src.experiments.blind24 import parse

        items = [("x", ()), ("y", ()), ("z", ())]
        ref = {"x": "first", "y": "second", "z": "tie"}
        self.assertEqual(parse(items, False, '["A","A","T"]'), ref)
        self.assertEqual(parse(items, True, '{"3":"T","1":"B","2":"B"}'), ref)
        with self.assertRaises(ValueError):
            parse(items, True, '{"3":"T","1":"B","4":"B"}')
        trial = read(run.PORTABLE / "checks.json")["task3"]
        report = read(run.PORTABLE / "blind24.json")
        self.assertEqual(report["sha256"], trial["sha256"])
        for model in report["results"].values():
            self.assertEqual(len(model["rounds"]), 2)
            self.assertTrue(all(len(v) == 9 for v in model["rounds"]))

    def test_inference_uses_saved_weights_without_leaderboard_labels(self):
        import collections

        counts = collections.Counter(
            label for r in run.outputs(run.ORDER).values() for label in r["taxonomy_error"]
        )
        for row in read(run.PORTABLE / "inference.json").values():
            self.assertIsNone(row["public_score"])
            self.assertEqual(row["rows"], 328)
            self.assertLessEqual(row["changed_rows"], row["rows"])
            self.assertEqual(sum(counts.values()) + row["added"] - row["removed"], sum(row["positives"]))
