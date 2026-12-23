"""23 December public snapshot. Read-only audit of scored files and proposed changes."""
from collections import Counter

from src.experiments.score_ceiling import ceiling
from src.paths import RESULTS_DIR
from src.quickcheck import read, require
from src.submission_archive import digest
from src.verify_submissions import check_bundle, current_files, latest_files

# Competitors already ahead of us, grouped by overall position, excluding our entry.
# On a move up to rank k, every competitor previously at or below k shifts down.
PODIUM = ((2, 1, 2), (3, 2, 1), (1, 3, 3))
ABOVE = ((9379, 9344, 9314, 9188), (4040, 3906, 3812, 3711), (5998, 5892, 5678))
LIVE = (9180, 3695, 5221)
BEST = (9180, 3718, 5282)
ROOT = RESULTS_DIR / "NOP_BAI"


def scenario(scores):
    require(len(scores) == 3 and all(x >= y for x, y in zip(scores, LIVE)), "Upward moves only")
    require(not any(s in ladder for s, ladder in zip(scores, ABOVE)), "Unknown tie policy")
    ranks = tuple(1 + sum(t > s for t in ladder) for s, ladder in zip(scores, ABOVE))
    rivals = [sum(old + (new <= old) for old, new in zip(row, ranks)) for row in PODIUM]
    better = sum(total < sum(ranks) for total in rivals)
    same = rivals.count(sum(ranks))
    return ranks, (1 + better, 1 + better + same)


def load_rows(file, ids=None):
    records = read(file)
    rows = {x["sample_id"]: x["output"] for x in records}
    require(len(rows) == len(records) == 328 and (ids is None or rows.keys() == ids), "Bad IDs")
    return rows


def deltas(left, right):
    require(left.keys() == right.keys(), "Mismatched IDs")
    added, removed = Counter(), Counter()
    scores = Counter()
    for k, a in left.items():
        b = right[k]
        if "total_score" in a and a != b:
            scores[a["total_score"], b["total_score"]] += 1
        x, y = (set(row.get("taxonomy_error", ())) for row in (a, b))
        added.update(y - x)
        removed.update(x - y)
    return dict(changed=sum(left[k] != right[k] for k in left), scores=dict(scores),
                added=dict(added), removed=dict(removed),
                text=sum(left[k].get("feedback") != right[k].get("feedback") for k in left))


def one_point_bound(before, qwk, mae, lower_reference):
    """QWK bound if one prediction drops 10 to 9 and its target is >= lower_reference."""
    n = len(before)
    mu = sum(before) / n
    spread = sum((x - mu)**2 for x in before)
    a = mae + .00005
    # D = spread + sum((y-mu)^2), bounded by |y-x| and 0 <= x,y <= 10.
    denominator = 2 * spread - 2 * max(mu, 10 - mu) * n * a - 19
    shift_hi = 2 * (mu + a) - 19
    require(denominator > 0 and shift_hi < 0 and 10 in before, "Unsupported bound")
    q_hi = qwk + .00005
    gain = 19 - 2 * lower_reference + (1 - q_hi) * shift_hi
    return q_hi + max(0, gain) / denominator


def audit():
    check_bundle()
    folder = ROOT / "03_DA_NOP/2026-12-20_Task3_V19"
    item = read(folder / "manifest.json")["Task3_V19"]
    v19 = folder / item["file"]
    require(digest(v19) == item["sha256"] and item["public_score"] == 0.5221, "Unexpected V19")
    best = [load_rows(p) for p in current_files()]
    ids = best[0].keys()
    live = [load_rows(p, ids) for p in (*latest_files()[:2], v19)]
    for i, (base, scored, version) in enumerate(zip(best, live, ("V18", "V16", "V20")), 1):
        folder = ROOT / f"02_THU_NGHIEM/Task{i}_{version}"
        path = folder / "predictions.json"
        manifest = read(folder / "manifest.json")
        require(manifest["sha256"] == digest(path) and
                manifest["base_sha256"] == digest(current_files()[i-1]), "Unexpected trial")
        trial = load_rows(path, ids)
        diff = deltas(base, trial)
        print(i, "best to live", deltas(base, scored), "best to", version, diff)
        if i == 1:
            values = [[t[k]["total_score"] for k in base] for t in (base, trial)]
            print("Standard QWK ceiling", ceiling(*values, 0.9180, 0.8323))
            require(diff["scores"] == {(10, 9): 1}, "Unexpected grade change")
            print("QWK ceiling if reference >= 6", one_point_bound(values[0], .9180, .8323, 6))
        if i == 2:
            require(len(diff["removed"]) == 1 and not diff["added"], "Expected one label")
            label, count = next(iter(diff["removed"].items()))
            p = sum(label in r["taxonomy_error"] for r in base.values())
            # Max F1 increase for m deletions is m/(2p-m), with p-m true positives
            # before and after and no false negatives. Other labels stay fixed.
            require(0 < count < p, "Invalid label counts")
            print("Macro upper bound (10 labels)", .37185 + count / (10 * (2*p-count)))
        if i == 3:
            print("Upper bound if mean of 328 independent [0,1] scores", .52825 + diff["changed"]/328)


def no_label_boundaries():
    """Optional Linux-only confirmation of the high-scoring, no-label stratum."""
    from concurrent.futures import ThreadPoolExecutor
    from src.paths import RELEASE
    from src.probes.paired_boundary import jobs, measure
    levels = {r["sample_id"]: int(r["input"]["target_feedback_level"][6])
              for r in read(RELEASE / "task3_feedback.json")["samples"]}
    saved = load_rows(current_files()[2])
    subset = [job for job in jobs() if job[0] in saved and not saved[job[0]]["taxonomy_error"]]
    print("By kind and level", Counter((kind, levels[k]) for k, kind, _ in subset))
    counts = Counter()
    with ThreadPoolExecutor(max_workers=4) as pool:
        for key, row in pool.map(measure, subset):
            modes = [set(v for items in run.values() for v in items) for run in row["runs"].values()]
            status = next((label for label in ("ok", "prompt") if modes == [{label}, {label}]), "other")
            counts[levels[key], status] += 1
    print("By level and both-mode result", counts)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--boundaries", action="store_true", help="Run student probes inside Bubblewrap")
    args = parser.parse_args()
    audit()
    if args.boundaries:
        no_label_boundaries()
    for scores in (LIVE, BEST, (9189, 3718, 5282), (9315, 3813, 5679),
                   (9345, 3813, 5679), (9380, 3813, 5282), (9345, 3907, 5893)):
        print(scores, scenario(scores))
