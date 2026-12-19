"""Check all CSV fields and independent P3 queries inside the existing sandbox."""
import csv
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

from src.experiments.task1_v6 import GCC11, STABLE
from src.grading.evidence import features
from src.grading.refined import write
from src.models.joint_llm import PRIVATE, csv_for
from src.paths import RELEASE, RUNS, SAMPLE
from src.probes.probe_cpp import sandbox
from src.probes.probe_task1_v4 import adapt_driver
from src.quickcheck import read, require

OUT = RUNS / "experiments/task1_v10"


def prefix(src):
    return ("#define main student_main\n" + src +
            "\n#undef main\n#include <iostream>\n#include <string>\nusing namespace std;\n"
            "int main(int argc,char** argv){")


def csv_driver(kind, src):
    body = prefix(src) + 'string path="records.csv";int n=stoi(argv[1]);'
    body += 'auto a=prob1(path);n=a.size();' if kind == "tree" else 'auto a=prob1(path,n);'
    body += 'cout<<"\\n@N "<<n<<endl;if(n<1||n>20)return 1;for(int i=0;i<n;i++){auto &r=a[i];'
    if kind == "battle":
        body += ('int count=r.total_famous_generals;cout<<"@V "<<r.name<<"|"<<r.location'
                 '<<"|"<<r.from_date<<"|"<<r.to_date;')
        items = "list_famous_generals"
    else:
        count = "r.known_battles.size()" if kind == "tree" else "r.total_known_battles"
        body += ('int count=' + count + ';cout<<"@V "<<r.name<<"|"<<r.nationality;'
                 'for(auto d:{r.born,r.death})cout<<"|"<<d.day<<"|"<<d.month<<"|"<<d.year<<"|"<<d.era;')
        items = "known_battles"
    return (body + 'if(count<0||count>100)return 2;for(int j=0;j<count;j++)cout<<"|"<<r.' +
            items + '[j];cout<<endl;}return 0;}')


def expected_record(kind, r):
    if kind == "battle":
        values = r[:4] + r[6].split(";")
    else:
        values = r[:2]
        for part in r[2:4]:
            date, era = part.split()
            values.extend(str(int(n)) for n in date.split("-"))
            values.append(era)
        values.extend(r[4].split("|"))
    return "@V " + "|".join(values)


def queries(kind, src):
    body = prefix(src) + 'int t=stoi(argv[1]);'
    if kind == "list":
        # Signed years describe BC and AD. Ties always keep the first record.
        scenarios = [[(1900, 1940)], [(1800, 1860), (1890, 1950)],
                     [(-100, -20), (1680, 1730)], [(1721, 1781), (-40, 35)],
                     [(1870, 1910), (1810, 1870), (1700, 1770)],
                     [(1400, 1470), (-160, -70), (1500, 1590)]]
        targets = []
        for i, rows in enumerate(scenarios):
            body += 'if(t==' + str(i) + '){Node *h=nullptr;'
            for j in reversed(range(len(rows))):
                body += '{Node *p=new Node();p->next=h;h=p;auto &r=p->general;r.name="' + chr(65+j) + '";'
                for field, year in zip(("born", "death"), rows[j]):
                    era = "BC" if year < 0 else "AD"
                    body += (f'r.{field}.year={abs(year)};r.{field}.era="{era}";'
                             f'r.{field}.day=r.{field}.month=1;')
                body += '}'
            body += 'auto ans=prob3(h);cout<<"\\n@V "<<ans.name<<endl;}'
            targets.append(chr(65 + max(range(len(rows)), key=lambda j: rows[j][1] - rows[j][0])))
    elif kind == "battle":
        body += ('Node *h=nullptr;for(int y:{1784,1800,1815,1815,1850,1900}){Node *p=new Node();'
                 'p->next=h;h=p;p->battle.from_date="01-01-"+to_string(y);'
                 'p->battle.to_date="12-05-"+to_string(y);}')
        targets = []
        for i, (lo, hi) in enumerate(((1815, 1815), (1784, 1900), (1800, 1850), (1901, 1910),
                                     (1770, 1784), (1850, 1900))):
            body += f'if(t=={i}){{int ans=prob3(h,"{lo}","{hi}");cout<<"\\n@V "<<ans<<endl;}}'
            targets.append(str(sum(lo <= y <= hi for y in (1784, 1800, 1815, 1815, 1850, 1900))))
    else:
        body += ('Node *h=nullptr;for(int y:{1800,-10,10,1800,1812}){Node **q=&h;while(*q){'
                 'auto d=(*q)->general.born;int z=d.era=="AD"?d.year:-d.year;'
                 'q=y<z?&(*q)->left:&(*q)->right;}*q=new Node();(*q)->left=(*q)->right=nullptr;'
                 'auto &r=(*q)->general;r.born.year=abs(y);r.born.day=r.born.month=1;'
                 'r.born.era=y<0?"BC":"AD";r.death=r.born;r.death.era="AD";r.death.year=y+40+(q!=&h);}')
        targets = []
        for i, yr in enumerate((1800, -10, 10, 1812, -1812, 1850)):
            value = str(abs(yr)) + (" BC" if yr < 0 else " AD")
            body += f'if(t=={i}){{int ans=prob3(h,"{value}");cout<<"\\n@V "<<ans<<endl;}}'
            targets.append(str([1800,-10,10,1800,1812].count(yr)))
    return body + "return 0;}", ["@V " + str(t) for t in targets]


