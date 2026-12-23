"""Bien dich moi bai duoi nhieu cach goi (chi bien dich, khong chay). Chay trong Linux/WSL, GCC 11."""
import json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = ROOT + '/data/public-test-cham-diem-phan-hoi-2-files/'
SETS = {'sample': B + 'sample_dataset/sample_dataset/', 'public': B + 'public_test_release/public_test_release/'}
INC = '#include <iostream>\n#include <fstream>\n#include <sstream>\n#include <string>\n#include <cstring>\n#include <cmath>\n#include <vector>\n'
STD = INC + 'using namespace std;\n'
def cc(src, *flags, pre=None):
    cmd = ['g++', '-std=c++11', '-fsyntax-only', '-x', 'c++', *flags]
    text = (pre or '') + '#line 1 "student.cpp"\n' + src
    p = subprocess.run(cmd + ['-'], input=text, capture_output=True, text=True, timeout=60)
    errs = re.findall(r'^student\.cpp:(\d+):\d+: (?:fatal )?error: (.*)', p.stderr, re.M)
    return p.returncode == 0, errs[:4], len(errs)
def one(a):
    split, i, f = a
    s = open(SETS[split] + f, encoding='utf-8', errors='replace').read()
    ok, e, n = cc(s)
    r = {'split': split, 'ok': ok, 'err': e, 'nerr': n, 'main': bool(re.search(r'\bmain\s*\(', s)), 'len': len(s)}
    r['prelude'] = ok or cc(s, pre=STD)[0]
    r['permissive'] = ok or cc(s, '-fpermissive', '-w')[0]
    r['both'] = ok or cc(s, '-fpermissive', '-w', pre=STD)[0]
    r['cpp17'] = ok or cc(s, '-std=c++17')[0]
    return i, r
if __name__ == '__main__':
    jobs = [(k, x['sample_id'], x['input']['code_file']) for k, d in SETS.items() for x in json.load(open(d + 'task1_grading.json', encoding='utf8'))['samples']]
    with ThreadPoolExecutor(12) as ex: out = dict(ex.map(one, jobs))
    json.dump(out, open(ROOT + '/claude/compile_probe.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
