from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from zipfile import ZipFile

from src import verify_submissions as catalog
from src.experiments.package_trials import archive
from src.experiments.task3_label_study import focused, keep
from src.experiments.task3_v10 import revised_text
from src.grading.v4 import LABEL_SENTENCE


def model(rule, loop=.81, algorithm=.90):
    return (set(rule), [0., 0., .82, loop, .83, 0., .99, algorithm, 0., 0.])


class SecondaryLabelTests(TestCase):
    def test_keep_other_types_and_exclude_edge(self):
        data = model([1])
        self.assertEqual(focused(data, data, .8), {1, 3, 4, 5, 8})
        self.assertEqual(focused(data, data, .95), {1, 3, 5})
        self.assertEqual(keep(data, data, .95), {1})

    def test_keep_rule_evidence_and_strong_probabilities(self):
        data = model([4], algorithm=.95)
        self.assertEqual(focused(data, data, .95), {3, 4, 5, 8})

    def test_reject_disagreement(self):
        data = model([1])
        for other in (model([1], loop=.2), model([1], algorithm=.99)):
            self.assertEqual(focused(data, other, .95), {1, 3, 4, 5, 8})

    def test_do_not_remove_only_evidence(self):
        data = model([7])
        self.assertEqual(focused(data, data, .95), {3, 4, 5, 8})

    def test_limit_edits_to_matching_sentences(self):
        statement = "Kết quả sai ở phần kiểm tra số."
        label, tip = LABEL_SENTENCE[4]
        text = statement + " " + label
        self.assertEqual(revised_text(text, 2, {3, 4}, {3}), statement)
        self.assertEqual(revised_text(text, 1, {3, 4}, {3}), text)
        self.assertIsNone(revised_text(text + " " + tip, 3, {3, 4}, {3}))
        self.assertIsNone(revised_text(statement, 2, {3, 4}, {3}))
        self.assertIsNone(revised_text(text, 3, {3, 4}, {3}))


class SubmissionSnapshotTests(TestCase):
    def test_restore_without_overwriting_and_detect_changed_sources(self):
        with TemporaryDirectory() as folder, patch.object(catalog, "RESULTS_DIR", Path(folder)):
            src = Path(folder)/"NOP_BAI/02_THU_NGHIEM"
            content, records = {}, []
            for name, score, rank, _ in catalog.BASE_1105:
                key = name + "/predictions.json"
                payload = ('["'+name+'"]').encode()
                records.append((name, score, rank, sha256(payload).hexdigest()))
                content[key] = payload
                (src/key).parent.mkdir(parents=True)
                (src/key).write_bytes(payload)
            (src/"V6_V11_V9b.zip").write_bytes(archive(content))
            with patch.object(catalog, "BASE_1105", tuple(records)):
                catalog.snapshot_1105()
                catalog.snapshot_1105()
                with ZipFile(Path(folder)/catalog.SNAPSHOT_1105/"2026-12-19.zip") as bundle:
                    for path in catalog.files_1105():
                        self.assertEqual(bundle.read(path.parent.name+"/predictions.json"), path.read_bytes())
                self.assertEqual(len(list((src.parent/"01_TOT_NHAT").glob("*/*.json"))), 2)
                task3 = catalog.files_1105()[-1]
                task3.write_bytes(b"preserve")
                with self.assertRaises(ValueError):
                    catalog.snapshot_1105()
                self.assertEqual(task3.read_bytes(), b"preserve")
                (src/key).write_bytes(b"edited")
                with self.assertRaisesRegex(ValueError, "edited after packaging"):
                    catalog.snapshot_1105()
