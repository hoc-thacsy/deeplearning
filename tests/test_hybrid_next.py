import unittest

from src.experiments.task2_hybrid2 import consistent_prefix, filter_reason
from src.experiments.task3_hybrid3 import fixed_filename, revise, ids
from src.probes.prefix23 import cases
from src.probes.synthetic_data_generator import NAMES
from src.replay_hybrid import check, LATEST, LATEST_SHA, LATEST_SCORE
from src.submission_archive import digest


class HybridNext(unittest.TestCase):
    def test_regressions(self):
        from src.experiments.hybrid_regression import check, compatible_counts, ARCHIVE
        from src.quickcheck import read
        check()
        log = read(ARCHIVE)
        t2 = log["Task2_Hybrid2"]
        self.assertEqual((t2["public_score"],t2["micro_f1"]), (0.3676,0.4968))
        self.assertEqual(log["Task3_Hybrid3"]["public_score"],0.5198)
        self.assertEqual(compatible_counts((3718,3727,3676),(4938,4968)),{2})
        self.assertEqual(compatible_counts((3718,3727,3676),(4938,9900)),set())

    def test_archive(self):
        check()
        self.assertEqual(LATEST_SCORE, 0.5305)
        self.assertEqual(digest(LATEST), LATEST_SHA)

    def test_name_panel(self):
        self.assertEqual(len(set(cases())), 100)
        self.assertTrue(all(1<=len(s)<=10 for pair in cases() for s in pair))
        counts = dict(prefix=2, wrong=4, ok=94)
        stats = {"-O0":counts, "-O2":counts}
        self.assertTrue(consistent_prefix(stats))
        self.assertFalse(consistent_prefix({"-O0":counts}))
        self.assertFalse(consistent_prefix(dict(stats, **{"-O2":dict(ok=100)})))
        row = dict(kind="name", rule=[3,8], f=dict(multi=False))
        self.assertEqual(filter_reason([row,row], [0.1]*4, stats), "prefix")
        self.assertIsNone(filter_reason([row,row], [.1,.1,.1,.2], stats))
        self.assertIsNone(filter_reason([row,dict(row,rule=[8])], [.1]*4, stats))

    def test_incomplete(self):
        f = dict(multi=True, parts_missing=1, parts_wrong=1, p1_pass=True)
        row = dict(kind="tree", rule=[3,8], f=f)
        self.assertEqual(filter_reason([row,row], [.01]*4, {}), "incomplete")
        for field in f:
            self.assertIsNone(filter_reason([row, dict(row,f=dict(f, **{field:0}))], [.01]*4, {}))

    def test_p1_only(self):
        start = "int prob1(std::string path){"
        for literal in ['ifstream in("a.csv");', 'in.open("a.csv");']:
            self.assertTrue(fixed_filename(start+"if(x){"+literal+"}}"))
            for code in ["// "+literal+"\n", "/*"+literal+"*/", 'in.open(path);', 'cout<<"ifstream";']:
                self.assertFalse(fixed_filename(start+code+"}"))
            self.assertFalse(fixed_filename(start+"} int main(){"+literal+"}"))
            self.assertFalse(fixed_filename(start+literal))
            self.assertFalse(fixed_filename("int prob1(string path); int main(){"+literal+"}"))

    def test_feedback_scope(self):
        src = 'int prob1(string s){ifstream f("a.csv");}'
        row = dict(taxonomy_error=[NAMES[0]],feedback="Lỗi biên dịch ở P1.")
        self.assertEqual(revise(row,1,{1,9},src,True),row)
        self.assertEqual(revise(row,2,{1},src,False),row)
        self.assertEqual(revise(row,2,{1,9},"",False),row)
        edited = revise(row,2,{1,9},src,False)
        self.assertEqual(ids(edited),{1,9})
        self.assertEqual(revise(edited,2,{1,9},src,False),edited)
        self.assertEqual(ids(revise(row,3,{1},"",True)),{1,4})
