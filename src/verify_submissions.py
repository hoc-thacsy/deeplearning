"""Verify the historical replay, best per-task files and latest public submissions."""
import argparse
import json
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

from src.paths import LEVELS_FILE, RESULTS_DIR
from src.quickcheck import audit_levels, load, read, require, validate
from src.paths import RELEASE as PUBLIC
from src.submission_archive import EXPECTED, V6_PATH, V4_PATH, V4_SHA, V9_PATH, V9_SHA, digest


# The scores come from the user's public leaderboard. Hashes are local, before upload.
BASE_1105 = (
    ("Task1_V6", "0.9029", 2, "a7a72546be343c2739de4b696a0e03053978a0340d0faad00c048bf1410c6243"),
    ("Task2_V11", "0.3665", 1, "672d3fa415c752f0a452769c9e90e2b7eeaf45c009e01f3b77f6294c51178d3a"),
    ("Task3_V9b", "0.4634", 4, "ea9b5959106e5d3f22f8154b0db2671068ae5fcdae8d5826a01a4a2873a99ec1"),
)
SNAPSHOT_1105 = Path("NOP_BAI/03_DA_NOP/2026-12-19")


def files_1105():
    return [RESULTS_DIR / SNAPSHOT_1105 / f"{name}_{score}/predictions.json"
            for name, score, _, _ in BASE_1105]


def snapshot_1105():
    """Preserve user-confirmed bytes independently of experiments and their manifest."""
    from src.experiments.package_trials import archive, publish
    src = RESULTS_DIR / "NOP_BAI/02_THU_NGHIEM"
    dest = RESULTS_DIR / SNAPSHOT_1105
    files, manifest, best = {}, {}, {}
    with ZipFile(src / "V6_V11_V9b.zip") as original:
        for task, (name, score, rank, expected) in enumerate(BASE_1105, 1):
            filename = f"{name}/predictions.json"
            payload = (src / filename).read_bytes()
            require(original.read(filename) == payload and sha256(payload).hexdigest() == expected,
                    f"Trial was edited after packaging: {name}")
            target = f"{name}_{score}/predictions.json"
            files[target] = payload
            manifest[name] = dict(file=target, public_score=float(score), rank=rank, sha256=expected,
                                  rows=len(json.loads(payload)), source="user_report_and_leaderboard")
            if task in (1, 2):
                best[target] = payload
    files["manifest.json"] = (json.dumps(manifest, indent=2)+"\n").encode()
    files["2026-12-19.zip"] = archive(files)
    publish(dest, files)
    publish(RESULTS_DIR / "NOP_BAI/01_TOT_NHAT", best)


# A new snapshot never changes inputs used to reproduce a previous experiment.
BASE_1140 = (
    ("Task1_V8", "0.9090", 2, "c913034213ad7631e6e0a150a9a78b3ba7d0a302d141be5874a86a6af858376a"),
    BASE_1105[1],
    ("Task3_V12", "0.5099", 2, "7f3c24e7ef2f443a2f8ff1ccd7cbab1c7c506b6ca664a16983f84f3dbd09c5ee"),
)

def files_1140():
    return [RESULTS_DIR / "NOP_BAI/03_DA_NOP/2026-12-19_1140" / f"{name}_{score}/predictions.json"
            for name, score, _, _ in BASE_1140]


