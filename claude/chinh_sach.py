"""Cham thu mot bo du doan tren cac rubric an lay tu hieu_chuan.py: QWK ky vong va khoang."""
import json, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from claude.build import ROOT
def draws(name='hieu_chuan.json'):
    d = json.load(open(ROOT / 'claude' / name)); lo = min(d['nang_luong'])
    use = [(e, m) for e, m in zip(d['nang_luong'], d['mau']) if e < lo + 15]       # bo chuoi ket o nghiem kem
    return d['ids'], [y for e, m in use for y in m], len(use)
def qwk(x, y):
    n = len(x); sx, sy = sum(x), sum(y); sxx, syy = sum(a * a for a in x), sum(b * b for b in y); sxy = sum(a * b for a, b in zip(x, y))
    return 1 - (sxx + syy - 2 * sxy) / (sxx + syy - 2 * sx * sy / n)
def judge(x, Y):
    q = sorted(qwk(x, y) for y in Y); n = len(q)
    return sum(q) / n, q[n // 10], q[9 * n // 10], sum(v >= .93435 for v in q) / n
