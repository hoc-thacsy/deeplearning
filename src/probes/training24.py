"""Build new training rows without writing to the old simulation or the test sets."""

from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256

from src.grading.refined import write
from src.probes.paired24 import OUT as PAIRED, jobs
from src.probes.synthetic_data_generator import evidence
from src.quickcheck import read, require

OUT = PAIRED.with_name("additional.json")


def extract(job):
    key, kind, src, parent, label, split = job
    require(split == "control" and parent and label in {"algorithm", "boundary", "other"}, "Control only")
    return key, dict(
        source=sha256(src.encode()).hexdigest(),
        kind=kind,
        parent=parent,
        label=label,
        evidence=evidence(dict(kind=kind, code=src)),
    )


def run():
    data = read(PAIRED)
    controls = [r for r in jobs() if r[-1] == "control" and r[-2] != "clean"]
    with ThreadPoolExecutor(4) as pool:
        result = dict(pool.map(extract, controls))
    require(len(result) == 45, "Missing augmented example")
    for key, row in result.items():
        require(
            row["source"] == data[key]["source"]
            and data[key]["valid"]
            and row["evidence"]["probe"]["compile"],
            "Invalid training row",
        )
    write(OUT, result)
    print("Verified", len(result), "additional simulations")


if __name__ == "__main__":
    run()
