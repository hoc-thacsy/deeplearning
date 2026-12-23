"""Hieu chuan theo NHOM bai: muc diem trung binh cua giang vien, suy tu 32 mau va chi so TONG HOP cua cac lan nop cu.

Moi bai co mot rubric an; moi nhom co phan phoi rubric chung (Dirichlet). Lay mau Metropolis sao cho khop QWK, MAE,
so luot khop tung chieu. Chi dung ket qua cap nhom de chinh luat, khong gan nhan tung bai.
Chay: python claude/hieu_chuan.py [giay] [so chuoi] [cac lan nop giau di, vd V16,V17,MOI1]
"""
import json, math, random, sys, time, collections as C
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from claude.build import BEST, DIMS, OUT, PUBLIC, ROOT, SAMPLE, TESTS, by_id, load, rows
from claude.task1_moi import done
N = ROOT / 'results/NOP_BAI/02_THU_NGHIEM'
# ten: tep, so luot khop 6 chieu, tong |sai so|, QWK. None = khong biet. Nguon: results/BANG_XEP_HANG_3_TASK.md, docs/TASK1_SAU_V16.md
SCORES = {
    'V2': (ROOT / 'runs/KHO_KHONG_NOP/DIEM_THAP/Task1_V2_0.8973.json', (None,) * 6, 326, .8973),
    'V4': (ROOT / 'NOP_BAI/01_TOT_NHAT/Task1_V4_0.8991/predictions.json', (298, 277, 239, 261, 287, 306), 323, .8991),
    'V6': (N / 'Task1_V6/predictions.json', (298, 279, 240, 262, 291, 305), 312, .9029),
    'V8': (N / 'Task1_V8/predictions.json', (298, 280, 247, 265, 294, 305), 297, .9090),
    'V11': (N / 'Task1_V11/predictions.json', (298, 279, 254, 266, 292, 305), 281, .9146),
    'V15': (BEST / 'Task1_V15_0.9180/predictions.json', (298, 280, 251, 264, 295, 305), 273, .9180),
    'V16': (N / 'Task1_V16/predictions.json', (298, 280, 247, 264, None, None), 273, .9168),
    'V17': (N / 'Task1_V17/predictions.json', (None,) * 6, None, .9123),
    'MOI1': (OUT / 'Task1_moi_luot1/predictions.json', (298, 280, 248, 263, 296, 302), 274, .9218),
    'V4C': (OUT / 'Task1_v4/predictions.json', (299, 281, 258, 264, 298, 307), 258, .9283),
    'V5C': (OUT / 'Task1_v5/predictions.json', (299, 282, 253, 265, 302, 307), 251, .9276),
    'V6C': (OUT / 'Task1_v6/predictions.json', (299, 282, 259, 263, 298, 307), 260, .9266)}
vec = lambda o: tuple(o['rubric'][z] for z in DIMS)

def group(multi, src, run, compiled):
    """Nhom theo dac diem khach quan cua bai, khong theo ma bai hay ma de."""
    if multi:
        p = run.get('parts') or {}
        if not p or not run.get('compile', True): return 'N_khong_bien_dich'
        q = done(src); n = len(q) if 2 in q else 0
        if not isinstance(p.get('1'), list): return 'N_P1_vang_%s' % ('du' if n == 3 else 'thieu')
        ok = p['1'][1] > .9
        return 'N_P1_%s_%d_cau' % ('dung' if ok else 'sai', n)
    t = run.get('tests') or []
    if not compiled or not t: return 'M_khong_bien_dich'
    n, c = len(t), C.Counter(t); r = c['ok'] / n
    if c['format'] + c['case'] > .9 * n: return 'M_dinh_dang'
    if r == 1: return 'M_dung_het'
    kq = '_cokhong' if run.get('kind') == 'arm' else ''                  # de chi tra loi co/khong: ty le dung de bi thoi phong
    if r > .8: return 'M_dung_80'
    if r > .6: return 'M_dung_60_80' + kq
    if r > .4: return 'M_dung_40_60' + kq
    if r > .1: return 'M_dung_10_40' + kq
    if c['time'] and not c['ok']: return 'M_treo'
    if c['silent'] > .8 * n: return 'M_khong_in'
    if c['crash'] > .5 * n: return 'M_vang'
    return 'M_sai_het'

