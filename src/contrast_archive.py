"""Verify the two scored Contrast submissions without the course data or run caches."""
from src.paths import RESULTS_DIR
from src.probes.synthetic_data_generator import NAMES, ALGO
from src.quickcheck import read, require, validate
from src.replay_hybrid import LATEST, LATEST_SHA, SCORED, scored_file
from src.submission_archive import digest

MANIFEST = RESULTS_DIR/"NOP_BAI/03_DA_NOP/2026-12-23_Contrast/manifest.json"
HASHES = {
    2: "f9384a26fad36eae3384c4c4737bc9185218f7e4b907dfc431d5abe945839dd7",
    3: "d81f27a3fdb1ebf7d35a3d18846cdebb5b17d418f1ef36de7a1e94d48feaf165",
}


def scored_result(task, path):
    info = read(MANIFEST)[f"Task{task}_Contrast"]
    require(digest(path) == HASHES[task] == info["sha256"], "Contrast checksum mismatch")
    return info


def check():
    records = read(MANIFEST)
    ids = {r["sample_id"] for r in read(scored_file(2))}
    require(len(ids)==328, "Expected 328 IDs")
    for task, base, sha in [(2, scored_file(2), SCORED[2][1]), (3, LATEST, LATEST_SHA)]:
        path = RESULTS_DIR/records[f"Task{task}_Contrast"]["file"]
        info = scored_result(task, path)
        require(digest(base)==info["base_sha256"]==sha, "Contrast baseline mismatch")
        old, new = (validate(read(p), ids, task, {}, NAMES) for p in (base, path))
        changed = [k for k in ids if old[k]!=new[k]]
        require(len(changed)==info["changed"]==task, "Unexpected Contrast edits")
        if task==2:
            require(all(new[k]["taxonomy_error"]==old[k]["taxonomy_error"]+[NAMES[ALGO-1]]
                        for k in changed), "Expected only algorithm additions")
        else:
            require(all(new[k]["taxonomy_error"]==old[k]["taxonomy_error"] for k in ids),
                    "Expected feedback edits only")
        print(f"Task {task} Contrast | {info['public_score']:.4f} | "
              f"{info['rank']}/{info['participants']} | {info['sha256'][:12]}", path)


if __name__ == "__main__":
    check()
