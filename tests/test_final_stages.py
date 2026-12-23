import json
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from src.experiments import task2_v17 as loop
from src.probes import task3_v18 as p1
from src.replay_best import check


class TestFinalStages(unittest.TestCase):
    def test_loop_guard_location(self):
        diagnostic = "main.cpp:2:15: error: 'limit' was not declared in this scope"
        self.assertTrue(loop.guard_diagnostic("/* test */\nfor(int i=0;i<limit;++i){}", diagnostic))
        self.assertFalse(loop.guard_diagnostic("while(limit){}\nreturn limit;", diagnostic))
        self.assertFalse(loop.guard_diagnostic("int x;\nfor(int i=limit;i<10;++i){}", diagnostic))
        self.assertFalse(loop.guard_diagnostic('int x;\n// while(limit){}', diagnostic))
        self.assertFalse(loop.guard_diagnostic('int x;\nputs("while(limit)");', diagnostic))

    def test_primary_guard_rejects_cascaded_error(self):
        row = dict(src="while(limit){}", probe={"line":1, "err":"'limit' was not declared in this scope"})
        self.assertTrue(loop.primary_guard((row, row)))
        prior = dict(row, probe={"line":1, "err":"expected ';' before 'while'"})
        self.assertFalse(loop.primary_guard((row, prior)))
        self.assertFalse(loop.primary_guard((prior, prior)))

    def test_only_one_loop_bound_at_a_time(self):
        self.assertTrue(set(loop.PANELS[0]).isdisjoint(loop.PANELS[1]))
        code = "while(t>=10){ t/=10; } for(int j=1;j<n;++j){}"
        self.assertEqual(list(loop.edits(code)), [code.replace(">=10", ">0"), code.replace("j=1", "j=0")])
        self.assertEqual(list(loop.edits("// "+code)), [])
        self.assertEqual(list(loop.edits("while(t>9){ x/=10; }")), [])

    def test_require_compiler_agreement(self):
        probe = dict(kind="arm", compile=True, tests=["wrong"])
        row = dict(src="for(int i=1;i<n;i++){}", probe=probe, V13={3})
        self.assertEqual(loop.candidate((row, row)), "bound")
        self.assertIsNone(loop.candidate((row, dict(row, V13={2}))))

    def test_unique_patch_and_stable_answers(self):
        expected = [loop.arm_goal(x) for panel in loop.PANELS for x in panel]
        bad = ["False"] * len(expected)
        code = "for(int i=1;i<d;i++){}"
        with patch.object(loop, "answers", side_effect=[bad, bad, expected, expected]):
            self.assertTrue(loop.corrected(code))
        with patch.object(loop, "answers", side_effect=[bad, expected]):
            self.assertFalse(loop.corrected(code))
        with patch.object(loop, "answers", side_effect=[bad, bad, expected, expected, expected, expected]):
            self.assertFalse(loop.corrected(code + code))

    def test_retry_requires_three_confirmed_cases(self):
        diag = "/usr/include/c++/11/debug/vector:438: operator[] attempt to subscript container with out-of-bounds\n index"
        self.assertTrue(p1.debug_index_error(134, diag))
        self.assertFalse(p1.debug_index_error(0, diag))
        self.assertFalse(p1.debug_index_error(134, "free(): invalid pointer"))
        job = ("k", "tree", "", None)
        original = ("k", {"csv": {k: ["crash", None] for k in "abc"}})
        debug = ("k", {"csv": {k: ["bounds", None] for k in "abc"}, "details": dict.fromkeys("abc", "index")})
        with patch.object(p1, "probe", side_effect=[original, debug]):
            self.assertEqual(p1.confirmed_probe(job), debug)
        debug[1]["details"].pop("c")
        with patch.object(p1, "probe", side_effect=[original, debug]):
            self.assertEqual(p1.confirmed_probe(job), original)

    def test_replay_refuses_wrong_ids_or_digest(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "predictions.json"
            ids = set(range(328))
            path.write_text(json.dumps([dict(sample_id=k) for k in ids]))
            expected = sha256(path.read_bytes()).hexdigest()
            check(path, expected, ids)
            with self.assertRaises(ValueError):
                check(path, "0"*64, ids)
            with self.assertRaises(ValueError):
                check(path, expected, set(range(1, 329)))