BASE_1201 = (
    ("Task1_V11", "0.9146", 2, "75464324e1047542cbf60c9155099ef940004816725bf3825c1108e8582bedec"),
    BASE_1105[1],
    ("Task3_V13", "0.5114", 2, "bf531176d2f1df462735a29f0881b83ced002a4758ea1c5ad20d5b6c11569291"),
)
SNAPSHOT_1201 = Path("NOP_BAI/03_DA_NOP/2026-12-19_1201")
BASE_1509 = (
    BASE_1201[0],
    BASE_1201[1],
    ("Task3_V15b", "0.5198", 2, "f2855ec37a9abd2ee7601c4ad003c5a937947a1847563f56a3ca4d3549706e85"),
)
SNAPSHOT_1509 = Path("NOP_BAI/03_DA_NOP/2026-12-19_1509")
BASE_2003 = (
    ("Task1_V15", "0.9180", 2, "1a077c1536b8f5f3478c2e7f7cad7465c1741b642d907ff861742074f86f5759"),
    *BASE_1509[1:],
)
SNAPSHOT_2003 = Path("NOP_BAI/03_DA_NOP/2026-12-19_2003")
BASE_2019 = (
    BASE_2003[0],
    ("Task2_V12", "0.3659", 1, "2c0a28cbc85d52cdf8f823f7f1f98b573290ccc49fa0f2f75b7af6d54f7ad4b1"),
    BASE_2003[2],
)
SNAPSHOT_2019 = Path("NOP_BAI/03_DA_NOP/2026-12-19_2019")
BASE_2021 = (
    BASE_2003[0],
    ("Task2_V13", "0.3718", 1, "e1bb446a533e11d9b45225a79c592a5380f0e43999f8be8741c4407b9c81ca62"),
    BASE_2003[2],
)
SNAPSHOT_2021 = Path("NOP_BAI/03_DA_NOP/2026-12-19_2021")
BASE_0700 = (
    *BASE_2021[:2],
    ("Task3_V16a", "0.5252", 1, "bebef59a37c90ab27c8e0ce553f251e55bb21e87b8da1b1864ae08cd0baca4da"),
)
SNAPSHOT_0700 = Path("NOP_BAI/03_DA_NOP/2026-12-20_0700")
CURRENT = (
    *BASE_2021[:2],
    ("Task3_V18b", "0.5282", 1, "d59855d5380f889b7e43955f6163b54e29197a7a9608b7482e0d56b21d96bb14"),
)
LATEST = (
    CURRENT[0],
    ("Task2_V15", "0.3695", 1, "78c05e4e3894fca27121670deb55818799b574ead43eb42352b61cb623b36a6f"),
    CURRENT[2],
)
LIVE = Path("NOP_BAI/03_DA_NOP/2026-12-20_1044")
SNAPSHOT = Path("NOP_BAI/03_DA_NOP/2026-12-20_best")
BEST = Path("NOP_BAI/01_TOT_NHAT")
BUNDLE = "V15_V13_V18b.zip"
SUBMISSION_TIMES = ("20:03", "20:21", "10:42")


def timestamp(name, time):
    day = "20" if name in ("Task3_V16a", "Task2_V15", "Task3_V18b") else "19"
    return f"2026-12-{day}T{time}:00+07:00"


def files_1201():
    return [RESULTS_DIR / SNAPSHOT_1201 / f"{name}_{score}/predictions.json" for name, score, _, _ in BASE_1201]


def current_files():
    return [RESULTS_DIR / BEST / f"{name}_{score}/predictions.json" for name, score, _, _ in CURRENT]


def files_0700():
    return [RESULTS_DIR / SNAPSHOT_0700 / f"{name}_{score}/predictions.json" for name, score, _, _ in BASE_0700]


def latest_files():
    return [RESULTS_DIR / LIVE / f"{name}_{score}/predictions.json" for name, score, _, _ in LATEST]


def task2_snapshot(entries, folder, bundle, times, micro):
    """Keep public scores separate from the pre-submission experiment report."""
    from src.experiments.package_trials import archive, publish
    src = RESULTS_DIR / "NOP_BAI/02_THU_NGHIEM"
    manifest, files = {}, {}
    for task, (name, score, rank, expected) in enumerate(entries, 1):
        key = name + "/predictions.json"
        payload = (src / key).read_bytes()
        require(sha256(payload).hexdigest() == expected, f"Invalid pre-submission file {name}")
        if name == "Task2_V15":
            from src.experiments.task2_v15 import check
            check(src / key)
        elif task == 2:
            report = read(RESULTS_DIR / "runs/experiments/task2_v12/report.json")
            require(report["trials"][name.split("_")[1]]["sha256"] == expected, "Wrong Task 2 artifact")
        elif name == "Task3_V16a":
            from src.experiments.task3_v16a import check
            check(src / key)
        elif name == "Task3_V18b":
            from src.experiments.task3_v18 import check
            check()
        else:
            previous = RESULTS_DIR / SNAPSHOT_2003 / f"{name}_{score}/predictions.json"
            require(previous.read_bytes() == payload, "Changed earlier submission")
        dest = f"{name}_{score}/predictions.json"
        files[dest] = payload
        time = times[task-1]
        manifest[name] = dict(file=dest, public_score=float(score), rank=rank, sha256=expected,
                              rows=len(json.loads(payload)), submitted_at=timestamp(name, time) if time else None)
        if folder == LIVE or name == "Task3_V18b":
            manifest[name].update(score_source="user_leaderboard", sha256_source="local_file",
                                  version_source="user_confirmation")
        if folder == LIVE:
            manifest[name]["observed_at"] = "2026-12-20T10:44:00+07:00"
        if name == "Task3_V16a":
            manifest[name].update(score_source="user_leaderboard", sha256_source="local_file",
                                  version_source="inferred_from_handoff_and_active_file")
        if task == 2:
            manifest[name].update(macro_f1=float(score), micro_f1=micro,
                                  score_source="user_leaderboard", sha256_source="local_file")
    files["manifest.json"] = (json.dumps(manifest, indent=2)+"\n").encode()
    # Compression can differ across zlib builds. Preserve the original ZIP
    # only after verifying every uncompressed member against the source.
    previous = RESULTS_DIR / folder / bundle
    if previous.exists():
        with ZipFile(previous) as saved:
            require(sorted(saved.namelist()) == sorted(files) and
                    all(saved.read(k) == v for k, v in files.items()), "Changed archive: " + bundle)
        files[bundle] = previous.read_bytes()
    else:
        files[bundle] = archive(files)
    publish(RESULTS_DIR / folder, files)
    return files


