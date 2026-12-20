"""Check two loop defects in disposable offline containers. No host mounts."""
import json
import re
import subprocess
from random import Random

from src.probes.task2_v12 import SEEDS, array_case, cases, edits
from src.quickcheck import require


# The inner loop advances a different cursor while decrementing BOTH sides
# of its strict comparison. The gap is invariant until an invalid access.
SHIFT = re.compile(
    r"\bfor\s*\(\s*int\s+(?P<i>\w+)\s*=\s*(?P<j>\w+)\s*;\s*"
    r"(?P=j)\s*<\s*(?P<n>\w+)\s*;\s*(?:\+\+(?P=i)|(?P=i)\+\+)\s*\)\s*\{\s*"
    r"(?P<copy>(?P<a>\w+)\s*\[\s*(?P=i)\s*\]\s*=\s*(?P=a)\s*\[\s*(?P=i)\s*\+\s*1\s*\]\s*;)"
    r"\s*(?P<updates>(?:--(?P=n)|(?P=n)--)\s*;\s*(?:--(?P=j)|(?P=j)--)\s*;)\s*\}"
)


def shift_edit(src):
    matches = list(SHIFT.finditer(src))
    if len(matches) != 1:
        return None
    m = matches[0]
    i, j, n = m["i"], m["j"], m["n"]
    if len({i, j, n, m["a"]}) != 4:
        return None
    patch = f"{{ for (int {i}={j}; {i}+1 < {n}; ++{i}) {{ {m['copy']} }} {m['updates']} }}"
    return src.count("\n", 0, m.start("copy")) + 1, src[:m.start()] + patch + src[m.end():]


def capacity_edit(src):
    # Change only an undersized local buffer declaration, on a temporary copy.
    pattern = r"\bint\s+(?:\w+\s*,\s*)?\w+\s*\[\s*(\d+)\s*\]\s*;"
    declarations = list(re.finditer(pattern, src))
    if len(declarations) != 1 or not 1 <= int(declarations[0][1]) < 10000:
        return None
    m = declarations[0]
    return src[:m.start(1)] + "10000" + src[m.end(1):]


def panel(kind):
    rng = Random(201226)
    if kind == "uniq":
        for arr in ([5], [0, 0], [-3, 0, 5], [3, 2, 1, 1], [7] * 12, [-10**9, 10**9] * 3):
            yield array_case(arr)
        for n in (4, 9, 16, 35, 64, 103):
            arr = rng.sample(range(-2000, 2001), n)
            for case in (arr, [*arr, arr[0]], [arr[0], *arr], arr * 2, [rng.choice(arr[:3]) for _ in arr]):
                yield array_case(case)
    else:
        require(kind == "name", "Unsupported input")
        for seed in SEEDS:
            yield from cases(kind, seed)
        for n in (1, 2, 5, 10):
            for c in "bmy":
                for letter in ("a", c, "z"):
                    a = rng.choice("agz") + letter * (n - 1)
                    b = c + "".join(rng.choices("abcxyz", k=rng.choice([0, 3, 9])))
                    yield a + " " + b + "\n", min(a[:i] + b[:j] for i in range(1, n+1)
                                                  for j in range(1, len(b)+1))


# Only aggregate observations leave the container. A missing compiler, timeout
# or unsupported toolchain is a failed experiment, never a positive signal.
WORKER = r"""
import json, re, subprocess, sys, tempfile
source, samples, line = json.load(sys.stdin)
def check(cmd, data):
    with tempfile.TemporaryFile() as out:
        rc = subprocess.run(cmd, input=data.encode(), stdout=out, stderr=subprocess.STDOUT, timeout=4).returncode
        out.seek(0)
        return rc, out.read(131072).decode("utf8", "replace")
open('main.cpp','w').write(source)
result = {}
if subprocess.check_output(['g++', '-dumpfullversion']).strip() != b'14.2.0':
    raise ValueError("Unexpected GCC version")
for opt in ("-O0", "-O2"):
    cmd = ['g++', '-std=c++11', opt, '-w', '-fsanitize=undefined', '-fno-sanitize-recover=undefined',
           '-D_GLIBCXX_ASSERTIONS', 'main.cpp', '-o', 'main']
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=20, check=True)
    flags = []
    for stdin, target in samples:
        rc, text = check(['prlimit','--cpu=1','--nproc=1','--as=134217728','--fsize=131072','--','./main'], stdin)
        if rc:
            matched = re.search(r'main\.cpp:(\d+):\d+: runtime error: .*out of bounds', text)
            flags.append('bounds' if matched and int(matched[1])==line else 'error')
        else:
            words = ' '.join(text.split())
            flags.append('ok' if words==target else 'null' if words.count('\0')==1 and
                         words.replace('\0','')==target else 'other_null' if '\0' in words else 'wrong')
    result[opt] = flags
print(json.dumps(result))
"""


