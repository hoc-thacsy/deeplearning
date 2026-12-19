from contextlib import redirect_stdout
from io import StringIO
from itertools import product
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from zipfile import ZipFile

from src import portable_results as backup
from src import verify_submissions as verify
from src.experiments.score_ceiling import ceiling
from src.quickcheck import grading


class PortableResultsTests(TestCase):
    def test_exclude_sources_and_unsafe_names(self):
        for name in ("../foo.json", "rl/../logs.json", "/tmp/rl/a.json", "rl/display.log",
                     "experiments/credentials.env", "private/labels.json", "experiments/private/pass.json",
                     "rl/submissions/main.cpp", "rl/submissions/x.json", "experiments/foo\\bar.json",
                     "ollama/models/a.json", "rl/a.cpp"):
            self.assertFalse(backup.allowed(PurePosixPath(name)),name)
        for name in ("v5/synthetic/programs/test.cpp","experiments/gcc11/v5/synthetic/programs/a.cpp",
                     "experiments/task1_v9/report.json", "evidence_inputs.sha256"):
            self.assertTrue(backup.allowed(PurePosixPath(name)),name)

    def test_restore_idempotent_and_preserve_conflicts(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            run = root/"runs/rl"
            run.mkdir(parents=True)
            a, b = run/"a.json", run/"b.json"
            a.write_bytes(b'["ok"]\r\n')
            b.write_bytes(b'[]')
            (run/"ignore.cpp").write_bytes(b'private')
            backup.build(root)
            with ZipFile(root/backup.CACHE) as z:
                self.assertEqual(z.namelist(),["rl/a.json","rl/b.json"])
            a.unlink()
            b.write_bytes(b'[1]')
            with self.assertRaisesRegex(ValueError,"overwrite"):
                backup.check_or_restore(root,True)
            self.assertFalse(a.exists())
            self.assertEqual(b.read_bytes(),b'[1]')
            b.unlink()
            self.assertEqual(backup.check_or_restore(root,True),(0,2,2))
            self.assertEqual(a.read_bytes(),b'["ok"]\r\n')
            self.assertEqual(backup.check_or_restore(root,True),(0,2,0))
            with (root/backup.CACHE).open('ab') as f:
                f.write(b'corrupt')
            with self.assertRaisesRegex(ValueError,'checksum'):
                backup.check_or_restore(root)

    def test_offline_current_snapshot(self):
        with TemporaryDirectory() as tmp, patch.object(verify, 'PUBLIC',Path(tmp)/"input"), \
                patch.object(verify,'LEVELS_FILE',Path(tmp)/'levels.json'),redirect_stdout(StringIO()):
            verify.verify(current=True)
            verify.verify(3,verify.current_files()[-1],current=True)
            with self.assertRaisesRegex(ValueError,"wrong task"):
                verify.verify(1,verify.current_files()[-1],current=True)


class CeilingTests(TestCase):
    def test_ceiling_dominates_observed_score(self):
        before=[0,1,4,6,9,10]
        for after in ([1,1,4,5,9,10],[0,2,6,5,8,10],[0,1,4,7,9,10],before):
            for deviations in product((-1,0,1),repeat=6):
                gold=[max(0,min(x+d,10)) for x,d in zip(before,deviations)]
                old=grading(gold,before)
                bound=ceiling(before,after,old['qwk'],old['mae'])
                self.assertLessEqual(grading(gold,after)['qwk'],bound+.000051)

    def test_alignment_and_range(self):
        with self.assertRaises(ValueError):
            ceiling([1,2],[3],.9,.3)
        with self.assertRaises(ValueError):
            ceiling([10],[11],.9,.3)