def snapshot():
    from src.experiments.package_trials import publish
    task2_snapshot(BASE_2019, SNAPSHOT_2019, "V15_V12_V15b.zip", ("20:03", "20:19", "15:09"), 0.4906)
    task2_snapshot(BASE_2021, SNAPSHOT_2021, "V15_V13_V15b.zip", ("20:03", "20:21", "15:09"), 0.4938)
    task2_snapshot(BASE_0700, SNAPSHOT_0700, "V15_V13_V16a.zip", ("20:03", "20:21", "07:00"), 0.4938)
    task2_snapshot(LATEST, LIVE, "V15_V15_V18b.zip", (None, "10:44", "10:42"), 0.4922)
    files = task2_snapshot(CURRENT, SNAPSHOT, BUNDLE, SUBMISSION_TIMES, 0.4938)
    best = RESULTS_DIR / BEST
    manifest_path = best / "manifest.json"
    new_manifest = files.pop("manifest.json")
    if manifest_path.exists() and manifest_path.read_bytes() != new_manifest:
        require(manifest_path.read_bytes() in [(RESULTS_DIR / d / "manifest.json").read_bytes()
                                               for d in (SNAPSHOT_2003, SNAPSHOT_2021, SNAPSHOT_0700)],
                "Refusing to replace an unrecognized manifest")
    publish(best, files)
    if not manifest_path.exists() or manifest_path.read_bytes() != new_manifest:
        temp = manifest_path.with_suffix(".tmp")
        with temp.open("xb") as stream:
            stream.write(new_manifest)
        temp.replace(manifest_path)


def check_bundle():
    """Check the Git checkout with just Python, even without the source dataset."""
    for path, (_, _, _, expected) in zip(files_1201(), BASE_1201, strict=True):
        require(digest(path)==expected, "12:01 history mismatch")
    for folder, entries in ((SNAPSHOT_1509, BASE_1509), (SNAPSHOT_2003, BASE_2003), (SNAPSHOT_2019, BASE_2019),
                            (SNAPSHOT_2021, BASE_2021), (SNAPSHOT_0700, BASE_0700)):
        for name, score, _, expected in entries:
            path = RESULTS_DIR / folder / f"{name}_{score}/predictions.json"
            require(digest(path) == expected, f"History mismatch in {folder}")
    live = read(RESULTS_DIR / LIVE / "manifest.json")
    with ZipFile(RESULTS_DIR / LIVE / "V15_V15_V18b.zip") as z:
        require(z.read("manifest.json") == (RESULTS_DIR / LIVE / "manifest.json").read_bytes(), "Live manifest")
        for path, (name, score, rank, expected) in zip(latest_files(), LATEST, strict=True):
            entry = live[name]
            require(entry["public_score"] == float(score) and entry["rank"] == rank and
                    entry["sha256"] == expected == digest(path) and z.read(entry["file"]) == path.read_bytes(),
                    "Wrong latest result " + name)
    paths = current_files()
    ids = None
    best = RESULTS_DIR / BEST
    saved = RESULTS_DIR / SNAPSHOT
    manifest = read(best / "manifest.json")
    require(set(manifest) == {x[0] for x in CURRENT}, "Unexpected manifest entries")
    for filename in ("manifest.json", BUNDLE):
        require(digest(best / filename) == digest(saved / filename), "Snapshot mismatch")
    with ZipFile(best / BUNDLE) as z:
        keys = ["manifest.json", *(p.relative_to(best).as_posix() for p in paths)]
        require(sorted(z.namelist()) == sorted(keys), "Wrong ZIP members")
        require(z.read("manifest.json") == (best / "manifest.json").read_bytes(), "Wrong manifest")
        for path, (name, score, rank, expected) in zip(paths, CURRENT, strict=True):
            key = path.relative_to(best).as_posix()
            entry = manifest[name]
            require(entry["submitted_at"] == timestamp(name, SUBMISSION_TIMES[paths.index(path)]),
                    f"Wrong submission time for {name}")
            require(entry["file"] == key and entry["rank"] == rank and
                    entry["public_score"] == float(score) and entry["sha256"] == expected,
                    f"Wrong public metadata {name}")
            require(digest(path) == digest(saved / key) == expected and z.read(key) == path.read_bytes(),
                    f"Damaged result {name}")
            rows = read(path)
            keys_in_file = {r["sample_id"] for r in rows}
            require(len(rows) == len(keys_in_file) == entry["rows"] == 328, "Wrong row count")
            require(ids is None or ids == keys_in_file, "Task IDs disagree")
            ids = keys_in_file


