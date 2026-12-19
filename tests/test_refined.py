import unittest

from src.probes.detail_probes import explain, symptom, extra_cases, mismatch_fields
from src.grading.evidence import features
from src.grading.guided_feedback import feedback, leakage
from src.probes.probe_cpp import cases
from src.grading.refined import refine


class RefinedChecks(unittest.TestCase):
    def test_array_diagnosis(self):
        for actual,kind in [("2 1 2","order"),("2 2 2","duplicate"),("2 1","missing_count"),
                            ("2","count_only"),("3 2 1","wrong_count"),("2 2 1","ok")]:
            self.assertEqual(explain("uniq","3\n2 1 2\n","2 2 1",actual),kind)

    def test_prefix(self):
        self.assertEqual(explain("name","ab b","ab","abb"),"excess_prefix")
        self.assertEqual(explain("name","ba z","baz","bz"),"nonminimal")
        self.assertEqual(explain("name","abc x","abcx","abc"),"invalid_prefix")

    def test_unique_extra_cases(self):
        for kind in ("arm","name","uniq"):
            old=set(dict(cases(kind)))
            for case,expected in extra_cases(kind):
                self.assertNotIn(case,old)
                self.assertEqual(explain(kind,case,expected,expected),"ok")

    def test_sanitizer_line(self):
        msg="main.cpp:9:8: runtime error: index 12 out of bounds"
        self.assertEqual(symptom(1,msg,10),("bounds",9))
        self.assertEqual(symptom(1,msg,8),("crash",None))
        self.assertEqual(symptom(0,msg,10),("",None))

    def test_csv_fields(self):
        rows=[["A","B","1-1-1900 AD","1-1-2000 AD","x|y"]]
        self.assertEqual(mismatch_fields("tree","@R 0|A|B|1900|1999|2\n@F 0|x\n",rows),["death"])
        self.assertEqual(mismatch_fields("list","@R 0|Z|B|1900|1999|2\n",rows),[])

    def test_no_feedback_leak(self):
        self.assertTrue(leakage("Sai ở dòng 23.",1))
        self.assertTrue(leakage("Em thay điều kiện này.",2))
        self.assertTrue(leakage("cout << n",2))
        self.assertFalse(leakage("Kết quả chưa đúng.",1))

    def test_witness_belongs_to_failure(self):
        x=features("int main(){}",{"kind":"uniq","compile":True,"tests":["wrong","crash"]},[0]*7)
        d={"checks":[["wrong_count",None],["bounds",15]]}
        tags=refine("",x,[],d,{3})
        self.assertIn(5,tags)
        texts=[feedback(x,tags,d,l) for l in [1,2,3]]
        for l,t in enumerate(texts[:2],1):
            self.assertFalse(leakage(t,l))
            self.assertNotIn("2, 1, 2, 4, 1",t)
        self.assertIn("dòng 15",texts[1])
        self.assertIn("2, 1, 2, 4, 1",texts[2])
        self.assertNotIn("5, 5, 5",texts[2])

    def test_overflow_not_automatically_wrong(self):
        x=features("int main(){}",{"kind":"arm","compile":True,"tests":["ok"]},[0]*7)
        self.assertEqual(refine("",x,[],{"checks":[["overflow",12]]},set()),set())

    def test_missing_count_alone(self):
        x=features("int main(){}",{"kind":"uniq","compile":True,"tests":["wrong"]},[0]*7)
        self.assertEqual(refine("",x,[],{"checks":[["missing_count",None]]},{3,7}),{2})

    def test_no_source_echo(self):
        x=features("abc",{"kind":"tree","compile":False,"line":3,
                   "err":"return-statement with no value 'private_text'"},[0]*7)
        text=feedback(x,{1,6},{},2)
        self.assertIn("dòng 3",text)
        self.assertNotIn("private_text",text)
        self.assertFalse(leakage(text,2))
