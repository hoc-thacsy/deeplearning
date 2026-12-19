import json
import unittest

from src.experiments.course_audit import (
    LABELS, check_export, csv_pattern, constraint_audit, feedback_checks, gate_stats, grade_stats,
    overlap, sensitivity, label_comparison,
)


def grade(total):
    return dict(total_score=total, rubric={"logic":total})


class CourseAuditTests(unittest.TestCase):
    def test_count_ablation_is_paired_and_requires_all_files(self):
        checks = dict.fromkeys(("source","short","reverse"),["count","ok"])
        self.assertEqual(csv_pattern(checks), "prefilled_only")
        checks["short"] = ["count","crash"]
        self.assertEqual(csv_pattern(checks), "mixed")
        del checks["reverse"]
        with self.assertRaises(ValueError):
            csv_pattern(checks)
        self.assertEqual(csv_pattern({}), "unavailable")

    def test_count_ablation_does_not_promote_already_correct_results(self):
        for pair,label in ((["ok","ok"],"both_ok"),(["ok","count"],"zero_only"),
                           (["stoi","stoi"],"conversion"),(["count","count"],"count"),
                           (["unmeasured","unmeasured"],"unmeasured")):
            self.assertEqual(csv_pattern(dict.fromkeys(("source","short","reverse"),pair)), label)

    def test_rare_positive_and_absent_label(self):
        gold = [{i} for i in range(1,10)] + [{1}, set()]
        info = sensitivity(gold)
        self.assertEqual(info["perfect_macro"], .9)
        self.assertEqual(info["perfect_micro"], 1.)
        self.assertEqual(info["support"][LABELS[-1]], 0)
        self.assertNotIn(LABELS[-1],info["perfect_minus_one"])
        rare = info["perfect_minus_one"][LABELS[1]]
        common = info["perfect_minus_one"][LABELS[0]]
        self.assertEqual(rare["macro"],.8)
        self.assertEqual(rare["micro"],common["micro"])
        self.assertGreater(common["macro"],rare["macro"])
        self.assertEqual(gold[1],{2})

    def test_one_exam_with_two_malformed_ranges(self):
        rows = {k:{"input":{"exam_id":"x"}} for k in ("a","b","c")}
        exams = {"x":{"statement":"$1  n  10000$ et $-10^9  a_i  10^9$"}}
        info = constraint_audit(exams,rows)
        self.assertEqual(info["affected_programs"],3)
        self.assertEqual(info["ranges_without_operators"],2)

    def test_duplicate_after_comment_removal_and_blank_exclusion(self):
        first = {"a":"int x = 42;", "empty":" // placeholder"}
        second = {"b":"int x = 42; // extra", "other":""}
        info, flagged = overlap(first,second)
        self.assertEqual(flagged,{"a"})
        self.assertEqual(info["exact_clean"],1)
        self.assertEqual(info["near_sample_pairs"],0)

    def test_signed_score_error(self):
        result = grade_stats([grade(4),grade(1),grade(0)], [grade(1),grade(1),grade(2)], ["logic"])
        self.assertEqual((result["under"],result["over"],result["exact"]), (1,1,1))
        self.assertEqual(result["abs_sum"],5)
        self.assertEqual(result["squared_sum"],13)
        self.assertEqual(result["abs>=3"],1)
        self.assertEqual(result["exact_dimensions"]["logic"],1)
        with self.assertRaises(ValueError):
            grade_stats([grade(2)], [], ["logic"])

    def test_gate_only_sums_blocked_records(self):
        g = {"x":grade(4),"y":grade(3)}
        p = {"x":grade(1),"y":grade(2)}
        stats = gate_stats(g,p,{"x"})
        self.assertEqual(stats["squared_sum"],9)
        self.assertEqual(stats["abs_sum"],3)
        self.assertEqual(stats["above_one_gold"],1)
        self.assertEqual(stats["above_one_pred"],0)
        with self.assertRaises(ValueError):
            gate_stats(g,p,{"z"})

    def test_reject_unredacted_payloads(self):
        check_export({"macro":.6, "support":{LABELS[0]:1}}, {"hidden"})
        for payload in ({"hidden":3},{"sample_id":1},{"code_file":1},{"x":"arbitrary text"},
                        {"x":["a","b"]},{"feedback":2}):
            with self.assertRaises(ValueError):
                check_export(payload,{"hidden"})

    def test_feedback_diagnostic_never_returns_text(self):
        rows = {"id-a":dict(taxonomy_error=[], feedback="private_phrase #include")}
        info = feedback_checks(rows, {"id-a":1})
        self.assertEqual(info[1]["audit_flags"],1)
        for token in ("id-a","private_phrase","#include"):
            self.assertNotIn(token,json.dumps(info))

    def test_different_labels_are_not_errors_without_truth(self):
        a = {"x":dict(taxonomy_error=LABELS[:2]), "y":dict(taxonomy_error=[])}
        b = {"x":dict(taxonomy_error=LABELS[:2][::-1]), "y":dict(taxonomy_error=LABELS[:1])}
        kinds = {"x":"arm", "y":"list"}
        levels = {"x":1, "y":2}
        out = label_comparison(a,b,kinds,levels)
        self.assertEqual(out["all"]["different"],1)
        self.assertEqual(out["all"]["only_task3_nonempty"],1)
        self.assertNotIn("task3_exact",out["all"])
        check_export(out, {"x","y"})
        scored = label_comparison(a,b,kinds,levels,{"x":{1},"y":{1}})
        self.assertEqual(scored["all"]["task3_exact"],1)
        self.assertEqual(scored["all"]["agree_but_wrong"],1)
        with self.assertRaises(ValueError):
            label_comparison(a,b,kinds,{"x":1})
