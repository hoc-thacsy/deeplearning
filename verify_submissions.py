"""Verify only the three highest-scoring confirmed public releases."""
import argparse
from pathlib import Path

from quickcheck import audit_levels, load, read, require, validate
from refined import PUBLIC
from submission_archive import BEST, EXPECTED, ROOT, V4_PATH, V4_SHA, V9_PATH, V9_SHA, digest

V6_PATH = Path(BEST) / "Task3_V6_0.4802/predictions.json"


def catalog():
    yield 1, ROOT / V4_PATH, V4_SHA, "V4 public 0.8991"
    yield 2, ROOT / V9_PATH, V9_SHA, "V9 public 0.3631"
    yield 3, ROOT / V6_PATH, EXPECTED[2], "V6 public 0.4802"


def restore_v6():
    source = ROOT / "runs/reproduced/task3/predictions.json"
    data = source.read_bytes()
    from hashlib import sha256
    require(sha256(data).hexdigest() == EXPECTED[2], "Task 3 reconstruction mismatch")
    dest = ROOT / V6_PATH
    dest.parent.mkdir(parents=True,exist_ok=True)
    if not dest.exists():
        with dest.open("xb") as stream:
            stream.write(data)
    require(digest(dest)==EXPECTED[2],"Existing V6 differs from verified file")


def verify(task=None, file=None):
    files = list(catalog())
    if file is not None:
        current = digest(file)
        files = [row for row in files if row[0] == task and row[2] == current]
        require(len(files) == 1, "STOP: wrong task, archived, unknown or changed file")
    _, limits, space, tables, codes = load(PUBLIC)
    require(len(codes) == 328, "Unexpected public dataset")
    for number, path, expected, status in files:
        candidate = file or path
        require(digest(candidate) == expected, f"STOP: file changed {candidate}")
        validate(read(candidate), set(codes), number, limits, space["taxonomy_error"])
        if number == 3:
            audit_levels(read(ROOT / "t3-feedback/task3_requested_levels.json"), tables[2], space["feedback_level"])
        print("OK", path.parent.name, status, expected[:12])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", type=int, choices=[1, 2, 3])
    parser.add_argument("--file", type=Path)
    parser.add_argument("--restore-v6", action="store_true")
    args = parser.parse_args()
    if (args.file is None) != (args.task is None):
        parser.error("Use --task and --file together")
    try:
        if args.restore_v6:
            restore_v6()
        verify(args.task, args.file)
    except (OSError, ValueError) as error:
        raise SystemExit(str(error))
