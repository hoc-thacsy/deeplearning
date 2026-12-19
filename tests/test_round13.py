from unittest import TestCase

from src.experiments.task1_v8 import apply, consistent, rule
from src.experiments.task3_v11 import compiler_message, revise, select, uncertain_names
from src.grading.evidence import DIMS
from src.probes.round13 import classify, panel
from src.probes.round13_holdout import disjoint
from src.probes.round13_multi import classify_csv, location


def runs(kind="arm", outcome="ok"):
    values=[outcome for _ in panel(kind)]
    return dict(plain=values,optimized=values.copy())


class IndependentTests(TestCase):
    def test_panels(self):
        for kind in ("arm","uniq","name"):
            cases=list(panel(kind))
            self.assertEqual([c[0] for c in cases[:12]],["standard"]*12)
            self.assertTrue(all(c[0]=="boundary" for c in cases[12:]))
            extra=list(disjoint(kind))
            self.assertTrue(extra)
            self.assertEqual(extra,list(disjoint(kind)))
            inputs=[raw for _,raw,_ in cases]+[raw for raw,_ in extra]
            self.assertEqual(len(inputs),len(set(inputs)))
            for raw,expected in extra:
                self.assertEqual(classify(kind,raw,expected,0,expected),"ok")

    def test_failure_types(self):
        def check(raw, rc=0):
            return classify("uniq","3\n3 2 3\n","2 3 2",rc,raw)
        self.assertEqual(check("2 2 3"),"order")
        self.assertEqual(check("3 2"),"no_count")
        self.assertEqual(check("0 3 2"),"wrong_count")
        self.assertEqual(check(""),"silent")
        self.assertEqual(check("2 3 2",124),"time")
        self.assertEqual(classify("arm","153","True",0,"true"),"case")
        self.assertEqual(classify("name","abc def","abcd",0,"abcde"),"nonminimal")

    def test_csv(self):
        data="@N 2\n@R 0|A\n@R 1|B\n"
        self.assertEqual(classify_csv(0,data,["A","B"]),"ok")
        self.assertEqual(classify_csv(0,data,["B","A"]),"names")
        self.assertEqual(classify_csv(0,data,["A"]),"count")
        self.assertEqual(classify_csv(1,"what():  stoi",[]),"stoi")
        self.assertEqual(classify_csv(0,"",[]),"unmeasured")

    def test_matching_location_only(self):
        msg="main.cpp: In function 'int prob2()':\nmain.cpp:7:5: error: wrong"
        self.assertEqual(location(msg,7),dict(line=7,column=5,part=2))
        self.assertFalse(location(msg,8))


class ScoreTests(TestCase):
    def test_full_replication_required(self):
        x=dict(kind="arm",multi=False,compiled=True,commented=False,pow=False,hard=False,f=.8,counts={})
        r=dict(x=x,v5=[1,1,3,1,1,1])
        extra=["ok"]*len(list(disjoint("arm")))
        evidence=runs()
        self.assertEqual(rule(r,evidence,extra,None),("logic_arm",{2:4}))
        self.assertIsNone(rule(r,evidence,extra[:-1],None))
        evidence["optimized"][0]="wrong"
        self.assertFalse(consistent(evidence))
        evidence["plain"][0]="wrong"
        self.assertIsNone(rule(r,evidence,extra,None))

    def test_p1_gate(self):
        x=dict(kind="tree",multi=True,compiled=True,pass1=True,blocked=False,
               data=[1,1,1],small=[1,1,1],parts={"2":"ok"})
        r=dict(x=x,p2=["ok"]*5,v5=[1,1,2,1,0,1])
        self.assertEqual(rule(r,{},["ok"]*3,None),("p2",{4:1}))
        x["blocked"]=True
        self.assertIsNone(rule(r,{},["ok"]*3,None))
        x.update(blocked=False,pass1=False)
        self.assertIsNone(rule(r,{},["ok"]*3,None))

    def test_comment_no_compile_credit(self):
        points=[0,0,2,1,0,1]
        item=dict(x=dict(kind="arm",multi=False,compiled=False,commented=True),
                  v5=points,retry=dict(unwrapped=True,results=["ok"]*7))
        change=rule(item,runs(),["ok"]*len(list(disjoint("arm"))),None)
        before=dict(rubric=dict(zip(DIMS,points)))
        result=apply(before,change)
        self.assertEqual(result["rubric"]["compilable"],0)
        self.assertEqual(result["total_score"],7)
        self.assertEqual(before["rubric"]["edge_case"],1)


class FeedbackTests(TestCase):
    def test_diagnostics_without_repairs(self):
        x=dict(raw=dict(line=7,err="'a' was not declared in this scope; did you mean 'answer'?"))
        self.assertIsNone(compiler_message(x,dict(line=6),{1}))
        text=compiler_message(x,dict(line=7,column=4,part=2),{1})
        self.assertIn("P2",text)
        self.assertIn("dòng 7, cột 4",text)
        self.assertNotIn("answer",text)
        self.assertNotIn("did you mean",text)

    def test_conversion_keeps_labels_and_needs_all_three_files(self):
        a=dict(x=dict(compiled=True,multi=True,blocked=True,hard=False),
               rule={3,6},detail=dict(issues={"1":["conversion"]}))
        tags={3,6}
        self.assertEqual(select(a,a,[0]*10,[0]*10,True),(tags,"conversion",tags))
        aux=dict(csv=dict(source=["stoi"]*2,short=["stoi"]*2))
        def test():
            return revise(2,"old",tags,"conversion",tags,a,aux,{},[])
        self.assertEqual(test(),("old",tags,None))
        aux["csv"]["reverse"]=["stoi"]
        self.assertEqual(test()[2],"conversion")
        aux["csv"]["reverse"]=["crash"]
        self.assertEqual(test(),("old",tags,None))

    def test_uncertain_names_only_qualifies_text(self):
        x=dict(multi=True,compiled=True,parts={},data=[1,1,0])
        a,b=dict(x=x),dict(x=dict(x,data=[1,.25,0]))
        old="tên hoặc thứ tự không khớp"
        self.assertTrue(uncertain_names(a,b,old))
        self.assertFalse(uncertain_names(a,a,old))
        aux=dict(csv=dict(source=["ok"],short=["ok"],reverse=["ok"]))
        self.assertEqual(revise(2,old,{3,6},"names",{3},a,aux,{},[]),(old,{3,6},None))
        self.assertEqual(revise(2,old,{3,6},"names",{3,6},a,aux,{},[])[2],"names")

    def test_no_praise_without_independent_evidence(self):
        def result(level,extra):
            return revise(level,"old",{8},"verified",set(),dict(kind="arm"),{},runs(),extra)
        self.assertEqual(result(1,[]),("old",{8},None))
        self.assertEqual(result(1,["wrong"]),("old",{8},None))
        self.assertEqual(result(1,["ok"]),("old",{8},None))
        all_ok=["ok"]*len(list(disjoint("arm")))
        self.assertEqual(result(2,all_ok),("old",{8},None))
        self.assertEqual(result(1,all_ok)[1:],(set(),"verified"))
