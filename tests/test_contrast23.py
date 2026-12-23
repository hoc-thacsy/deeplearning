import unittest

from src.experiments.task2_contrast23 import confirmed, strategy, stable
from src.experiments.task3_contrast23 import hint
from src.experiments.task3_style23 import retrieve, select, category, overlap
from src.probes.contrast23 import controls, panel, verdict
from src.probes.uniq_contrast23 import holdout, expected
from src.probes.synthetic_data_generator import NAMES


class ContrastTests(unittest.TestCase):
    def test_submitted_contrast_scores(self):
        from src.contrast_archive import MANIFEST, check
        from src.quickcheck import read
        check()
        records = read(MANIFEST)
        a,b = records["Task2_Contrast"],records["Task3_Contrast"]
        self.assertEqual((a["public_score"],a["micro_f1"],b["public_score"]),(.3798,.5000,.5305))
        self.assertEqual(b["base_score"],b["public_score"])
        for r,clock in [(a,"16:36"),(b,"16:37")]:
            self.assertEqual((r["rank"],r["participants"]),(4,15))
            self.assertEqual(r["submitted_at"],f"2026-12-23T{clock}:00+07:00")
            self.assertGreater(r["public_score"],r["previous_score"])

    def test_control_design(self):
        variants=list(controls())
        self.assertEqual(len({v[0] for v in variants}),36)
        for kind in ("arm","uniq","name"):
            self.assertEqual(len(set(panel(kind))),40)
            for target in ("algorithm","edge"):
                self.assertEqual(sum(v[1]==kind and v[3]==target for v in variants),4)

    def test_independent_inputs(self):
        cases=list(holdout())
        self.assertEqual(len(set(map(tuple,cases))),96)
        self.assertTrue(set(panel("uniq")).isdisjoint(map(tuple,cases)))
        self.assertEqual(cases,list(holdout()))
        self.assertEqual(expected([3,1,3,2])["first"],[3,1,2])
        self.assertEqual(expected([3,1,3,2])["last"],[1,3,2])
        self.assertEqual(verdict("uniq",[3,1,3,2],"4 3 1 3 2"),"adjacent")
        self.assertEqual(verdict("uniq",[3,1,2],"3 1 2 3"),"sorted")
        self.assertEqual(verdict("uniq",[3,1,2],"3 3 1 2"),"ok")
        self.assertEqual(verdict("arm",153,"True"),"ok")
        self.assertEqual(verdict("arm",153,"true"),"wrong")

    def test_agreement_and_coverage(self):
        x=dict(complete=96,hits=dict(adjacent=96,first=8,sorted=3,last=8))
        a=dict(runs=[x,x],source="a")
        r=dict(kind="uniq",runs=[["adjacent","ok"]*20]*2,source="a")
        self.assertEqual(confirmed(r,a,"algorithm"),"adjacent")
        self.assertIsNone(confirmed(r,a,"edge"))
        self.assertIsNone(strategy(dict(runs=[x,dict(x,complete=95)])))
        self.assertIsNone(strategy(dict(runs=[dict(x,hits=dict(x["hits"],last=96))]*2)))
        self.assertFalse(stable(dict(runs=[["ok"]*39]*2)))
        self.assertFalse(stable(dict(runs=[["ok"]*39+["failed"]]*2)))
        with self.assertRaises(ValueError):
            confirmed(r,dict(a,source="b"),"algorithm")

    def test_text_only(self):
        row=dict(taxonomy_error=[NAMES[2],NAMES[3]],feedback="Bài có lỗi vòng lặp.")
        statuses=["ok"]*40
        self.assertEqual(hint(row,3,"adjacent",statuses),row)
        statuses[list(panel("uniq")).index((3,1,3,2))]="adjacent"
        for level in (1,2):
            self.assertEqual(hint(row,level,"adjacent",statuses),row)
        new=hint(row,3,"adjacent",statuses)
        self.assertEqual(new["taxonomy_error"],row["taxonomy_error"])
        self.assertIn("3, 1, 3, 2",new["feedback"])

    def test_retrieval_and_order(self):
        pool={"q":(2,"P1 gặp lỗi stoi"),"held":(2,"P1 không gọi được stof"),"c":(1,"Tốt.")}
        self.assertEqual(retrieve(pool,"q",2,"conversion"),["P1 không gọi được [hàm]"])
        self.assertEqual(retrieve(pool,"c",1,"praise"),[])
        self.assertEqual(select(["A","B"],str),"old")
        self.assertEqual(select(["B","A"],str),"new")
        self.assertEqual(select(["A","A"],str),"unstable")
        self.assertAlmostEqual(overlap("Tốt.","Tốt"),1)

    def test_no_false_praise(self):
        row=dict(taxonomy_error=[],feedback="Đã qua kiểm tra.")
        clean=dict(t_ok=1,d_ok=1,d_overflow=0,t_any_fail=0)
        self.assertIsNone(category(1,row,[clean,dict(clean,d_overflow=1)],""))
        self.assertEqual(category(1,row,[clean,clean],"")[0],"praise")
