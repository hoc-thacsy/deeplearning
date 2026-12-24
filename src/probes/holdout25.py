"""Length and tie-position challenge with same-output decoys. C++11 and UBSan in Bubblewrap."""

from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from random import Random
from string import ascii_lowercase

from src.probes.behaviour25 import OUT, fixtures, panel, oracle, test
from src.probes.ties24 import panel as previous, tie_prediction
from src.probes.task1_recheck import grading_inputs
from src.grading.refined import write
from src.models.joint_llm import PRIVATE
from src.paths import RELEASE
from src.quickcheck import read, require


def challenge():
    rng = Random(251225)
    seen = {x[0] for x in panel("name")} | {x[0] for x in previous()}
    cases = []

    def add(x, y):
        raw = x + " " + y + "\n"
        require(all(1 <= len(w) <= 10 and set(w) <= set(ascii_lowercase) for w in [x, y]), "Invalid name")
        if raw not in seen:
            seen.add(raw)
            cases.append((raw, oracle("name", (x, y))))

    def word(n):
        return "".join(rng.choices(ascii_lowercase, k=n))

    for n in range(1, 11):
        for m in range(1, 11):
            add(word(n), word(m))
            if n == 1:
                continue
            for c in ("a", "m", "z"):
                j = rng.randrange(1, n)
                head = word(1) + ("a" if c == "a" else "b") * (j - 1)
                add(head + c + word(n - j - 1), c + word(m - 1))
    for j in range(1, 10):
        add("x" + "a" * (j - 1) + "m" + "z" * (9 - j), "m" * 10)
        add("z" * 10, "z" * j)
    require(
        {tuple(map(len, t.split())) for t, _ in cases}
        == {(i, j) for i in range(1, 11) for j in range(1, 11)},
        "Missing length pair",
    )
    return cases


def controls():
    for k, split, kind, src, label in fixtures():
        if kind != "name" or label not in ("algorithm", "correct"):
            continue
        yield k, label, src
        if label == "algorithm":
            # None of the first panel cases has this length. On a longer run
            # these programs stop taking equal letters past a different position.
            var = int(k.split("_")[1])
            change = f"if(x.size()=={6+var}){{string t=x.substr(0,1);for(size_t i=1;i<x.size()&&x[i]<y[0];++i)t+=x[i];s=t+y[0];}}"
            yield k + "_decoy", "decoy", src.replace("cout<<s;", change + "cout<<s;")


def inspect(args):
    k, group, src = args
    cases = challenge()
    gold = [y for _, y in cases]
    alternate = [[tie_prediction(*t.split())] for t, _ in cases]
    if group == "decoy":
        orig = [(x[0], x[1]) for x in panel("name")]
        target = [[tie_prediction(*t.split())] for t, _ in orig]
        require(
            all(test(src, mode, orig) == target for mode in ("-O0", "-O2")), "Decoy fails initial cases"
        )
    a, b = [test(src, opt, cases) for opt in ("-O0", "-O2")]
    require(a and a == b, "Inconsistent challenge run")
    return k, dict(
        group=group,
        source=sha256(src.encode()).hexdigest(),
        n=len(a),
        wrong=sum(u != v for u, v in zip(a, gold, strict=True)),
        difference=sum(u != v for u, v in zip(a, alternate, strict=True)),
    )


def run():
    require(not PRIVATE, "Development only")
    work = list(controls())
    data = read(OUT / "behaviour.json")
    for k, e, src in grading_inputs(RELEASE):
        row = data.get(k, {})
        if row.get("kind") == "name" and row["decision"] == "algorithm":
            require(row["source"] == sha256(src.encode()).hexdigest(), "Stale source")
            work.append((k, "public", src))
    with ThreadPoolExecutor(5) as pool:
        proof = dict(pool.map(inspect, work))
    require(
        all(
            (v["difference"] == 0) == (v["group"] == "algorithm")
            for v in proof.values()
            if v["group"] != "public"
        ),
        "Control failed",
    )
    write(OUT / "challenge.json", proof)
    print([(p["group"], p["n"], p["wrong"], p["difference"]) for p in proof.values()])


if __name__ == "__main__":
    run()
