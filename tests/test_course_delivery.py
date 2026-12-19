"""Fast delivery checks that run on a clean checkout without student data."""
from hashlib import sha256
import json
from pathlib import Path
import re
import unittest
from zipfile import ZipFile

from src.paths import PROJECT_ROOT, RESULTS_DIR
from src.verify_submissions import check_bundle, files_1140, BASE_1140, CURRENT, BASE_1201, BASE_1509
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
            self.assertEqual(updated["candidate"], CURRENT[2][-1])

    def test_current_scores_and_paths(self):
        scoreboard = (RESULTS_DIR / "BANG_XEP_HANG_3_TASK.md").read_text(encoding="utf8")
        guide = (RESULTS_DIR / "NOP_BAI/README.md").read_text(encoding="utf8")
        for name, score, rank, expected in CURRENT:
            self.assertIn("01_TOT_NHAT/" + name + "_" + score + "/predictions.json", guide)
            self.assertIn(name.split("_")[1] + " · " + score.replace(".", ","), scoreboard)
            self.assertIn(expected[:12], guide)

    def test_course_documents(self):
        docs = PROJECT_ROOT / "docs"
        text = (docs / "BAO_CAO_VI.md").read_text(encoding="utf8")
        self.assertEqual(len(text.split("\n---\n")), 14)
        # The archived course documents cover the 15:09 snapshot.
        for _, score, _, _ in BASE_1509:
            self.assertIn(score.replace(".", ","), text)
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
