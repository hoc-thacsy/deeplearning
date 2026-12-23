"""python -m unittest claude.test_task1_v3"""
import unittest
from claude.task1_v3 import grade, score
from claude.test_task1_moi import P2, P3, P4, ONE
T = lambda *a: {'compile': True, 'tests': [x for n, x in a for _ in range(n)]}
class V3(unittest.TestCase):
    def one(self, run, old): return score(False, 'int main(){}', run, old)[0]['total_score']
    def test_single(self):
        seven, three, two = grade(1, 1, 2, 1, 1, 1), grade(1, 0, 0, 0, 1, 1), grade(1, 0, 0, 0, 0, 1)
        self.assertEqual(self.one(T((14, 'ok'), (6, 'wrong')), seven), 9)
        for n in (10, 12, 13): self.assertEqual(self.one(T((n, 'ok'), (20 - n, 'wrong')), seven), 7)
        self.assertEqual(self.one(T((20, 'ok')), seven), 10)
        self.assertEqual(self.one(T((20, 'ok')), grade(1, 1, 4, 2, 1, 1)), 10)
        self.assertEqual([self.one(T((20, 'wrong')), o) for o in (three, two, seven)], [5, 3, 7])
        self.assertEqual([self.one(T((20, x)), two) for x in ('crash', 'silent')], [2, 2])
        self.assertEqual(self.one(T((3, 'time')), seven), 7)
    def test_multi(self):
        f = lambda s, p='x': score(True, s, {'compile': True, 'parts': {'1': [0, 0, 0] if p == 'x' else p}}, ONE)[0]['total_score']
        self.assertEqual([f(s) for s in (P3, P2, P2 + P4, P2 + P3 + P4)], [1, 3, 4, 7])
        self.assertEqual(f(P2 + P3 + P4, 'crash'), 1)
        self.assertEqual([f(s, [1, 1.0, 0.0]) for s in ('', P2 + P3 + P4)], [1, 7])   # dung ten, sai truong khac
if __name__ == '__main__': unittest.main()
