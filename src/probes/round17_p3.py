"""Fresh P3 checks only for verified P1 and perfect V10 queries."""

from concurrent.futures import ThreadPoolExecutor
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
from random import Random
from src.probes.round17_multi import jobs, collect
from src.probes.round17 import OUT, FLAGS, SEEDS
from src.probes.task1_v10 import compile_driver, prefix
from src.probes.probe_cpp import sandbox
from src.models.joint_llm import PRIVATE
from src.paths import SAMPLE, RELEASE
from src.grading.refined import write
from src.quickcheck import require, read


def extra(kind, src):
    body = prefix(src) + "int t=stoi(argv[1]);"
    expected = []
    for seed in SEEDS:
        rng = Random(seed)
        for case in range(6):
            n = (1, 2, 5, 8, 11, 20)[case]
            body += "if(t==" + str(len(expected)) + "){Node *h=nullptr;"
            if kind == "list":
                born = [rng.randint(1200, 1810) for i in range(n)]
                ages = [rng.randint(20, 69) for i in range(n)]
                if case >= 2:
                    born[0] = -40
                if case >= 3:
                    born[-1] = -220
                ages[-1] = 81
                if case in (1, 3, 5):
                    ages[0] = 81
                for i in reversed(range(n)):
                    body += (
                        '{auto p=new Node();p->next=h;h=p;auto &v=h->general;v.name="' + chr(65 + i) + '";'
                    )
                    for field, year in [("born", born[i]), ("death", born[i] + ages[i])]:
                        body += (
                            f'v.{field}.day=v.{field}.month=1;v.{field}.year={abs(year)};v.{field}.era="'
                            + ("AD" if year > 0 else "BC")
                            + '";'
                        )
                    body += "}"
                body += "auto answer=prob3(h).name;"
                goal = chr(65 + ages.index(max(ages)))
            elif kind == "battle":
                years = rng.choices([1520, 1610, 1800, 1801, 1900], k=n)
                bounds = [
                    (years[0], years[0]),
                    (1400, 1910),
                    (1800, 1801),
                    (1911, 1919),
                    (1520, 1610),
                    (1610, 1900),
                ]
                lo, hi = bounds[case]
                for y in years:
                    body += f'{{auto p=new Node();p->next=h;h=p;p->battle.from_date="01-02-{y}";p->battle.to_date="05-06-{y}";}}'
                body += f'auto answer=prob3(h,"{lo}","{hi}");'
                goal = str(sum(lo <= y <= hi for y in years))
            else:
                raise ValueError(kind)
            body += 'cout<<"\\n@T "<<answer<<endl;return 0;}'
            expected.append("@T " + goal)
    return body + "return 1;}", expected


def run(src, goals, opt):
    with TemporaryDirectory(dir="/tmp") as tmp:
        folder = Path(tmp)
        if not compile_driver(folder, src, opt):
            return []
        result = []
        for i, expected in enumerate(goals):
            rc, out = sandbox(folder, ["./main", str(i)])
            result.append(not rc and [v for v in out.splitlines() if v.startswith("@T ")] == [expected])
            if rc:
                break
        return result


def confirm(job):
    _, tag, kind, src, _ = job
    if kind not in ("list", "battle"):
        return False
    a, b = collect(job)
    if a != b or not a["p1"] or a["p3"] != [True] * 6:
        return False
    body, goals = extra(kind, src)
    key = sha256((tag + body + repr(goals)).encode()).hexdigest()
    path = OUT / "p3" / (key + ".json")
    if not path.exists():
        write(path, dict(tag=key, modes=[run(body, goals, opt) for opt in FLAGS]))
    rec = read(path)
    require(rec["tag"] == key, "Wrong P3 check")
    return rec["modes"] == [[True] * 12] * 2


if __name__ == "__main__":
    require(not PRIVATE, "Public only")
    with ThreadPoolExecutor(max_workers=3) as pool:
        for root in (SAMPLE, RELEASE):
            print(root.name, Counter(pool.map(confirm, jobs(root))))
