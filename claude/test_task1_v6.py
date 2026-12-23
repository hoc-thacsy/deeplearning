"""python -m unittest claude.test_task1_v6"""
import unittest
from claude.task1_v6 import grade, score
from claude.test_task1_moi import P2, P3, P4, ONE
OK, BAD = [1, 1.0, 1.0], [0, 0.0, 0.0]
class V6(unittest.TestCase):
    def f(self, src, parts, old=ONE): return score(True, src, {'compile': True, 'parts': parts}, old)[0]['total_score']
    def test_cong_dong(self):
        c = {'1': 'crash', '6': 'crash', '2': 'ok'}
        self.assertEqual([self.f(s, c) for s in (P2, P2 + P4, P2 + P3 + P4)], [1, 1, 2])
    def test_cong_mo(self):
        mo = {'1': 'crash', '6': BAD}                       # chi can mot cach goi chay xong
        self.assertEqual([self.f(s, {**mo, '2': 'ok'}) for s in (P3, P2, P2 + P4, P2 + P3 + P4)], [1, 6, 7, 8])
        self.assertEqual([self.f(s, {**mo, '2': 'crash'}) for s in (P2, P2 + P4, P2 + P3 + P4)], [2, 2, 8])
    def test_khong_ha_diem(self):
        self.assertEqual(self.f(P2 + P3 + P4, {'1': OK, '2': 'ok'}, grade(1, 1, 4, 2, 1, 1)), 10)
        self.assertEqual(self.f(P2, {'1': OK, '2': 'crash'}, grade(1, 1, 1, 0, 0, 1)), 4)
if __name__ == '__main__': unittest.main()
