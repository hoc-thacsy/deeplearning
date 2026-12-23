"""python -m unittest claude.test_task1_v4"""
import unittest
from claude.task1_v4 import grade, score
from claude.test_task1_moi import P2, P3, P4, ONE
from claude.test_task1_v3 import T
class V4(unittest.TestCase):
    def test_single(self):
        f = lambda run, *v: score(False, 'int main(){}', run, grade(*v))[0]['total_score']
        self.assertEqual([f(T((n, 'ok'), (20 - n, 'wrong')), 1, 1, 2, 1, 1, 1) for n in (10, 13, 14, 20)], [7, 7, 9, 10])
        self.assertEqual(f(T((20, 'wrong')), 1, 0, 0, 0, 1, 1), 3)
        self.assertEqual(f(T((14, 'ok'), (6, 'wrong')), 1, 1, 4, 2, 1, 1), 10)
    def test_multi(self):
        f = lambda s, p, o=ONE: score(True, s, {'compile': True, 'parts': {'1': p}}, o)[0]['total_score']
        self.assertEqual([f(s, [0, 0, 0]) for s in (P3, P2, P2 + P4, P2 + P3 + P4)], [1, 2, 2, 8])
        self.assertEqual(f(P2 + P3 + P4, 'crash'), 1)
        self.assertEqual(f(P2 + P3 + P4, [1, 1, 1], grade(1, 1, 2, 1, 0, 1)), 8)
        self.assertEqual(f(P2 + P3 + P4, [1, 1, 1], grade(1, 1, 4, 1, 1, 1)), 9)
        self.assertEqual(f(P2, [1, 1, 1], grade(1, 1, 1, 0, 0, 1)), 4)
if __name__ == '__main__': unittest.main()
