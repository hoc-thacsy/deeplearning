import unittest

from src.experiments.task3_v13 import (
    clean_text, compiler_detail, consensus, contrast, insert_contrast, revise, supported,
)
from src.grading.feedback_audit import audit
from src.grading.guided_feedback import leakage
from src.grading.v4 import LABEL_SENTENCE


def single(rule, bug="bounds"):
    return dict(x=dict(kind="uniq",compiled=True,multi=False,pow=False,hard=False),
                detail={"checks":[[bug,None]]},rule=set(rule))


class LabelTests(unittest.TestCase):
    def test_compiler_disagreement_abstains(self):
        first, second = single({3,5}),single({3,4,5})
        self.assertEqual(consensus(first,first,{3,4,5}), {3,5})
        self.assertEqual(consensus(first,second,{3,4,5}), {3,4,5})

    def test_never_remove_the_last_label(self):
        self.assertEqual(supported(single({3}),{4}), {4})
        self.assertEqual(supported(single(set()),{4,5}), {4,5})

    def test_verified_runtime_symptoms_survive(self):
        for tag,bug in [(4,"timeout"),(5,"bounds"),(6,"return"),(2,"silent"),(8,"excess_prefix")]:
            self.assertEqual(supported(single({3},bug),{3,tag}),{3,tag})

    def test_ambiguous_termination_preserves_prediction(self):
        for issue in ("wrong","crash"):
            self.assertEqual(supported(single({3},issue),{3,4,5}),{3,4,5})

    def test_level_one_text_unchanged(self):
        text="Em tự kiểm tra lại nhé."
        a=single({3,5})
        self.assertEqual(revise(1,{3,4,5},text,a,a,{}),(text,{3,5},"secondary"))

    def test_remove_only_the_corresponding_sentence(self):
        text="Kết quả sai. "+LABEL_SENTENCE[4][0]+" "+LABEL_SENTENCE[8][0]
        self.assertEqual(clean_text(text,2,{3,4,8},{3,8}),"Kết quả sai. "+LABEL_SENTENCE[8][0])

    def test_primary_conversion_kept(self):
        row=dict(x=dict(multi=True,compiled=True,hard=False,blocked=True),rule={6},
                 detail={"issues":{"1":["conversion",None],"5":["conversion",None]}})
        self.assertEqual(supported(row,{3,6}),{6})
        row["detail"]["issues"]["3"]=["timeout",None]
        self.assertEqual(supported(row,{3,6}),{3,6})


class TextTests(unittest.TestCase):
    location={"line":5,"column":4,"part":2}
    x={"raw":{"err":"'id' was not declared in this scope; did you mean 'idx'?","line":5}}

    def test_stale_location_abstains(self):
        self.assertIsNone(compiler_detail(self.x,{1},dict(self.location,line=9),2))
        self.assertIsNone(compiler_detail(self.x,{1},{},2))

    def test_compiler_hints_and_no_fix(self):
        for level in (2,3):
            text=compiler_detail(self.x,{1},self.location,level)
            self.assertIn("P2",text)
            self.assertIn("dòng 5, cột 4",text)
            self.assertNotIn("idx",text)
            self.assertEqual("Em thử" in text,level==3)
            self.assertFalse(audit(text,level,[1]))
            self.assertFalse(leakage(text,level))

    def test_contrast_preserves_part_and_requires_exact_evidence(self):
        checks=["wrong","ok","wrong","wrong","wrong"]
        note=contrast("2",checks,"tree")
        self.assertIn("bốn ca",note)
        self.assertIsNone(contrast("2",checks[:-1],"tree"))
        self.assertIsNone(contrast("2",checks[:-1]+["timeout"],"tree"))
        old="P1 đúng. Ở P2, thứ tự khác kết quả mong đợi. P3 chưa làm."
        self.assertEqual(insert_contrast(old,{"4":note}),old)
        revised=insert_contrast(old,{"2":note})
        self.assertLess(revised.index("bốn ca"),revised.index("P3"))

    def test_tree_has_no_list_head(self):
        checks=["crash"]*5+["ok","ok","crash","ok","ok"]
        self.assertIsNone(contrast("4",checks,"tree"))
        self.assertIn("ở giữa",contrast("4",checks,"list"))


if __name__=="__main__":
    unittest.main()
