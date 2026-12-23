"""Ban nhanh cua hieu_chuan.py (C++ trong WSL), so buoc co dinh nen tai lap duoc tren cung may.

python claude/hieu_chuan2.py <ten ra> [trieu buoc] [so chuoi] [cac lan nop giau di]
"""
import collections as C, json, os, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from claude.build import ROOT
from claude.hieu_chuan import SCORES, prepare
def fit(name, mil=30, nc=24, hide=()):
    ids, g, sg, P = prepare(); n = len(ids); vs = list(P); last = vs[-1]
    arch = sorted({v for _, v in sg} | {v for p in P.values() for v in p} | {(1, 1, 4, 2, 1, 1), (1, 1, 3, 2, 1, 1), (1, 0, 3, 1, 1, 1), (1, 1, 2, 2, 1, 1)}); A = {v: i for i, v in enumerate(arch)}
    G = sorted(set(g)); glob = C.Counter(A[v] for _, v in sg); base, cnt = [], []
    for c in G:
        w = [glob[i] / 32 * .5 + .15 / len(arch) for i in range(len(arch))]; q = [A[P['V15'][i]] for i in range(n) if g[i] == c]
        for z in q: w[z] += .35 / len(q)
        base.append([4 * v for v in w]); k = [0] * len(arch)
        for a, v in sg:
            if a == c: k[A[v]] += 1
        cnt.append(k)
    feat = [(v, d) for v in vs for d in range(6) if SCORES[v][1][d] is not None and v not in hide]; ma = [v for v in vs if SCORES[v][2] is not None and v not in hide]
    pats, pid, F = {}, [], []
    for i in range(n):
        key = tuple(P[v][i] for v in vs)
        if key not in pats:
            pats[key] = len(pats); X = {v: sum(p) for v, p in zip(vs, key)}; K = dict(zip(vs, key))
            for q in arch: F.append([int(K[v][d] == q[d]) for v, d in feat] + [abs(X[v] - sum(q)) for v in ma] + [X[v] * sum(q) for v in vs] + [sum(q), sum(q) ** 2])
        pid.append(pats[key])
    L = [[n, len(arch), len(G), len(feat), len(ma), len(vs), len(pats)], [G.index(c) for c in g], [A[v] for v in P['V15']], pid, *base, *cnt,
         [SCORES[v][1][d] for v, d in feat] + [SCORES[v][2] for v in ma]] + [[sum(map(sum, P[v])), sum(sum(p) ** 2 for p in P[v]), SCORES[v][3], int(v not in hide)] for v in vs] + F
    d = ROOT / 'claude'; f = f'hc_{name}'
    (d / (f + '.in')).write_text('\n'.join(' '.join(map(str, r)) for r in L), encoding='ascii')
    w = '/mnt/' + d.as_posix()[0].lower() + d.as_posix()[2:]
    cmd = f'g++ -O3 -march=native -pthread {w}/hieu_chuan.cpp -o /tmp/{f} && /tmp/{f} {w}/{f}.in {w}/{f}.out {int(mil * 1e6)} {nc}'
    subprocess.run(['wsl', '-d', 'Ubuntu-22.04', '--', 'bash', '-c', cmd], check=True, env={**os.environ, 'MSYS_NO_PATHCONV': '1'})
    it = iter((d / (f + '.out')).read_text().splitlines()); res = []
    for _ in range(nc):
        e, m = next(it).split(); res.append((float(e), [list(map(int, next(it).split())) for _ in range(int(m))]))
    for s in ('.in', '.out'): (d / (f + s)).unlink()
    json.dump({'ids': ids, 'nhom': g, 'rubric': arch, 'nang_luong': [e for e, _ in res], 'mau': [m[::3] for _, m in res]}, open(d / (f + '.json'), 'w'))
    print(name, 'nang luong', sorted(round(e, 1) for e, _ in res))
if __name__ == '__main__':
    a = sys.argv; fit(a[1], float(a[2]) if len(a) > 2 else 30, int(a[3]) if len(a) > 3 else 24, tuple(a[4].split(',')) if len(a) > 4 else ())
