"""Counterfactual for premature termination at an internal zero in Armstrong numbers."""

from hashlib import sha256
import re

from src.grading.refined import write
from src.models.joint_llm import clean
from src.probes.robust20 import OUT, MODES, arm_goal
from src.probes.task2_v12 import answers
from src.quickcheck import read, require

CONDITION = re.compile(r"\bwhile\s*\(\s*([a-zA-Z_]\w*)\s*(%\s*10)\s*(?:!=|>)\s*0\s*\)")
# Positive examples, neighboring negatives, and controls. All are in [1, 10^9].
DIGITS = (
    370,
    407,
    8208,
    93084,
    24678050,
    146511208,
    472335975,
    912985153,
    534494836,
    153,
    371,
    1634,
    9474,
    54748,
    1,
    5,
    9,
    10,
    100,
    101,
    1000,
    10101,
    1000000000,
)
PANEL = sorted(set(DIGITS) | {n + i for n in DIGITS if 10 < n < 10**9 for i in (-1, 1)})


def variant(src):
    # Only remove modulo in an actual condition. Refuse comments, strings and ambiguous headers.
    headers = CONDITION.findall(clean(src))
    raw = list(CONDITION.finditer(src))
    if not raw or headers != [(m[1], m[2]) for m in raw]:
        return None
    for m in reversed(raw):
        src = src[: m.start(2)] + src[m.end(2) :]
    return src


def measure(src):
    updated = variant(src)
    if not updated:
        return dict(pass_test=False, reason="absent")
    tests = [(str(n) + "\n", arm_goal(n)) for n in PANEL]
    hits = []
    for mode in MODES:
        before, after = [answers("arm", s, mode, tests) for s in (src, updated)]
        if not before or not after or after != [goal for _, goal in tests]:
            return dict(pass_test=False, reason="not_isolated")
        if set(before) - {"True", "False"}:
            return dict(pass_test=False, reason="format")
        flips = [n for n, a, b in zip(PANEL, before, after, strict=True) if a != b]
        if len(flips) < 3 or any("0" not in str(n) for n in flips):
            return dict(pass_test=False, reason="not_specific")
        hits.append(flips)
    if hits[0] != hits[1]:
        return dict(pass_test=False, reason="unstable")
    return dict(pass_test=True, improved=len(hits[0]), total=len(tests))


def collect(src):
    key = sha256(repr(("digit1", PANEL, MODES, src)).encode()).hexdigest()
    path = OUT / "loops" / (key + ".json")
    if not path.exists():
        write(path, dict(key=key, result=measure(src)))
    record = read(path)
    require(record["key"] == key, "Wrong loop cache")
    return record["result"]


def controls():
    template = """#include <iostream>
int main(){
long long n, x, s=0;
std::cin>>n;
int k=0;
for(x=n; x; x/=10) k++;
x=n;
while (x%10>0) {
   long long p=1;
   for(int i=0;i<k;++i) p*=x%10;
   s+=p;
   x/=10;
}
std::cout<<(s==n?"True":"False");
}"""
    checks = [
        (template, True),
        (template.replace("x%10>0", "x>0"), False),
        (template.replace("s=0", "s=1"), False),
        (template.replace("while (x%10>0)", "while (x%10!=0)"), True),
    ]
    results = [collect(src)["pass_test"] == expected for src, expected in checks]
    require(all(results), "Failed controls")
    return results
