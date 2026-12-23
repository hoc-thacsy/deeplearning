"""python -m unittest claude.test_build"""
import unittest
from claude.build import ALGO, EDGE, FUNC, IO, LOGIC, PRAISE, SLOW, grade, nested, task1, task2, task3
ONE = grade(1, 0, 0, 0, 0, 0)
class T(unittest.TestCase):
    def test_p1(self):
        f = lambda p, o=ONE, m=True: task1(m, 'x', {'parts': {'1': p}}, o)[1]
        self.assertEqual(f([0, 0, 0]), 'p1_im_lang')
        for p in ('crash', 'time', 'absent'): self.assertIsNone(f(p))
        self.assertIsNone(f([1, 1, 1], grade(1, 1, 4, 1, 1, 1))); self.assertIsNone(f([0, 0, 0], ONE, False))
    def test_comment(self):
        self.assertEqual(task1(False, '//int main(){}', {}, grade(0, 1, 4, 2, 1, 1))[0]['total_score'], 10)
        self.assertEqual(task1(False, '', {}, grade(0, 0, 0, 0, 0, 0))[0]['total_score'], 0)
    def test_labels(self):
        ok, low = grade(1, 1, 4, 1, 1, 1), grade(1, 1, 2, 1, 1, 1)
        self.assertEqual(task2(False, {}, ok, [LOGIC, EDGE, IO])[0], [EDGE])
        self.assertEqual(task2(False, {}, grade(1, 0, 4, 2, 1, 1), [IO])[0], [IO])
        self.assertEqual(task2(False, {}, low, [LOGIC])[0], [LOGIC])
        run = {'parts': {'1': [0, 0, 0]}}
        self.assertEqual(task2(True, run, ONE, [LOGIC, FUNC])[0], [LOGIC, FUNC])
        self.assertEqual(task2(True, run, ONE, [LOGIC, FUNC], True)[0], [LOGIC])
        self.assertEqual(task2(True, run, ONE, [FUNC], True)[0], [FUNC])
    def test_feedback(self):
        bad = {'taxonomy_error': [LOGIC], 'feedback': 'x'}; ok, low = grade(1, 1, 4, 1, 1, 1), grade(1, 1, 1, 0, 1, 1)
        f = lambda lv, s, tests, two=False: task3(lv, False, False, 'x', s, {'tests': tests}, bad, two)[0]
        self.assertEqual(f('Level 1 - x', ok, [])['feedback'], PRAISE)
        self.assertEqual(f('Level 2 - x', ok, []), bad); self.assertEqual(f('Level 1 - x', low, ['wrong'] * 4, True), bad)
        self.assertGreaterEqual(min(len(PRAISE), len(SLOW)), 50)
        src = 'for(int i=0;i<n;i++){ for(int j=0;j<i;j++) x(); }'
        self.assertTrue(nested(src)); self.assertFalse(nested('for(;;){ a(); } for(;;){ b(); }'))
        self.assertFalse(nested('for(i=0;i<n;i++) cin>>a[i]; for(i=0;i<n;i++) cout<<a[i];'))
        self.assertTrue(nested('for(i=0;i<n;i++) for(j=0;j<n;j++) x();'))
        none = {'taxonomy_error': [], 'feedback': 'x'}
        self.assertEqual(task3('Level 3 - x', False, True, src, ok, {}, none, True)[0]['taxonomy_error'], [ALGO])
if __name__ == '__main__': unittest.main()
