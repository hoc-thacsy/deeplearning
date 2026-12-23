"""Fast delivery checks that run on a clean checkout without student data."""
from hashlib import sha256
import json
from pathlib import Path
import re
import unittest
from zipfile import ZipFile

from src.paths import PROJECT_ROOT, RESULTS_DIR
from src.handoff import check_documents
from src.verify_submissions import check_bundle, files_1140, BASE_1140, CURRENT, BASE_2021, BASE_1201, current_files
from src.verify_submissions import BASE_0700, files_0700, LIVE, LATEST, latest_files
from src.experiments.score_ceiling import compare


class CourseDelivery(unittest.TestCase):
    def test_scored_baselines_and_trials(self):
        check_bundle()
        for path, (_, _, _, hashed) in zip(files_1140(), BASE_1140, strict=True):
            self.assertEqual(sha256(path.read_bytes()).hexdigest(), hashed)
        reports = RESULTS_DIR / "runs/experiments"
        for name in ("Task1_V12", "Task3_V14"):
            actual = RESULTS_DIR / "NOP_BAI/02_THU_NGHIEM" / name / "predictions.json"
            info = json.loads((reports / name.lower() / "report.json").read_text())["public"]
            self.assertEqual(sha256(actual.read_bytes()).hexdigest(), info["sha256"])
            self.assertEqual(len(json.loads(actual.read_bytes())), 328)
        self.assertAlmostEqual(compare("Task1_V12"), .91972443695)
        for criteria in ("review", "teaching"):
            comparison = json.loads((reports / "round15" / criteria / "comparison.json").read_text())
            self.assertEqual(comparison["previous"], BASE_1201[2][-1])
            self.assertEqual(comparison["candidate"], info["sha256"])

            updated = json.loads((reports / "round16/v15b" / criteria / "comparison.json").read_text())
            self.assertEqual(updated["previous"], BASE_1201[2][-1])
            self.assertEqual(updated["candidate"], BASE_2021[2][-1])

    def test_current_scores_and_paths(self):
        scoreboard = (RESULTS_DIR / "BANG_XEP_HANG_3_TASK.md").read_text(encoding="utf8")
        guide = (RESULTS_DIR / "NOP_BAI/README.md").read_text(encoding="utf8")
        for name, score, rank, expected in CURRENT:
            self.assertIn("01_TOT_NHAT/" + name + "_" + score + "/predictions.json", guide)
            self.assertIn(name.split("_")[1] + " · " + score.replace(".", ","), scoreboard)
            self.assertIn(expected[:12], guide)

    def test_0700_audit_matches_original_files(self):
        report = json.loads((RESULTS_DIR / "runs/experiments/course_audit/report_20261220.json").read_bytes())
        public = report["public"]
        self.assertEqual(public["prediction_rows"], {name.lower():328 for name,*_ in BASE_0700})
        labels = [{r["sample_id"]:set(r["output"]["taxonomy_error"]) for r in json.loads(p.read_bytes())}
                  for p in files_0700()[1:]]
        different = sum(labels[0][k] != labels[1][k] for k in labels[0])
        self.assertEqual(different,66)
        self.assertEqual(public["label_comparison"]["all"]["different"],different)
        for group in ("by_kind","by_level"):
            cases = public["label_comparison"][group].values()
            self.assertEqual(sum(r["n"] for r in cases),328)
            self.assertEqual(sum(r["different"] for r in cases),different)
        for i, items in enumerate(labels,2):
            counts = public[f"task{i}_output"]
            self.assertEqual(counts["empty"],sum(not x for x in items.values()))
            self.assertEqual(counts["total"],sum(map(len,items.values())))
        for name in ("battle","tree","list"):
            self.assertEqual(public["level_by_kind"][name],{"2": public["by_kind"][name]})
        self.assertEqual(sum(public["level2_gcc_quotes"].values()),0)
        self.assertEqual(public["blocked_above_one"],0)
        self.assertEqual(report["sample"]["third_matches_second"],32)

    def test_updated_scores_and_labels(self):
        manifest = json.loads((RESULTS_DIR / LIVE / "manifest.json").read_bytes())
        self.assertIsNone(manifest["Task1_V15"]["submitted_at"])
        self.assertEqual(manifest["Task2_V15"]["micro_f1"], 0.4922)
        self.assertEqual(manifest["Task2_V15"]["submitted_at"], "2026-12-20T10:44:00+07:00")
        self.assertEqual(manifest["Task3_V18b"]["submitted_at"], "2026-12-20T10:42:00+07:00")
        for paths, different in ((latest_files(), 68), (current_files(), 66)):
            a, b = [{row["sample_id"]: set(row["output"]["taxonomy_error"])
                     for row in json.loads(p.read_bytes())} for p in paths[1:]]
            self.assertEqual(a.keys(), b.keys())
            self.assertEqual(sum(a[k] != b[k] for k in a), different)
        self.assertEqual(latest_files()[2].read_bytes(), current_files()[2].read_bytes())
        self.assertNotEqual(latest_files()[1].read_bytes(), current_files()[1].read_bytes())

    def test_course_documents(self):
        docs = PROJECT_ROOT / "docs"
        text = (docs / "BAO_CAO_VI.md").read_text(encoding="utf8")
        self.assertEqual(len(text.split("\n---\n")), 14)
        check_documents()
        with ZipFile(docs / "SLIDES_VI.pptx") as deck:
            title = deck.read("ppt/slides/slide1.xml").decode()
            end = deck.read("ppt/slides/slide14.xml").decode()
            self.assertIn("4/15", end)
            self.assertIn("4,67", end)
            from src.replay_hybrid import check
            from src.contrast_archive import check as check_contrast, MANIFEST
            check()
            check_contrast()
            scores = json.loads(MANIFEST.read_bytes())
            snapshot = [("V15", CURRENT[0][1])] + [
                ("Contrast", f"{scores[key]['public_score']:.4f}") for key in ("Task2_Contrast", "Task3_Contrast")]
            for name, value in snapshot:
                shown = value.replace(".", ",")
                self.assertIn(shown, title)
                self.assertIn(name, title)
                self.assertIn(shown, text.split("\n---\n")[0])
            self.assertIn("V19 đạt 0,5221", text)
        guide = (docs / "CACH_TRINH_BAY_VI.md").read_text(encoding="utf8")
        self.assertEqual(guide.count("## "), 14)
        self.assertIn("15:00", guide)
        with ZipFile(docs / "BO_NOP.zip") as bundle:
            self.assertEqual(set(bundle.namelist()), {
                "BAO_CAO_VI.pdf", "SLIDES_VI.pdf", "SLIDES_VI.pptx", "MODEL_CARD_VI.pdf"
            })
            for member in bundle.namelist():
                self.assertEqual(bundle.read(member), (docs / member).read_bytes())
        self.assertTrue((docs / "DONG_GOP.docx").is_file())
        with ZipFile(docs / "SLIDES_VI.pptx") as slides:
            notes = [n for n in slides.namelist() if re.fullmatch(r"ppt/notesSlides/notesSlide\d+\.xml", n)]
            self.assertEqual(len(notes), 14)
            self.assertEqual(sum(int(re.search(r"(\d+) giây", slides.read(n).decode())[1]) for n in notes), 900)

    def test_report_distinguishes_scored_and_unscored_versions(self):
        docs = PROJECT_ROOT / "docs"
        archive = RESULTS_DIR / "NOP_BAI/03_DA_NOP/2026-12-20_Task3_V19"
        score = json.loads((archive / "manifest.json").read_bytes())["Task3_V19"]["public_score"]
        trial = RESULTS_DIR / "NOP_BAI/02_THU_NGHIEM/Task3_V20"
        self.assertIsNone(json.loads((trial / "manifest.json").read_bytes())["public_score"])
        for name in ("BAO_CAO_VI.md", "MODEL_CARD_VI.md"):
            text = (docs / name).read_text(encoding="utf8")
            self.assertIn(f"V19 đạt {score:.4f}".replace(".", ","), text)
            self.assertIn("V20 chưa có điểm public", text)
        with ZipFile(docs / "SLIDES_VI.pptx") as deck:
            slide = deck.read("ppt/slides/slide12.xml").decode()
            self.assertIn("V19", slide)
            self.assertIn(f"{score:.4f}".replace(".", ","), slide)
            self.assertIn("V20 chưa có điểm public", slide)