def compile_driver(folder, src, mode):
    for _ in range(3):
        (folder / "main.cpp").write_text(src, encoding="utf-8")
        rc, msg = sandbox(folder, ["g++", "-std=c++11", mode, "-w", "-fmax-errors=3",
                                   "main.cpp", "-o", "main"], compile=True)
        require(rc in (0, 1), "Compiler resource failure")
        if not rc:
            return True
        adapted = adapt_driver(src, msg)
        if adapted == src:
            break
        src = adapted
    return False


def probe(kind, src, data, mode):
    with TemporaryDirectory(dir="/tmp") as temp:
        folder = Path(temp)
        if not compile_driver(folder, csv_driver(kind, src), mode):
            return dict(p1=[], p3=[])
        header, *rows = list(csv.reader(data.read_text(encoding="utf-8-sig").splitlines()))
        require(len(rows) == 20, "Unexpected input CSV")
        passed = None
        for n in (20, 5):
            subset = Random(503 + n).sample(rows, n)
            with (folder / "records.csv").open("w", newline="") as f:
                csv.writer(f, lineterminator="\n").writerows([header, *subset])
            target = [f"@N {n}"] + [expected_record(kind, row) for row in subset]
            good = set()
            for variant in (["zero"] if kind == "tree" else ["zero", "size"]):
                rc, text = sandbox(folder, ["./main", "0" if variant == "zero" else str(n)])
                if not rc and [s for s in text.splitlines() if s.startswith(("@N ", "@V "))] == target:
                    good.add(variant)
            passed = good if passed is None else passed & good
        result = dict(p1=sorted(passed), p3=[])
        if not passed:
            return result
        code, targets = queries(kind, src)
        if compile_driver(folder, code, mode):
            for i, answer in enumerate(targets):
                rc, text = sandbox(folder, ["./main", str(i)])
                result["p3"].append(not rc and [s for s in text.splitlines() if s.startswith("@V ")] == [answer])
        return result


def fingerprints(root):
    exams = {r["exam_id"]: r for r in read(root/"exams.json")["exams"]}
    unstable = {k for v in ("gcc11", "gcc15")
                for k, flags in read(STABLE / (v + "_checks.json")).items() if not all(flags)}
    for s in read(root/"task1_grading.json")["samples"]:
        k, inp = s["sample_id"], s["input"]
        if k in unstable or inp["exam_type"] != "multi_problem":
            continue
        src = (root / inp["code_file"]).read_text(encoding="utf-8-sig")
        both = [features(src, read(cc / "rl/tests" / (k+".json")), None) for cc in (GCC11, RUNS)]
        if all(x["compiled"] and x["pass1"] and not x["blocked"] and "3" not in x["missing"] for x in both):
            data = csv_for(exams[inp["exam_id"]])
            kind = both[0]["kind"]
            version = "v10c" if kind == "tree" else "v10b"
            key = sha256((version+kind+src).encode() + data.read_bytes()).hexdigest()
            yield k, key, kind, src, data


def collect(job):
    _, key, kind, src, data = job
    path = OUT / "probes" / (key+".json")
    if not path.exists():
        results = [probe(kind, src, data, mode) for mode in ("-O0", "-O2")]
        write(path, dict(key=key, results=results))
    record = read(path)
    require(record["key"] == key, "Stale V10 record")
    return record["results"]


if __name__ == "__main__":
    require(not PRIVATE, "Public only")
    with ThreadPoolExecutor(max_workers=3) as pool:
        for root in (SAMPLE, RELEASE):
            print(root.name, list(pool.map(collect, fingerprints(root))), flush=True)
