import unittest
from unittest.mock import patch

from src.experiments import task2_v11 as v11


class V11Tests(unittest.TestCase):
    def test_only_input_prompt_before_reading(self):
        valid = 'cout << "Input data: "; cin >> x;'
        self.assertEqual(v11.prompt(valid), "Input data: ")
        for code in (valid*2, valid.replace('Input', 'Output'), '// '+valid,
                     'cin >> x; cout << "Input data: ";', 'cout << "Input data"; cin >> x;'):
            self.assertIsNone(v11.prompt(code))

    def test_single_change_inside_prob3(self):
        code = 'int prob3(Node* p) {if (age(p)>high); {best=p;}} if (n<0) return;'
        self.assertEqual(v11.edit_condition(code), code.replace('); {', ') {'))
        code = 'int prob3(Node* p) {if (age(p)<age(best)) best=p;}'
        self.assertEqual(v11.edit_condition(code), code.replace('<', '>'))
        for text in ('', 'int prob2(int n){if(n<0) n++;}', 'void prob3(){ if(k<j){} if(k<i){} }',
                     'void prob3(){ if (p->next) return; }', 'void prob3(){ if (a<=b) return; }'):
            self.assertIsNone(v11.edit_condition(text))

    def test_hypothesis_requires_failed_old_and_perfect_edited(self):
        example = 'void prob3() { if (a>b); {f();} }'
        for old, new, expected in (
                ('EEEEE'*2, 'ABCDE'*2, True), ('ABCDE'*2, 'ABCDE'*2, False),
                ('EEEEE'*2, 'ABCDA'*2, False), (None, 'ABCDE'*2, False)):
            with patch.object(v11, "age_outputs", side_effect=[old, new]):
                self.assertEqual(v11.isolated_condition(example), expected)

    @patch.object(v11, "prompt_only", return_value=True)
    def test_prompt_requires_clean_output_on_all_inputs(self, check):
        p = dict(kind="name", compile=True, tests=["format"]*28)
        d = dict(checks=[("format",None)]*36)
        for probe, detail, tags in [(p,d,{2,3}), (p,dict(d,probe_error=True),{2}),
                                    (dict(p,tests=["format"]*27),d,{2}),
                                    (p,dict(checks=d["checks"][:-1]),{2})]:
            self.assertEqual(v11.trial("",probe,detail,tags), (None,tags))
        check.assert_not_called()
        self.assertEqual(v11.trial("",p,d,{2}), ("prompt",set()))

    @patch.object(v11, "isolated_condition", return_value=True)
    def test_p1_p2_p4_required_and_style_preserved(self, check):
        parts = {k:[1,1,1] for k in "1567"} | {"2":"ok","3":"wrong","4":"ok"}
        p = dict(kind="list",compile=True,parts=parts)
        d = dict(issues={},fields={})
        for key, value in [("5", [1,1,0]), ("6", "crash"), ("4", "wrong"), ("2", None)]:
            altered = dict(p, parts=parts | {key:value})
            self.assertEqual(v11.trial("",altered,d,{8}), (None,{8}))
        self.assertEqual(v11.trial("",p,dict(issues={"4":["null",1]}),{8}), (None,{8}))
        check.assert_not_called()
        self.assertEqual(v11.trial("",p,d,{8,10}), ("condition",{3,10}))

    def test_disagreement_never_changes_primary(self):
        primary = dict(v10={8}, v11={3}, rule="condition", kind="list")
        for secondary in (dict(primary,v10={8,10}), dict(primary,v11={3,10}),
                          dict(primary,kind="tree"), dict(primary,rule=None)):
            chosen, reasons = v11.consensus({"k":primary}, {"k":secondary})
            self.assertEqual(chosen["k"], {8})
            self.assertFalse(reasons)
        chosen, reasons = v11.consensus({"k":primary}, {"k":primary})
        self.assertEqual(chosen["k"], {3})
        self.assertEqual(reasons, {"condition_list":1})

    def test_input_counts(self):
        for kind,n in [("arm",46), ("name",63), ("uniq",61)]:
            suite = list(v11.inputs(kind))
            self.assertEqual(len(suite), n)
            self.assertTrue(all(x and y for x,y in suite))
