from unittest import TestCase

from src.experiments.task1_v11 import proposal
from src.probes.task1_components import classify, pairs, replication
from src.probes.task1_v9 import fresh
from src.probes.round13 import panel
from src.probes.round13_holdout import disjoint


class ComponentTests(TestCase):
    def test_paired_answers_and_new_inputs(self):
        for kind in ["name","uniq"]:
            first = list(pairs(kind))
            second = list(replication(kind))
            self.assertEqual(len(first),24)
            self.assertEqual(len(second),24)
            self.assertEqual([v for _,v in first[::2]],[v for _,v in first[1::2]])
            keys = {i for i,_ in first+second}
            self.assertEqual(len(keys),48)
            old = {i for _,i,_ in panel(kind)} | {i for i,_ in [*disjoint(kind),*fresh(kind)]}
            self.assertFalse(keys & old)

    def test_component_separation(self):
        expect = [7,3,1]
        def check(text):
            return classify("uniq","",expect,text)
        self.assertEqual(check("3 1 3 7"),"order")
        self.assertEqual(check("3 7 3 3"),"wrong")
        self.assertEqual(check("7 3 1"),"missing_count")
        self.assertEqual(check("2 7 3 1"),"wrong_count")
        self.assertEqual(check("3 7 3 1"),"ok")
        self.assertEqual(classify("name","gax me","gam","gaa"),"invalid")
        self.assertEqual(classify("name","gax me","gam","gaxm"),"nonminimal")

    def test_no_credit_for_incomplete_evidence_or_higher_score(self):
        score={"rubric":{"logic":2}}
        ok=["ok"]*24
        order=["order"]*24
        self.assertEqual(proposal("uniq",score,order,order,ok,order)[1],{2:3})
        for bad in [[],order[:-1],order[:-1]+["wrong"],order[:-1]+["failed"]]:
            self.assertIsNone(proposal("uniq",score,order,bad,ok,order))
        self.assertEqual(proposal("name",score,ok,ok,ok,ok)[1],{2:3})
        self.assertIsNone(proposal("name",score,ok,ok[:-1]+["invalid"],ok,ok))
        score["rubric"]["logic"]=3
        self.assertIsNone(proposal("uniq",score,order,order,ok,order))
