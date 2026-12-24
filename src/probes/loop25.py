"""Repeat focused loop interventions on unseen valid input strings."""

from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from src.experiments.research24 import outputs, FOCUS, ORDER, tags
from src.probes.behaviour25 import OUT, panel, test
from src.probes.holdout25 import challenge
from src.probes.loop24 import mutations
from src.probes.synthetic_data_generator import LOOP
from src.probes.task1_recheck import grading_inputs
from src.models.joint_llm import PRIVATE, KINDS
from src.paths import RELEASE
from src.grading.refined import write
from src.quickcheck import require


def inspect(job):
    k, s = job
    inputs = [(x[0], x[1]) for x in panel("name")] + challenge()
    a, b = [test(s, opt, inputs) for opt in ("-O0", "-O2")]
    require(a and a == b, "Unstable original")
    errors = sum(u != y for u, (_, y) in zip(a, inputs, strict=True))
    passing = []
    for key, edited in mutations(s):
        if all(test(edited, opt, inputs, True) for opt in ("-O0", "-O2")):
            passing.append(key)
    return k, dict(source=sha256(s.encode()).hexdigest(), n=len(a), errors=errors, passing=passing)


def run():
    require(not PRIVATE, "Public only")
    order, focus = outputs(ORDER), outputs(FOCUS)
    work = [
        (k, s)
        for k, e, s in grading_inputs(RELEASE)
        if KINDS[e["exam_id"]] == "name" and LOOP in (tags(focus[k]) - tags(order[k]))
    ]
    require(len(work) == 3, "Unexpected cohort")
    with ThreadPoolExecutor(3) as pool:
        proofs = dict(pool.map(inspect, work))
    write(OUT / "loops.json", proofs)
    print([(v["n"], v["errors"], v["passing"]) for v in proofs.values()])


if __name__ == "__main__":
    run()
