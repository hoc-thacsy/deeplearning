from copy import deepcopy
import unittest

from src.experiments.task3_v18 import (
    BASE, FILES, check, check_rows, compile_note, csv_note, read
)


class Task3V18(unittest.TestCase):
    def test_release_factors(self):
        info = check()
        self.assertEqual(len(read(BASE)), 328)
        for version, path in FILES.items():
            changes = [(a["output"], b["output"]) for a, b in zip(read(BASE), read(path), strict=True)
                       if a != b]
            self.assertEqual(len(changes), info["public"][version]["changed"])
            for before, after in changes:
                self.assertEqual(before["taxonomy_error"], after["taxonomy_error"])
                self.assertNotEqual(before["feedback"], after["feedback"])
                if version == "V18a":
                    self.assertIn("Lỗi biên dịch", after["feedback"])
                if version == "V18b":
                    self.assertIn("P1", after["feedback"])

    def test_compiler_needs_location_and_agreement(self):
        original = "Lỗi biên dịch ở P2 tại dòng 8, cột 11. Tên chưa được khai báo."
        obs = {"line": 8, "column": 11}
        probe = {"line": 8, "compile": False, "err": "'x' was not declared in this scope; did you mean 'y'?"}
        for kind, role in (("tree", "dựng cây"), ("battle", "tạo danh sách"), ("list", "tạo danh sách")):
            edit = compile_note(original, kind, obs, [probe, probe])
            self.assertIn(role, edit[1])
            self.assertNotIn("did you mean", edit[1])
            self.assertIn("dòng 8, cột 11", edit[1])
            self.assertIsNone(compile_note(original, kind, obs | {"line": 7}, [probe, probe]))
            self.assertIsNone(compile_note(original, kind, obs, [probe, probe | {"err": "other"}]))

    def test_confirmed_conversion_only(self):
        obs = {case+"_zero":["conversion", None] for case in ("original", "subset", "reversed")}
        runs = {key:[False, "runtime"] for key in obs}
        gate = dict(kind="tree", group="sample_blocked", runs={"-O0":runs, "-O2":runs})
        history = [dict(issues={i:["conversion", None] for i in ("1", "5")})]*2
        args = ("P1 sai.", {3,6}, obs, gate, history)
        evidence = dict.fromkeys(obs, "stof")
        self.assertIn("stof", csv_note(*args, evidence)[1])
        self.assertIsNone(csv_note(*args, evidence | {"original_zero": "stoi"}))
        self.assertIsNone(csv_note(*args, dict.fromkeys(obs, "untrusted")))
        gate["group"] = "sample_pass"
        self.assertIsNone(csv_note(*args, evidence))

    def test_no_other_level_or_label_changes(self):
        base = {"test":dict(taxonomy_error=[], feedback="Em làm tốt.")}
        trial = deepcopy(base)
        trial["test"]["feedback"] = "Em đã làm tốt."
        for level in (1, 3):
            with self.assertRaises(ValueError):
                check_rows(base, trial, {"test":level}, [])
        trial["test"]["taxonomy_error"] = ["Lỗi logic"]
        with self.assertRaises(ValueError):
            check_rows(base, trial, {"test":2}, ["Lỗi logic"])


if __name__ == "__main__":
    unittest.main()
