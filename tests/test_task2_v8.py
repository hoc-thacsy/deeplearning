import unittest

from archive.experiments.task2_v8 import audit_branches, audit_delta, decline_bound, evidence, fixed_input, options


class HardCodeTests(unittest.TestCase):
    def test_fixed_paths(self):
        for code in ('auto f = ifstream("a.csv");', 'return prob1("b.csv", n);'):
            self.assertEqual(fixed_input(code), "literal")
        for code in ('string path="a.csv"; int n=countRows(path);',
                     'auto name="b.csv"; std::ifstream fin(name);'):
            self.assertEqual(fixed_input(code), "assigned")

    def test_negative_controls(self):
        for code in ('int main(){int n; prob1("demo.csv",n);}',
                     '/* ifstream("demo.csv"); */ ifstream file(path);',
                     'string path="a.csv"; path=filename; ifstream file(path);',
                     'string note="b.csv"; ifstream file(path);',
                     'const int MAX=20; char col[20];',
                     'for(int r=0;r<20;r++) process(row[r]);'):
            self.assertIsNone(fixed_input(code))

    def test_record_limit(self):
        self.assertEqual(fixed_input('for(int r=0; r<20 && getline(f,s); ++r){}'), "limit")

    def test_only_new_label(self):
        base = {1, 6}
        code = 'auto x = prob1("file.csv", n);'
        for multi in (True, False):
            x = dict(multi=multi, kind="list" if multi else "arm")
            self.assertEqual(options(code, x, {}, base)["v8"], {1, 6, 9} if multi else base)
        self.assertEqual(base, {1, 6})

    def test_io_alternative_is_separate(self):
        detail = {"checks": [["ok", None]]*5 + [["missing_count", None],["wrong_count", None]]}
        result = options("", dict(kind="uniq", multi=False), detail, {2, 3})
        self.assertEqual(result["io_only"], {3})
        self.assertEqual(result["v8"], {2, 3})


class V8AuditTests(unittest.TestCase):
    def test_unrelated_validation_improvement(self):
        def fixture(branch):
            item = dict(v7=set(), filename=set(), size=set(), v8={9}, io_only=set())
            item[branch] = {9}
            return {"one": item}
        report = audit_branches({}, fixture("size"), fixture("filename"))
        self.assertEqual(report["untested_public_rules"], ["filename"])
        report = audit_branches(fixture("filename"), {}, fixture("filename"))
        self.assertEqual(report["untested_public_rules"], [])

    def test_legacy_match_does_not_prove_execution(self):
        code = 'void unused_demo(){int n; prob1("example.csv", n);}'
        self.assertEqual(fixed_input(code), "literal")
        self.assertEqual(evidence({"compiled":False}), "no_executable")
        self.assertEqual(evidence({"compiled":True, "data":"crash"}), "crash")
        self.assertEqual(evidence({"compiled":True, "data":[1,1,0], "small":[1,1,0]}),
                         "count_and_names_match_both_sizes")

    def test_only_additions_with_reordered_labels(self):
        a = {"a":{"taxonomy_error":["logic","loop"]}, "b":{"taxonomy_error":[]}}
        b = {"b":{"taxonomy_error":["hard"]}, "a":{"taxonomy_error":["loop","logic"]}}
        self.assertEqual(audit_delta(a, b, "hard"), dict(changed=1, total=[2,3], hard_code=[0,1]))
        with self.assertRaises(ValueError):
            audit_delta(b, a, "hard")
        with self.assertRaises(ValueError):
            audit_delta(a, b, "other")

    def test_micro_bound_is_conditional(self):
        self.assertEqual(decline_bound(4, 0.4852, 0.4822), 0)
        self.assertEqual(decline_bound(5, 0.4852, 0.4822), 1)
        with self.assertRaises(ValueError):
            decline_bound(4, 0.4852, 0.4853)