def check_source(src, samples, line):
    cmd = [
        "docker", "run", "--rm", "-i", "--pull=never", "--network=none", "--read-only",
        "--user=65534:65534", "--pids-limit=48", "--cpus=1", "--memory=768m",
        "--cap-drop=ALL", "--security-opt=no-new-privileges",
        "--tmpfs=/tmp:rw,nosuid,nodev,exec,size=128m", "--workdir=/tmp",
        "course-task1-gcc:local", "python3", "-I", "-c", WORKER,
    ]
    out = subprocess.run(cmd, input=json.dumps([src, samples, line]).encode(),
                         capture_output=True, check=True, timeout=130)
    return json.loads(out.stdout)


def compare(kind, before, after):
    require(set(before) == set(after) == {"-O0", "-O2"}, "Missing optimization mode")
    target = "bounds" if kind == "uniq" else "null"
    reference = list(panel(kind))
    hits = []
    for opt in before:
        old, new = before[opt], after[opt]
        require(len(old) == len(new) == len(reference), "Incomplete evidence")
        if kind == "uniq" and (set(new) != {"ok"} or not set(old) <= {"bounds", "ok"}):
            return False
        if any((x == "ok" and y != "ok") or y not in {"ok", "wrong"} for x,y in zip(old, new)):
            return False
        recovered = [i for i,(x,y) in enumerate(zip(old, new)) if x == target and y == "ok"]
        if kind == "name" and (sum(i < 64 for i in recovered) < 8 or sum(i >= 64 for i in recovered) < 8):
            return False
        hits.append(recovered)
    return hits[0] == hits[1] and len(hits[0]) >= 8


def measure(kind, src):
    if kind == "uniq":
        pair = shift_edit(src)
        if pair is None:
            return None
        line, edited = pair
    else:
        choices = list(edits(kind, src))
        if len(choices) != 1:
            return None
        line, edited = 0, choices[0][1]
    inputs = list(panel(kind))
    before = check_source(src, inputs, line)
    after = check_source(edited, inputs, line)
    observations = {"original": before, "loop_only": after}
    if kind == "uniq" and capacity_edit(src):
        larger = capacity_edit(src)
        observations["capacity_only"] = check_source(larger, inputs, line)
        observations["both"] = check_source(shift_edit(larger)[1], inputs, line)
    return observations


def supported(kind, observed):
    if not observed:
        return False
    if "both" in observed:
        # Independent defects can coexist. Require a complete repair with
        # capacity held fixed and a replicated fault at the original line.
        if kind != "uniq" or not compare(kind, observed["capacity_only"], observed["both"]):
            return False
        for opt in ("-O0", "-O2"):
            original = observed["original"][opt]
            changed = observed["loop_only"][opt]
            if any(x == "ok" and y != "ok" for x, y in zip(original, changed, strict=True)):
                return False
            if sum(x == "bounds" and y == "ok" for x, y in zip(original, changed)) < 8:
                return False
        return True
    return compare(kind, observed["original"], observed["loop_only"])


def controls():
    """Two independently written solutions per problem, with and without the fault."""
    start = "#include <iostream>\n#include <string>\nusing namespace std;\n"
    array = start + "int main(){ int n; cin>>n; int a[n]; for(int i=0;i<n;i++) cin>>a[i];\n"
    end = "\ncout<<n; for(int i=0;i<n;i++) cout<<' '<<a[i]; }\n"
    # Scan the suffix for copies of the selected item.
    suffix = array + """
    for(int i=0;i<n;i++) for(int j=i+1;j<n;j++) if(a[j]==a[i]){
        for(int t=j; j<n; ++t){
            a[t]=a[t+1]; n--; j--;
        }
    }""" + end
    # Scan the prefix of each candidate to decide whether to keep it.
    prefix = array + """
    int pos=0;
    while(pos<n){
        int h=0;
        while(h<pos && a[h]!=a[pos]) ++h;
        if(h<pos){
            for(int cursor=pos;pos<n;cursor++){
                a[cursor] = a[cursor + 1]; --n; --pos;
            }
        }
        ++pos;
    }""" + end
    for key, bad in (("suffix", suffix), ("prefix", prefix)):
        yield "uniq", key, bad, True
        yield "uniq", key + "_fixed", shift_edit(bad)[1], False
    yield "uniq", "bad_count", prefix.replace("cout<<n;", "cout<<n+1;"), False
    text = start + "int main(){string x,y; cin>>x>>y;\n"
    greedy = text + """
    string ans=x.substr(0,1);
    for(int j=1;j<(int)x.size() && x[j]<y[0];++j) ans+=x[j];
    ans+=y[0];
    for(int k=0;k<=ans.length();k++) cout<<ans[k];
    }"""
    exhaustive = text + """
    string best=x+y;
    for(int i=1;i<=x.size();i++) for(int j=1;j<=y.size();j++){
        string candidate=x.substr(0,i)+y.substr(0,j);
        if(candidate<best) best=candidate;
    }
    string result;
    for(int i=0;i<=(int)best.size();++i){result.push_back(best[i]);}
    cout<<result;
    }"""
    for key, bad in (("greedy", greedy), ("exhaustive", exhaustive)):
        yield "name", key, bad, True
        yield "name", key + "_fixed", next(edits("name", bad))[1], False
    yield "name", "guarded_end", greedy.replace("cout<<ans[k];", "if(ans[k]) cout<<ans[k];"), False
