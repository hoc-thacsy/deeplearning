"""Check the best confirmed files or identify a single file by task and full SHA-256."""
import argparse
from pathlib import Path

from quickcheck import audit_levels, load, read, require, validate
from refined import PUBLIC
from submission_archive import ROOT, digest, entries


def catalog():
    for row in entries():
        if row["group"] == "BEST":
            path = ROOT / row["current"]
            yield int(path.parent.name[4]), path, row["sha256"], row["public_score"]


def verify(task=None, file=None):
    files = list(catalog())
    require(sorted(t for t, _, _, _ in files) == [1, 2, 3]
            and len({h for _, _, h, _ in files}) == len(files), "Incomplete catalog")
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
    args = parser.parse_args()
    if (args.file is None) != (args.task is None):
        parser.error("Use --task and --file together")
    try:
        verify(args.task, args.file)
    except (OSError, ValueError) as error:
        raise SystemExit(str(error))
