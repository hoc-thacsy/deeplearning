"""Validate P2 insertion order and full tree shape, conditional on the V15 P1 gate."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from src.paths import RUNS
from src.probes.probe_cpp import sandbox
from src.probes.task1_recheck import jobs, MODES
from src.probes.task1_v10 import compile_driver, prefix
from src.quickcheck import read, require


def cases():
    # Signed year, month, day. In the final scenario birth dates are identical.
    for label, births in (
        ("singleton", [1800]),
        ("ordinary", [1850, 1770, 1820, 1810, 1910, 1880]),
        ("descending", [1901, 1900, 1899, 1898]),
        ("era", [-80, -130, 12, -4, 90, -90]),
    ):
        yield label, [((y, 1, 1), (y + 60, 1, 1)) for y in births]
    dates = [(7, 11), (7, 5), (2, 1), (12, 1), (7, 12)]
    yield "calendar", [((1820, m, d), (1890, 1, 1)) for m, d in dates]
    yield "death", [((1820, 1, 1), (1890, m, d)) for m, d in dates]


def shape(rows):
    """Stable partition after the first insertion. Dots preserve missing children."""
    def build(nodes):
        if not nodes:
            return "."
        (root, label), *tail = nodes
        return label + build([p for p in tail if p[0] < root]) + build([p for p in tail if p[0] > root])
    require(len(set(rows)) == len(rows), "Ambiguous tie")
    return build([(r, chr(65 + i)) for i, r in enumerate(rows)])


def driver(src):
    body = prefix(src) + 'int t=stoi(argv[1]); vector<General> a;'
    for j, (_, rows) in enumerate(cases()):
        body += f"if(t=={j}){{"
        for i, pair in enumerate(rows):
            body += '{General g{};g.name="' + chr(65 + i) + '";'
            for attr, (y, m, d) in zip(("born", "death"), pair, strict=True):
                body += (f'{{auto &v=g.{attr};v.year={abs(y)};v.month={m};v.day={d};'
                         f'v.era="{"AD" if y > 0 else "BC"}";}}')
            body += 'a.push_back(g);}'
        body += '}'
    return body + r'''
    vector<Node*> stack{prob2(a)};
    int left = 2*a.size()+1;
    cout << "\n@shape ";
    while(!stack.empty() && left-->0) {
        auto u=stack.back(); stack.pop_back();
        if(!u) { cout << "."; continue; }
        cout << u->general.name;
        stack.push_back(u->right);
        stack.push_back(u->left);
    }
    cout << endl;
    return stack.empty() ? 0 : 1;
    }'''


def exercise(job):
    key, _, src, _, group, p2 = job
    result = dict(group=group, legacy=p2, runs={})
    with TemporaryDirectory(dir="/tmp") as tmp:
        folder = Path(tmp)
        for mode in MODES:
            scores = result["runs"][mode] = {}
            if compile_driver(folder, driver(src), mode):
                for j, (name, rows) in enumerate(cases()):
                    rc, raw = sandbox(folder, ["./main", str(j)])
                    scores[name] = rc == 0 and "@shape " + shape(rows) in raw.splitlines()
    return key, result


if __name__ == "__main__":
    p1 = read(RUNS / "task1_recheck.json")
    work = [job for job in jobs() if job[1] == "tree" and job[4] in ("public_pass", "control")]
    require(all(p1[j[0]]["group"] == j[4] for j in work), "P1 status changed")
    with ThreadPoolExecutor(max_workers=4) as pool:
        result = dict(pool.map(exercise, work))
    require(len(result) == len(work), "Duplicate key")
    print(json.dumps(result, sort_keys=True))
