"""WSL only. Probe each implemented function independently after confirmed P1."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from src.paths import RUNS
from src.grading.improve_task13 import load_rows
from src.probes.probe_cpp import build, sandbox
from src.quickcheck import read, require
from src.grading.refined import PUBLIC, SAMPLE, write

OUT = RUNS / "v10/functions"
# Keys are distinct years, records are inserted in input order.
ORDERS = ((2, 0, 4, 1, 3), (0,), (1, 0, 2), (3, 1, 5, 0, 2, 4, 6), (2, 1, 0))


def fixture(kind, part, order, removed=None):
    tree = kind == "tree"
    battle = kind == "battle"
    field = "battle" if battle else "general"
    typ = "Battle" if battle else "General"
    n = len(order)
    seq = sorted(range(n), key=order.__getitem__) if tree else list(range(n))
    if removed is None:
        removed = set(range(0,n,2))
    kept = set(range(n)) - removed
    names = [chr(65 + j) for j in range(n)]
    years = [1800 + y*10 for y in order]
    expect = "".join(names[j] for j in seq if part != "4" or j in kept)
    if part == "3":
        expect = {"list":names[n//2], "tree":"1",
                  "battle":str(sum(1810 <= y <= 1830 for y in years))}[kind]
    data = f"const int n={n}; int years[n]={{" + ",".join(map(str, years)) + "};"
    data += "vector<General> a(n);" if tree else f"{typ} *a=new {typ}[n]();"
    data += "bool drop[n]={" + ",".join("true" if j in removed else "false" for j in range(n)) + "};"
    data += """
    for(int j=0;j<n;++j){
      string group = drop[j] ? "gone" : "keep";
      a[j].name=string(1, char('A'+j));
    """
    if battle:
        data += """
        a[j].location="X";
        a[j].from_date="01-01-"+to_string(years[j]);
        a[j].to_date="02-02-"+to_string(years[j]);
        a[j].total_famous_generals=1;
        a[j].list_famous_generals=new string[1]{group};
        """
    else:
        data += """
        a[j].nationality=group;
        a[j].born.day=a[j].death.day=a[j].born.month=a[j].death.month=1;
        a[j].born.era=a[j].death.era="AD";
        a[j].born.year=years[j];
        a[j].death.year=years[j]+(j==n/2 ? 80 : 40);
        """
        data += ("a[j].known_battles.push_back(group);" if tree else
                 "a[j].total_known_battles=1;a[j].known_battles=new string[1]{group};")
    data += "}Node *x=nullptr;"
    if part == "2":
        data += "x=prob2(a);" if tree else "x=prob2(a,n);"
    else:
        data += "for(int j=0;j<n;++j){Node *p=new Node();p->"+field+"=a[j];Node **q=&x;"
        if tree:
            data += "p->left=p->right=nullptr;while(*q)q=years[j]<(*q)->general.born.year ? &(*q)->left : &(*q)->right;"
        else:
            data += "p->next=nullptr;while(*q)q=&(*q)->next;"
        data += "*q=p;}"
    if part == "3":
        expr = {"list":"prob3(x).name","tree":'prob3(x,"1800 AD")',
                "battle":'prob3(x,"1810","1830")'}[kind]
        data += 'auto v='+expr+';cout<<"\\n@V4["<<v<<"]"<<endl;'
    else:
        if part == "4":
            data += 'prob4(x,"gone");' if kind == "list" else 'prob4(x,"keep");'
        data += 'cout<<"\\n@V4[";'
        if tree:
            data += """int left=n+1;function<void(Node*)> visit=[&](Node* p){
                if(!p)return;
                if(--left<0){cout<<"!";return;}
                visit(p->left);cout<<p->general.name;visit(p->right);
            };visit(x);"""
        else:
            data += "for(int j=0;x && j<=n;++j,x=x->next)cout<<x->"+field+".name;if(x)cout<<'!';"
        data += 'cout<<"]"<<endl;'
    return data, "@V4["+expect+"]"


def driver(src, kind, part):
    # The extra headers only serve the harness. Original code was checked separately.
    body = "#define main student_main\n"+src+"\n#undef main\n#include <functional>\n#include <iostream>\n#include <vector>\n#include <string>\nusing namespace std;\nint main(int argc,char** argv){"
    outputs = []
    # Vary deletion position independently of structure, include a negative control.
    scenarios = [(o,None) for o in ORDERS]
    if part == "4":
        scenarios += [(ORDERS[0],s) for s in (set(),{0},{2},{4},{1,2})]
    for i,(order,removed) in enumerate(scenarios):
        code,expected = fixture(kind, part, order, removed)
        body += f"if(argv[1][0]=='{i}'){{" + code + "return 0;}"
        outputs.append(expected)
    return body+"return 1;}", outputs


def jobs(root, rows):
    for item in read(root/"task1_grading.json")["samples"]:
        k = item["sample_id"]
        x = rows[k]["x"]
        if not (x["compiled"] and x["multi"] and x["pass1"] and not x["blocked"]):
            continue
        src = (root/item["input"]["code_file"]).read_text(encoding="utf-8-sig")
        for part in "234":
            if part not in x["missing"]:
                code, expected = driver(src, x["kind"], part)
                key = sha256(("adapter2"+code+repr(expected)).encode()).hexdigest()
                yield k, part, code, expected, key


def near_spelling(old, new):
    old,new = old.lower(),new.lower()
    if min(len(old),len(new)) < 4:
        return False
    if len(old)==len(new):
        return sum(a!=b for a,b in zip(old,new)) <= 1
    short,long = sorted((old,new),key=len)
    return len(long)-len(short)==1 and any(long[:i]+long[i+1:]==short for i in range(len(long)))


def adapt_driver(code, errors):
    """Allow only compiler-suggested member spellings in generated test code."""
    student, marker, driver_body = code.rpartition("\n#undef main\n")
    if not marker:
        return code
    for msg in errors.splitlines():
        m = re.search(r"main\.cpp:(\d+):\d+: error: .*has no member named '(\w+)'; did you mean '([A-Za-z_]\w*)'\?", msg)
        if not m or int(m[1]) <= student.count("\n")+2:
            continue
        old, new = m[2], m[3]
        if near_spelling(old,new):
            driver_body = re.sub(r"(?<=\.)"+re.escape(old)+r"\b",new,driver_body)
    return student + marker + driver_body


def execute(code, expected, metadata=None):
    with TemporaryDirectory(dir="/tmp") as tmp:
        folder = Path(tmp)
        ready,msg = build(folder, code)
        if not ready:
            for _ in range(3):
                updated = adapt_driver(code,msg)
                if updated == code:
                    break
                code = updated
                ready,msg = build(folder,code)
                if ready:
                    if metadata is not None:
                        metadata["adapted"] = True
                    break
            if not ready:
                return ["unsupported"]
        results = []
        for i,target in enumerate(expected):
            rc, out = sandbox(folder, ["./main",str(i)])
            if rc:
                results.append("timeout" if rc in (124,-9,-24,137,152) else "crash")
            else:
                marks = [v for v in out.splitlines() if v.startswith("@V4[")]
                results.append("ok" if marks == [target] else "wrong")
        return results


def collect(job):
    _,part,code,expected,key = job
    path = OUT/(key+".json")
    if not path.exists():
        meta = {"adapted":False}
        checks = execute(code,expected,meta)
        write(path, dict(key=key, part=part, checks=checks, **meta))
    rec = read(path)
    require(rec["key"]==key and rec["part"]==part, "Wrong diagnostic cache")
    return rec["checks"].count("ok") if "unsupported" not in rec["checks"] else "unsupported"


if __name__=="__main__":
    require(execute('#include <iostream>\nint main(){std::cout<<"@V4[ok]";}',["@V4[ok]"])==["ok"],"Sandbox failed")
    for root in (SAMPLE,PUBLIC):
        tests = list(jobs(root,load_rows(root)[0]))
        with ThreadPoolExecutor(max_workers=5) as pool:
            print(len(tests),Counter(pool.map(collect,tests)),flush=True)
