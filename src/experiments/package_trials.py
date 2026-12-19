"""Validate the three trial releases and save a distinct, immutable local bundle."""
from hashlib import sha256
from io import BytesIO
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import json

from src.grading.evidence import features
from src.grading.feedback_audit import audit
from src.grading.guided_feedback import leakage
from src.paths import LEVELS_FILE, RELEASE, RESULTS_DIR, RUNS, SAMPLE
from src.quickcheck import audit_levels, grading, load, read, require, validate
from src.reproduce_best import feedback_level
from src.submission_archive import digest

EXPERIMENTS = RUNS / "experiments"
STABLE = EXPERIMENTS / "stability"
DEST = RESULTS_DIR / "NOP_BAI/02_THU_NGHIEM"
BUNDLE = "V6_V11_V9b.zip"
RELEASES = ("Task1_V6", "Task2_V11", "Task3_V9b")


def verified_outputs():
    _, limits, space, tables, files = load(RELEASE)
    require(len(files) == 328, "Wrong public release")
    names = space["taxonomy_error"]
    audit_levels(read(LEVELS_FILE), tables[2], space["feedback_level"])
    reference = read(STABLE / "report.json")
    bundle, manifest = {}, {}
    for task, name in enumerate(RELEASES, 1):
        stable = STABLE / f"task{task}/predictions.json"
        root = EXPERIMENTS / name.lower()
        path = root / "predictions.json"
        report = read(root / "report.json")
        summary = report["public"] if task < 3 else report
        expected = summary["v6_sha256"] if task == 1 else summary["sha256"]
        base_sha = summary["v5_sha256"] if task == 1 else report["baseline_sha256"]
        require(base_sha == reference[f"task{task}"]["sha256"] == digest(stable), "Wrong baseline")
        payload = path.read_bytes()
        require(sha256(payload).hexdigest() == expected and len(payload)<200_000_000, "Trial mismatch")
        old = validate(read(stable), set(files), task, limits, names)
        new = validate(json.loads(payload), set(files), task, limits, names)
        changed = {k for k in files if old[k] != new[k]}
        require(len(changed) == summary["changed"] and changed, "Wrong change count")
        if task == 1:
            for k, src in files.items():
                probe = read(EXPERIMENTS/"gcc11/rl/tests"/(k+".json"))
                if features(src, probe, None)["blocked"]:
                    require(new[k] == old[k] and new[k]["total_score"]<=1, "Changed a blocked task")
            gold = {r["sample_id"]:r["output"]["total_score"] for r in
                    read(SAMPLE/"task1_grading.json")["samples"]}
            sample = validate(read(root/"sample.json"), set(gold), 1, limits, names)
            scores = grading(list(gold.values()), [sample[k]["total_score"] for k in gold])
            require(all(report["sample"]["v6"]["all"][m] == x for m,x in scores.items()), "Sample mismatch")
        elif task == 2:
            for label in ("gcc11_cache", "gcc15_cache"):
                branch = report[label]
                require(all(branch["controls"].values()), "Control failure")
                for split in ("sample","synthetic"):
                    scores = branch[split]["scores"]
                    require(scores["v11"]["macro"] >= scores["v10"]["macro"], "Macro-F1 regression")
        else:
            for k, row in new.items():
                level = feedback_level(tables[2][k]["input"]["target_feedback_level"], space)
                require(row["taxonomy_error"] == old[k]["taxonomy_error"], "Label change")
                require(k not in changed or level in (2,3), "Changed Level 1")
                tags = [names.index(t)+1 for t in row["taxonomy_error"]]
                require(not leakage(row["feedback"], level) and not audit(row["feedback"], level, tags),
                        "Invalid feedback")
        filename = f"{name}/predictions.json"
        bundle[filename] = payload
        manifest[name] = dict(file=filename, rows=len(new), changed=len(changed), sha256=expected,
                              baseline_sha256=base_sha, public_score=None)
    return bundle, manifest


def archive(files):
    stream = BytesIO()
    with ZipFile(stream, "w") as z:
        for name, data in sorted(files.items()):
            z.writestr(ZipInfo(name, (2026,12,19,0,0,0)), data, compress_type=ZIP_DEFLATED)
    with ZipFile(stream) as z:
        require(set(z.namelist()) == set(files) and all(z.read(k)==v for k,v in files.items()),
                "ZIP check failed")
    return stream.getvalue()


def publish(folder, files):
    for path, content in files.items():
        dest = folder / path
        require(not dest.exists() or dest.read_bytes()==content, f"Different file already at {dest}")
    for path, content in files.items():
        dest = folder / path
        dest.parent.mkdir(parents=True,exist_ok=True)
        if not dest.exists():
            with dest.open("xb") as f:
                f.write(content)
        require(dest.read_bytes() == content, "Output mismatch")


def main():
    files, manifest = verified_outputs()
    files["manifest.json"] = (json.dumps(manifest, indent=2)+"\n").encode()
    files[BUNDLE] = archive(files)
    publish(DEST, files)
    for name, item in manifest.items():
        print(name, item["rows"], item["changed"], item["sha256"][:12])
    print(DEST/BUNDLE, digest(DEST/BUNDLE))


if __name__ == "__main__":
    main()
