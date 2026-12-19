"""Archive computed results for a private checkout. No student programs or local environment."""
import argparse
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from src.paths import RESULTS_DIR
from src.quickcheck import require
from src.submission_archive import digest
from src.verify_submissions import check_bundle

CACHE = "portable/experiments.zip"
INDEX = "portable/index.json"
ROOTS = {"experiments", "rl", "refined", "task13", "task2_v2", "v5", "v9", "v10"}


def allowed(rel):
    """Restrict both export and restore to the public run cache."""
    if not rel.parts or any(p in {"..", "private", "submissions", "data_files", "ollama"}
                            or p.startswith(".") or ":" in p or "\\" in p for p in rel.parts):
        return False
    if rel == PurePosixPath("evidence_inputs.sha256"):
        return True
    if rel.parts[0] not in ROOTS:
        return False
    if rel.suffix == ".cpp":
        return rel.parent.as_posix() in {"v5/synthetic/programs",
                                         "experiments/gcc11/v5/synthetic/programs"}
    if rel.name == "evidence_inputs.sha256":
        return rel.parent.as_posix() == "experiments/gcc11"
    return rel.suffix in {".json", ".md"}


def submissions(root):
    base = root / "NOP_BAI"
    return {p.relative_to(root).as_posix(): digest(p) for p in sorted(base.rglob("*"))
            if p.is_file() and p.suffix in {".json", ".zip"}}


def build(root):
    run = root / "runs"
    target = root / CACHE
    target.parent.mkdir(parents=True, exist_ok=True)
    entries = []
    for p in sorted(run.rglob("*")):
        rel = p.relative_to(run)
        if p.is_file() and allowed(rel):
            require(p.resolve() == p.absolute(), "Linked cache entries cannot be exported")
            entries.append((p, rel.as_posix()))
    require(entries and not target.exists() and not (root/INDEX).exists(), "Use a new archive location")
    with ZipFile(target, "x") as z:
        for p, name in entries:
            content = p.read_bytes()
            if p.suffix == ".json":
                json.loads(content)
                require(b"#include" not in content and b"int main(" not in content,
                        f"Check for embedded source in {name}")
            z.writestr(ZipInfo(name, (2026, 12, 19, 0, 0, 0)), content, compress_type=ZIP_DEFLATED)
    index = dict(archive_sha256=digest(target), count=len(entries), files=submissions(root))
    with (root / INDEX).open("x", encoding="utf8", newline="\n") as f:
        json.dump(index, f, indent=2, sort_keys=True)
        f.write("\n")


def check_or_restore(root, restore=False):
    index = json.loads((root / INDEX).read_text(encoding="utf8"))
    for key, expected in index["files"].items():
        require(key.startswith("NOP_BAI/") and ".." not in key and "\\" not in key, "Invalid release")
        require(digest(root/key) == expected, f"Modified release {key}")
    require(digest(root / CACHE) == index["archive_sha256"], "Archive checksum mismatch")
    run = root / "runs"
    require(not run.is_symlink(), "Unexpected symlink")
    pending = []
    with ZipFile(root / CACHE) as z:
        seen = set()
        for entry in z.infolist():
            name = entry.filename
            path = PurePosixPath(name)
            require(allowed(path) and name == path.as_posix() and name.casefold() not in seen,
                    "Invalid cache path")
            seen.add(name.casefold())
            target = run / name
            payload = z.read(entry)
            if restore:
                require(target.resolve() == target.absolute(), "Linked destination")
                if target.exists():
                    require(target.read_bytes() == payload, f"Refusing to overwrite {name}")
                else:
                    pending.append((target, entry))
        require(len(seen) == index["count"], "Missing cache entries")
        # Check the entire archive and all collisions before creating any files.
        for target, entry in pending:
            target.parent.mkdir(exist_ok=True, parents=True)
            with target.open("xb") as f:
                f.write(z.read(entry))
    return len(index["files"]), len(seen), len(pending)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "restore", "build"), default="check", nargs="?")
    args = parser.parse_args()
    check_bundle()
    if args.action == "build":
        build(RESULTS_DIR)
    releases, count, restored = check_or_restore(RESULTS_DIR, args.action == "restore")
    print(f"OK {releases} release files, {count} archived entries, {restored} restored")