def current_catalog():
    for i, (path, (name, score, rank, expected)) in enumerate(zip(current_files(), CURRENT), 1):
        yield i, path, expected, f"{name} public {score} historical rank {rank}"


def catalog():
    yield 1, RESULTS_DIR / V4_PATH, V4_SHA, "V4 public 0.8991"
    yield 2, RESULTS_DIR / V9_PATH, V9_SHA, "V9 public 0.3631"
    yield 3, RESULTS_DIR / V6_PATH, EXPECTED[2], "V6 public 0.4802"


def restore_v6():
    source = RESULTS_DIR / "runs/reproduced/task3/predictions.json"
    data = source.read_bytes()
    require(sha256(data).hexdigest() == EXPECTED[2], "Task 3 reconstruction mismatch")
    dest = RESULTS_DIR / V6_PATH
    dest.parent.mkdir(parents=True,exist_ok=True)
    if not dest.exists():
        with dest.open("xb") as stream:
            stream.write(data)
    require(digest(dest)==EXPECTED[2],"Existing V6 differs from verified file")


def verify(task=None, file=None, *, current=False):
    files = list(current_catalog() if current else catalog())
    if file is not None:
        supplied = digest(file)
        files = [row for row in files if row[0] == task and row[2] == supplied]
        require(len(files) == 1, "STOP: wrong task, archived, unknown or changed file")
    if current:
        check_bundle()
        if not PUBLIC.exists() and not LEVELS_FILE.exists():
            for number, path, expected, status in files:
                print("OK", path.parent.name, status, expected[:12])
            print("Verified ZIP, IDs and original file hashes offline. Source dataset absent.")
            return
    _, limits, space, tables, codes = load(PUBLIC)
    require(len(codes) == 328, "Unexpected public dataset")
    for number, path, expected, status in files:
        candidate = file or path
        require(digest(candidate) == expected, f"STOP: file changed {candidate}")
        validate(read(candidate), set(codes), number, limits, space["taxonomy_error"])
        if number == 3 and LEVELS_FILE.exists():
            audit_levels(read(LEVELS_FILE), tables[2], space["feedback_level"])
        elif number == 3:
            require(all(r["input"].get("target_feedback_level") for r in tables[2].values()), "Missing level")
            print("Checked embedded levels only. Separate request file unavailable.")
        print("OK", path.parent.name, status, expected[:12])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", type=int, choices=[1, 2, 3])
    parser.add_argument("--file", type=Path)
    parser.add_argument("--restore-v6", action="store_true")
    parser.add_argument("--current", action="store_true", help="Verify the best per-task files")
    parser.add_argument("--snapshot", action="store_true", help="Archive the scored submissions")
    args = parser.parse_args()
    if (args.current or args.snapshot) and args.restore_v6:
        parser.error("Restore V6 separately from the current releases")
    if args.snapshot and args.file:
        parser.error("Snapshot always checks all three submissions")
    if (args.file is None) != (args.task is None):
        parser.error("Use --task and --file together")
    try:
        if args.restore_v6:
            restore_v6()
        if args.snapshot:
            snapshot()
        verify(args.task, args.file, current=args.current or args.snapshot)
    except (OSError, ValueError) as error:
        raise SystemExit(str(error))
