import unittest

from src.experiments.task3_v14 import (
    classify, compilation_note, count_note, filter_tags, reader_style, specific_error,
)
from src.experiments.task3_v14_probes import fresh_arrays
from src.grading.feedback_audit import audit
from src.grading.guided_feedback import leakage
from src.probes.round13 import panel
from src.probes.round13_holdout import disjoint


class ReaderTests(unittest.TestCase):
    def wrap(self, body):
        return "General* prob1(string filename, int& n){"+body+"}"

    def test_distinguish_input_parameter_and_literal(self):
        self.assertEqual(reader_style(self.wrap('ifstream f("file.csv");')), "path")
        self.assertEqual(reader_style(self.wrap('f.open("filename");')), "path")
        self.assertIsNone(reader_style(self.wrap('ifstream f(filename);')))
        self.assertIsNone(reader_style(self.wrap('/* f.open("file.csv"); */')))

    def test_allocation_after_count_is_not_initial(self):
        decl = "General* data=new General[n];"
        self.assertEqual(reader_style(self.wrap(decl)), "initial")
        for statement in ["n=0;", "n=count(filename);", "while(cin>>v)n++;", "int limit=20;"]:
            self.assertIsNone(reader_style(self.wrap(statement+decl)))

    def test_incomplete_syntax_abstains(self):
        self.assertIsNone(reader_style("General* prob1(string filename,int& n);"))
        self.assertIsNone(reader_style("General* prob1(string filename,int& n){ "))

    def test_count_contrast_requires_all_modes(self):
        prior="Kết quả đọc tệp của P1 thay đổi theo giá trị ban đầu của tham số số lượng."
        csv={key:["count","ok"] for key in ("source","reverse","short")}
        text=count_note(csv,prior)
        self.assertIn("ban đầu bằng không",text)
        self.assertIn("trên ba tệp thử",text)
        self.assertIsNone(count_note(dict(csv,short=["crash","ok"]),prior))
        self.assertIsNone(count_note({"source":["count","ok"]},prior))
        self.assertFalse(audit(text,2,[3]))
        self.assertFalse(leakage(text,2))


class CompilerTests(unittest.TestCase):
    err="return-statement with no value, in function returning 'General*'"
    raw=dict(compile=False,line=7,err=err)
    source=dict(x=dict(raw=raw))
    diagnostic=dict(compiler=[dict(line=7,column=9,category="bare_return",part="P1")])
    old="Lỗi biên dịch ở P1 tại dòng 7, cột 9. Lệnh trả về thiếu giá trị."

    def test_only_trusted_types(self):
        t=compilation_note(self.source,self.source,"",self.old,self.diagnostic)
        self.assertIn("con trỏ tới bản ghi tướng",t)
        self.assertFalse(audit(t,2,[1]))
        self.assertFalse(leakage(t,2))
        unknown=self.err.replace("General*","untrusted")
        self.assertIsNone(specific_error(unknown,"bare_return","",1))

    def test_abstain_if_line_column_or_cache_differs(self):
        for stale in (self.old.replace("7","8"),self.old.replace("9","2")):
            self.assertIsNone(compilation_note(self.source,self.source,"",stale,self.diagnostic))
        other=dict(x=dict(raw=dict(self.raw,line=1)))
        self.assertIsNone(compilation_note(self.source,other,"",self.old,self.diagnostic))

    def test_no_fix_for_delimiter(self):
        msg="no matching function for call to 'getline(std::ifstream&, std::string&, const char [2])'"
        text=specific_error(msg,"signature","",1)
        self.assertIn("đối số phân cách",text)
        self.assertFalse(leakage(text,2))


class LabelTests(unittest.TestCase):
    def row(self,checks,kind="name"):
        return dict(kind=kind,x=dict(kind=kind,compiled=True,hard=False,pow=False,multi=False,f=1),
                    detail=dict(checks=[[b,None] for b in checks]))

    def test_redundant_only_on_valid_nonminimal(self):
        row=self.row(["ok","ok","excess_prefix","nonminimal"])
        branch=classify(row,row,{3,8},None)
        self.assertEqual(branch,"prefix")
        self.assertEqual(filter_tags({3,8},branch),{3})
        for other in ["invalid_prefix","silent","crash"]:
            b=self.row(["ok","ok","nonminimal","nonminimal",other])
            self.assertIsNone(classify(b,b,{3,8},None))
            self.assertIsNone(classify(row,b,{3,8},None))

    def test_do_not_clear_other_diagnoses(self):
        row=self.row(["ok"]*15,"uniq")
        self.assertEqual(classify(row,row,{8},None),"clean")
        for tags in ({5},{2},{3,8}):
            self.assertIsNone(classify(row,row,tags,None))
        row["x"]["hard"]=True
        self.assertIsNone(classify(row,row,{8},None))

    def test_new_arrays_are_disjoint_and_reference_is_correct(self):
        previous={raw for _,raw,_ in panel("uniq")}|{raw for raw,_ in disjoint("uniq")}
        cases=list(fresh_arrays())
        self.assertEqual(len(cases),20)
        for stdin,answer in cases:
            self.assertNotIn(stdin,previous)
            previous.add(stdin)
            n,*data=map(int,stdin.split())
            self.assertEqual(len(data),n)
            unique=sorted(set(data),key=data.index)
            self.assertEqual([int(v) for v in answer.split()],[len(unique),*unique])


if __name__=="__main__":
    unittest.main()
