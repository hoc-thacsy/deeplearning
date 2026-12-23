"""python -m unittest claude.test_task1_v5"""
import unittest
from claude.task1_v5 import grade, score
from claude.test_task1_moi import P2, P3, P4, ONE
from claude.test_task1_v3 import T
class V5(unittest.TestCase):
    def test_single(self):
        f = lambda run, *v: score(False, 'int main(){}', run, grade(*v))[0]['total_score']
        seven, r = (1, 1, 2, 1, 1, 1), T((13, 'ok'), (7, 'wrong'))
        self.assertEqual([f(r, *seven), f({**r, 'kind': 'arm'}, *seven)], [9, 7])
        bad = T((20, 'wrong'))
        self.assertEqual([f(bad, 1, 0, 0, 0, 1, 1), f(bad, 1, 0, 0, 0, 0, 1), f(bad, *seven)], [4, 3, 7])
        self.assertEqual(f(T((20, 'crash')), 1, 0, 0, 0, 0, 1), 2)
    def test_giu_v4(self):
        self.assertEqual([score(True, s, {'compile': True, 'parts': {'1': [0, 0, 0]}}, ONE)[0]['total_score'] for s in (P3, P2, P2 + P3 + P4)], [1, 2, 8])
if __name__ == '__main__': unittest.main()
