"""python -m unittest claude.test_task1_moi"""
import unittest
from claude.task1_moi import FULL, SAFE, done, grade, score
ONE, P2 = grade(1, 0, 0, 0, 0, 0), 'Node* prob2(G* g, int n){ Node* h=0; for(int i=0;i<n;i++) add(h, g[i]); return h; }'
P3 = 'G prob3(Node* h){ G a = h->general; while(h){ h = h->next; } return a; }'
P4 = 'void prob4(Node*& h, string s){ while(h){ Node* t = h; h = h->next; delete t; } }'
SILENT = {'parts': {'1': [0, 0, 0]}}
class T(unittest.TestCase):
    def total(self, src, run=SILENT, old=ONE, table=FULL, passed=False): return score(True, src, run, old, table, passed)[0]['total_score']
    def test_done(self):
        self.assertEqual(done(P2 + P3 + P4), [2, 3, 4])
        self.assertEqual(done('Node* prob2(G* g, int n){ return nullptr; } // ' + P3), [])
        self.assertEqual(done('Node* prob2(G* g,int n){ Node* a = new Node(); a->next = NULL; return a; }'), [])   # khong duyet mang
        self.assertEqual(done('Node* prob2(G* g, int n);' + P2), [2])                                             # khai bao truoc
    def test_score(self):
        self.assertEqual([self.total(s) for s in ('', P2, P2 + P4, P2 + P3 + P4)], [1, 6, 7, 9])
        self.assertEqual([self.total(s, table=SAFE) for s in (P2, P2 + P4, P2 + P3 + P4)], [4, 6, 8])
        for bad in ('crash', 'time', 'absent'): self.assertEqual(self.total(P2 + P3 + P4, {'parts': {'1': bad}}), 1)
        self.assertEqual(self.total(P3 + P4), 1)
    def test_passed(self):
        six, nine = grade(1, 1, 2, 1, 0, 1), grade(1, 1, 4, 1, 1, 1)
        self.assertEqual(self.total(P2 + P3 + P4, old=six), 6)
        self.assertEqual(self.total(P2 + P3 + P4, old=six, passed=True), 8)
        self.assertEqual(self.total(P2 + P3 + P4, old=nine, passed=True), 9)
    def test_single(self): self.assertEqual(score(False, P2, {}, ONE, FULL)[0], ONE)
if __name__ == '__main__': unittest.main()
