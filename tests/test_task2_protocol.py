import unittest
import unicodedata
from src.experiments.task2_protocol import check_folds, encode_labels, grams, merge_near, partition, score, signals, similarity
from archive.experiments.task2_candidate import evidence_changes, apply_changes, masks, boundary


class Task2ProtocolTests(unittest.TestCase):
    def test_unicode_labels_and_empty(self):
        names=["Lỗi hàm","Lỗi logic"]
        self.assertEqual(encode_labels([" "+unicodedata.normalize("NFD",names[0])],names),[1,0])
        self.assertEqual(encode_labels([],names),[0,0])
        with self.assertRaises(ValueError):
            encode_labels([names[0],names[0]],names)
        with self.assertRaises(ValueError):
            encode_labels(["unknown"],names)

    def test_macro_fixed(self):
        y=[[1]+[0]*9,[0]*10]
        report=score(y,y)
        self.assertEqual((report["macro"],report["macro_supported"],report["micro"]),(.1,1.,1.))
        self.assertEqual(score([[0]*10],[[0]*10])["macro"],0)
        with self.assertRaises(ValueError):
            score(y,[[0]*10])

    def test_token_groups(self):
        a=grams("// a\nint main(){return 3;}")
        b=grams("int main() {return 3; }")
        self.assertEqual(similarity(a,b),1)
        self.assertEqual(similarity(set(),set()),0)
        items={1:dict(group="a",grams=a),2:dict(group="b",grams=b)}
        merge_near(items)
        self.assertEqual(items[1]["group"],items[2]["group"])

    def test_folds_block_leaks(self):
        rows=[dict(group=g,exam="arm") for g in "aabcde"]
        bins=partition(rows,list(range(6)))
        self.assertTrue(any(0 in group and 1 in group for group in bins))
        with self.assertRaises(ValueError):
            check_folds(rows,list(range(6)),[[0,2],[1,3,4,5]])

    def test_blocked_p1_does_not_drop_secondary_observations(self):
        record={"source":"void prob1(){return;}","warnings":[],
                "probe":{"kind":"list","compile":True,"parts":{"1":"crash","3":"wrong"}},
                "detail":{"issues":{"1":["conversion",None],"3":["return",34]}}}
        flags=signals(record)
        self.assertEqual([flags[k] for k in ("blocked","p1_conversion","3wrong")],[1,1,1])
        x=dict(compiled=True,multi=True)
        self.assertEqual(apply_changes({3},evidence_changes(x,record["detail"])),{3,6})
        self.assertEqual(evidence_changes(x,{"issues":{"3":["return",None]}}),{})

    def test_no_target_features(self):
        item={"source":"int main(){}","warnings":[],"probe":{"kind":"arm","compile":True,"tests":["ok"]},
              "detail":{}}
        self.assertEqual(signals(item),signals(dict(item,y=[1]*10,feedback="x",level=2)))

    def test_edge_needs_ordinary_controls(self):
        x=dict(kind="arm",compiled=True,multi=False)
        mask=masks("arm")
        checks=[["ok",None] for _ in mask]
        checks[mask.index(True)]=["wrong",None]
        self.assertEqual(evidence_changes(x,{"checks":checks}),{"boundary_only":7})
        checks[mask.index(False)]=["wrong",None]
        self.assertEqual(evidence_changes(x,{"checks":checks}),{"ordinary_failure":-7})
        self.assertFalse(evidence_changes(x,{"checks":checks[:2]}))
        self.assertTrue(boundary("uniq","3\n2 2 2"))
        self.assertFalse(boundary("name","xyz ab"))
