import unittest
from itertools import product
from src.grading.evidence import features
from src.probes.probe_task1_v4 import adapt_driver, fixture, near_spelling
from src.quickcheck import grading
from src.tasks.task1_v4 import recover, qwk_upper_bound
from src.experiments.task3_v7 import diagnose, part_at
from src.tasks.task3_v6 import render
from src.experiments.audit_task3_v6 import prefix_candidates
from src.grading.guided_feedback import RESULTS


class AuditV6(unittest.TestCase):
    def test_count_only_repeated_prefix_observations(self):
        checks = [("ok", None), ("invalid_prefix", None), ("timeout", None)] * 2
        checks.append(("nonminimal", None))
        self.assertEqual(prefix_candidates(checks, ""), {"invalid_prefix"})

    def test_skip_diagnosis_when_exact_phrase_already_present(self):
        checks = [("nonminimal", None), ("excess_prefix", None)] * 2
        text = "Observed " + RESULTS["nonminimal"][0] + "."
        self.assertEqual(prefix_candidates(checks, text), {"excess_prefix"})


class GradeTrials(unittest.TestCase):
    def test_driver_does_not_rewrite_submission(self):
        raw="struct Date { int monthh; }; // .month\n"
        code=raw+"\n#undef main\n a.month=1;"
        error="main.cpp:4:5: error: 'struct Date' has no member named 'month'; did you mean 'monthh'?"
        self.assertEqual(adapt_driver(code,error),raw+"\n#undef main\n a.monthh=1;")
        self.assertEqual(adapt_driver(code,error.replace("cpp:4","cpp:1")),code)
        self.assertFalse(near_spelling("name","value"))
        self.assertFalse(near_spelling("m","n"))

    def test_tree_and_list_orders(self):
        order=(2,0,4,1,3)
        self.assertEqual(fixture("tree","2",order)[1],"@V4[BDAEC]")
        self.assertEqual(fixture("list","2",order)[1],"@V4[ABCDE]")
        self.assertEqual(fixture("battle","4",order,{1,2})[1],"@V4[ADE]")
        self.assertEqual(fixture("list","4",order,set())[1],"@V4[ABCDE]")

    def test_no_credit_on_ambiguous_cases(self):
        x=dict(multi=True,compiled=True,pass1=True,blocked=False,missing=[],parts={})
        for flags in (dict(blocked=True),dict(pass1=False),dict(missing=["2"]),
                      dict(parts={"2":"wrong"}),dict(compiled=False)):
            row=dict(x=dict(x,**flags))
            self.assertEqual(recover(row,{"2":["ok"]*5}),row)
        for checks in (["unsupported"],["ok"]*4,["ok"]*4+["wrong"]):
            self.assertEqual(recover(dict(x=x),{"2":checks}),dict(x=x))
        self.assertEqual(recover(dict(x=x),{"2":["ok"]*5})["x"]["parts"],{"2":"ok"})
        self.assertEqual(x["parts"],{})

    def test_bound_covers_known_grades(self):
        a,b=[0,3,7,10],[0,4,7,10]
        for y in product((0,3,7,10), repeat=4):
            base=grading(list(y),a)["qwk"]
            self.assertLessEqual(grading(list(y),b)["qwk"], qwk_upper_bound(a,b,base)+0.000051)


class FeedbackTrials(unittest.TestCase):
    def test_part_is_scoped(self):
        src='// prob4() {\nvoid prob2(){\n string s="}";\n}\nint x;'
        self.assertFalse(part_at(src,1,"list"))
        self.assertIn("P2",part_at(src,3,"list"))
        self.assertFalse(part_at(src,5,"list"))
        self.assertFalse(part_at(src,3,"arm"))

    def test_only_diagnostic_level_changes(self):
        code="int prob3(){\nreturn;\n}"
        x=features(code,dict(kind="list",compile=False,line=2,
                   err="return-statement with no value, in function returning 'int'"),[0]*7)
        old=render(dict(x=x,detail={}),{1},2)[1]
        for level in (1,3):
            self.assertEqual(diagnose(old,x,{1},level,code),old)
        new=diagnose(old,x,{1},2,code)
        self.assertIn("P3",new)
        self.assertEqual(new.count("dòng 2"),1)
        self.assertNotIn("Em thử",new)
        self.assertEqual(diagnose(old,x,set(),2,code),old)
