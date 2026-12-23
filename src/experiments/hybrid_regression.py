"""Audit two historical public score changes. Only aggregate metrics, never training data."""
from fractions import Fraction
from src.paths import RESULTS_DIR
from src.quickcheck import read, require, validate
from src.replay_hybrid import LATEST, LATEST_SCORE, MANIFEST, SCORED, scored_file
from src.submission_archive import digest
from src.verify_submissions import current_files, CURRENT

ARCHIVE = MANIFEST.parent.parent / "2026-12-23_GIAM_DIEM/manifest.json"
NAMES_TRIAL = {2: "Task2_Hybrid2", 3: "Task3_Hybrid3"}


def result(task, path):
    info = read(ARCHIVE)[NAMES_TRIAL[task]]
    base = scored_file(2) if task == 2 else LATEST
    require(digest(path) == info["sha256"] == digest(RESULTS_DIR / info["file"]), "Trial hash mismatch")
    require(base == RESULTS_DIR / info["restore"] and digest(base) == info["base_sha256"], "Bad restore")
    require(info["base_score"] == (float(SCORED[2][0]) if task == 2 else LATEST_SCORE)
            and info["status"] == "regression_do_not_submit" and info["public_score"] < info["base_score"],
            "Unexpected status")
    return info


def compatible_counts(macro, micro):
    """Possible correct removals in the last step, with four-place rounding.

    Inputs are displayed scores in units of 0.0001. Assumes 328 rows, ten equally
    weighted binary labels and a common reference for V13, Hybrid and Hybrid 2.
    """
    micro_ok = set()
    for gold in range(3281):
        den = gold + 359
        tp = round(micro[1] * den / 20000)
        if tp > min(gold, 359) or abs(40000*tp - 2*micro[1]*den) > den:
            continue
        for removed in range(13):
            if tp + removed <= min(gold, 371) and abs(
                    40000*(tp+removed) - 2*micro[0]*(den+12)) <= den+12:
                micro_ok.add(removed)
    possible = set()
    for total in micro_ok:
        for earlier in range(3):
            last = total - earlier
            if not 0 <= last <= 10:
                continue
            for gold in range(total, 329):
                for tp in range(min(gold-total, 17)+1):
                    # The other nine labels contribute a common offset to all three scores.
                    residual = [Fraction(value,10000) - Fraction(2*(tp+extra),10*(gold+pred))
                                for value,extra,pred in zip(macro,(total,last,0),(29,27,17))]
                    if max(residual)-min(residual) <= Fraction(1,10000):
                        possible.add(last)
                        break
                if last in possible:
                    break
    return possible


def check():
    from src.probes.synthetic_data_generator import NAMES
    archive = read(ARCHIVE)
    ids = {r["sample_id"] for r in read(current_files()[0])}
    require(len(ids)==328 and digest(current_files()[1])==CURRENT[1][-1], "Unexpected base")
    for task, name in NAMES_TRIAL.items():
        path = RESULTS_DIR / archive[name]["file"]
        item = result(task, path)
        old, new = [validate(read(p), ids, task, {}, NAMES) for p in (RESULTS_DIR/item["restore"],path)]
        changed = [k for k in ids if old[k]!=new[k]]
        require(len(changed) == item["changed"] == (10 if task==2 else 4), "Unexpected trial size")
        if task == 2:
            v13 = validate(read(current_files()[1]),ids,2,{},NAMES)
            def labels(table):
                return {(k,tag) for k,row in table.items() for tag in row["taxonomy_error"]}
            a,b,c = map(labels,(v13,old,new))
            require(c < b < a and [len(s) for s in (a,b,c)] == [371,369,359]
                    and [sum(tag==NAMES[7] for _,tag in s) for s in (a,b,c)] == [29,27,17]
                    and all(tag==NAMES[7] for _,tag in a-c), "Metric assumptions invalid")
        else:
            require(all(set(old[k]["taxonomy_error"]) | {NAMES[8]} == set(new[k]["taxonomy_error"])
                        and NAMES[8] not in old[k]["taxonomy_error"]
                        and new[k]["feedback"].startswith(old[k]["feedback"])
                        and new[k]["feedback"] != old[k]["feedback"] for k in changed), "Unexpected feedback")
        print(name, item["public_score"], "Historical regression. Baseline", item["restore"])


if __name__ == "__main__":
    check()
    print("Compatible correct removals under standard F1 assumptions",
          compatible_counts((3718,3727,3676), (4938,4968)))