def p1_state(run):
    """Cong P1: 'het' neu moi cach goi deu vang/treo/thieu ham, 'chay' neu it nhat mot cach goi chay xong (du lieu co the sai)."""
    p = run.get('parts') or {}
    return 'chay' if any(isinstance(p.get(i), list) for i in '1567') else 'het'

def group2(multi, src, run, compiled):
    """Nhu group(), nhung de nhieu cau chia theo cong P1, so cau lam that va P2 chay dung hay khong."""
    if not multi or not run.get('parts') or not run.get('compile', True): return group(multi, src, run, compiled)
    q = done(src); n = len(q) if 2 in q else 0
    if p1_state(run) == 'het': return 'N_cong_dong_%s' % ('du' if n == 3 else 'thieu')
    return 'N_cong_mo_%d' % n + ('' if n in (0, 3) else '_P2dung' if run['parts'].get('2') == 'ok' else '_P2hong')

def prepare():
    run = lambda k: load(TESTS / (k + '.json'))
    pred = {n: by_id(s[0]) for n, s in SCORES.items()}
    ids, g = [], []
    for k, x, s in rows(PUBLIC, 1): ids.append(k); g.append(group2(x['exam_type'] == 'multi_problem', s, run(k), pred['V15'][k]['rubric']['compilable']))
    gold = {r['sample_id']: r['output'] for r in load(SAMPLE / 'task1_grading.json')['samples']}
    sg = [(group2(x['exam_type'] == 'multi_problem', s, run(k), k not in ('EX02-S203', 'EX02-S212', 'EX02-S214', 'EX02-S217')), vec(gold[k])) for k, x, s in rows(SAMPLE, 1)]
    return ids, g, sg, {n: [vec(p[k]) for k in ids] for n, p in pred.items()}

def chain(a):
    seed, sec, hide = a                                               # hide: cac lan nop bi giau de kiem dinh
    R = random.Random(seed); ids, g, sg, P = prepare(); n = len(ids); vs = list(P)
    arch = sorted({v for _, v in sg} | {v for p in P.values() for v in p}); A = {v: i for i, v in enumerate(arch)}; tot = [sum(v) for v in arch]
    G = sorted(set(g)); al = 4.0; base = {}
    glob = C.Counter(A[v] for _, v in sg)
    for c in G:
        w = [glob[i] / 32 * .5 + .15 / len(arch) for i in range(len(arch))]
        q = [A[P['V15'][i]] for i in range(n) if g[i] == c]
        for z in q: w[z] += .35 / len(q)
        base[c] = [al * v for v in w]
    cnt = {c: [0] * len(arch) for c in G}
    for c, v in sg:
        if c in cnt: cnt[c][A[v]] += 1
    y = [A[v] for v in P['V15']]
    for i in range(n): cnt[g[i]][y[i]] += 1
    X = {v: [sum(p) for p in P[v]] for v in vs}; Sx = {v: sum(X[v]) for v in vs}; Sxx = {v: sum(t * t for t in X[v]) for v in vs}
    # bang tra: dong gop cua (bai, rubric an) vao tung chi so
    feat = [(v, d) for v in vs for d in range(6) if SCORES[v][1][d] is not None and v not in hide]
    tgt = [SCORES[v][1][d] for v, d in feat]; ma = [v for v in vs if SCORES[v][2] is not None and v not in hide]
    pats = {}; F = []
    for i in range(n):
        key = tuple(P[v][i] for v in vs)
        if key not in pats:
            pats[key] = [tuple(int(P[v][i][d] == q[d]) for v, d in feat) + tuple(abs(X[v][i] - sum(q)) for v in ma) + tuple(X[v][i] * sum(q) for v in vs) + (sum(q), sum(q) ** 2) for q in arch]
        F.append(pats[key])
    T = tgt + [SCORES[v][2] for v in ma]; nt = len(T); nv = len(vs); nf = len(tgt)
    st = [sum(c) for c in zip(*(F[i][y[i]] for i in range(n)))]
    def en(s):
        e = 0.0
        for j in range(nt): e += (s[j] - T[j]) ** 2 * (1.5 if j < nf else .8)
        sy, syy = s[-2], s[-1]
        for j, v in enumerate(vs):
            if v in hide: continue
            D = Sxx[v] + syy - 2 * Sx[v] * sy / n; E = Sxx[v] + syy - 2 * s[nt + j]
            e += .5 * ((1 - E / D - SCORES[v][3]) / .0002) ** 2
        return e
    e = en(st); t0 = time.time(); keep = {c: C.Counter() for c in G}; m = 0; es = []; step = 0; post = []
    dg = C.defaultdict(C.Counter)
    while True:
        step += 1
        if step % 256 == 0:
            f = (time.time() - t0) / sec
            if f > 1: break
        else: f = (time.time() - t0) / sec if step == 1 else f
        temp = max(1.0, 300 * (1 - f / .6) ** 3) if f < .6 else 1.0
        i = R.randrange(n); c = g[i]; o = y[i]; k = cnt[c]
        if R.random() < .5:                                            # rut tu tien nghiem nhom
            k[o] -= 1; w = [p + q for p, q in zip(k, base[c])]; z = R.choices(range(len(w)), w)[0]; k[o] += 1
            if z == o: continue
            s = [p - q + r for p, q, r in zip(st, F[i][o], F[i][z])]; e2 = en(s)
            if e2 <= e or R.random() < math.exp((e - e2) / temp): st, e = s, e2; k[o] -= 1; k[z] += 1; y[i] = z
        else:                                                         # doi cho hai bai cung nhom
            j = R.randrange(n)
            if g[j] != c or y[j] == o: continue
            z = y[j]; s = [p - q + r - u + v for p, q, r, u, v in zip(st, F[i][o], F[i][z], F[j][z], F[j][o])]; e2 = en(s)
            if e2 <= e or R.random() < math.exp((e - e2) / temp): st, e = s, e2; y[i], y[j] = z, o
        if f > .65 and step % 500 == 0:
            m += 1; es.append(e)
            for q in range(n): dg[(g[q], P['V15'][q])][arch[y[q]]] += 1
            if m % 10 == 0: post.append([tot[q] for q in y])
    return e, sum(es) / max(1, len(es)), m, {k: dict(v) for k, v in dg.items()}, post, step

if __name__ == '__main__':
    sec = float(sys.argv[1]) if len(sys.argv) > 1 else 50; nc = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    hide = tuple(sys.argv[3].split(',')) if len(sys.argv) > 3 else ()
    with ProcessPoolExecutor(nc) as p: res = list(p.map(chain, [(s, sec, hide) for s in range(nc)]))
    print('nang luong tung chuoi', [(round(r[0], 1), round(r[1], 1), r[2], r[5]) for r in res])
    ids, g, sg, P = prepare(); keys = sorted(res[0][3]); size = C.Counter((g[i], P['V15'][i]) for i in range(len(ids)))
    out = {}
    print('nhom | V15 | so bai | tong tb tung chuoi | logic, ca bien, phuc tap tb | rubric hay gap')
    for k in keys:
        me = []; all_ = C.Counter()
        for r in res:
            d = r[3][k]; w = sum(d.values()); me.append(sum(sum(v) * q for v, q in d.items()) / w); all_.update(d)
        w = sum(all_.values()); dm = [sum(v[z] * q for v, q in all_.items()) / w for z in range(6)]
        out['|'.join((k[0], ''.join(map(str, k[1]))))] = [size[k], sum(me) / len(me), min(me), max(me), dm]
        print(f"{k[0]:20} {''.join(map(str, k[1]))}={sum(k[1]):2} n={size[k]:3} tb {sum(me)/len(me):.1f} [{min(me):.1f}-{max(me):.1f}] ", ' '.join('%.1f' % v for v in dm), ' ', ' '.join(f"{''.join(map(str, v))}:{q/w:.0%}" for v, q in all_.most_common(3)))
    json.dump({'nang_luong': [r[1] for r in res], 'nhom': out, 'mau': [r[4][::max(1, len(r[4]) // 60)] for r in res], 'ids': ids}, open(ROOT / 'claude' / ('hieu_chuan_kiem_dinh.json' if hide else 'hieu_chuan.json'), 'w'))
