"""Ngan sach sai so Task 1: chi dung mau co nhan va cac chi so TONG HOP da cong bo (khong do nhan tung bai)."""
import sys, collections as C
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from claude.build import *
def kind(multi, src, run, o):
    p = (run.get('parts') or {}).get('1')
    if multi:
        if o['total_score'] == 0: return 'M_khong_bien_dich'
        if silent(multi, run, o): return 'M_P1_im_lang'
        if o['total_score'] == 1: return 'M_P1_van_loi'
        return 'M_qua_P1'
    t = run.get('tests') or []
    if not o['rubric']['compilable']: return 'S_khong_bien_dich'
    if t and 'ok' not in t and ('time' in t or 'crash' in t): return 'S_treo_van'
    return 'S_logic%d' % o['rubric']['logic']
if __name__ == '__main__':
    run = lambda k: load(TESTS / (k + '.json'))
    pub, base = by_id(BEST / 'Task1_V15_0.9180/predictions.json'), by_id(ROOT / 'results/runs/experiments/task1_v15/sample.json')
    gold = {r['sample_id']: r['output'] for r in load(SAMPLE / 'task1_grading.json')['samples']}
    K = {k: kind(x['exam_type'] == 'multi_problem', s, run(k), base[k]) for k, x, s in rows(SAMPLE, 1)}
    P = {k: kind(x['exam_type'] == 'multi_problem', s, run(k), pub[k]) for k, x, s in rows(PUBLIC, 1)}
    n = C.Counter(P.values())
    for t in sorted(set(K.values()) | set(n)):
        q = [k for k in K if K[k] == t]
        print(f'{t:20} public {n[t]:3} tong V15', dict(C.Counter(pub[k]['total_score'] for k in P if P[k] == t)), '| mau', len(q))
        for k in q:
            a, b = [[d[k]['rubric'][z] for z in DIMS] for d in (gold, base)]
            print('     ', k, 'that', gold[k]['total_score'], a, 'V15', base[k]['total_score'], b if a != b else '=')
    a = [pub[k]['total_score'] for k in pub]; den = 2 * (sum(v * v for v in a) - sum(a) ** 2 / 328)
    print('mau so', round(den), {q: round((1 - q) * den) for q in (.9180, .9188, .9314, .9344, .9379)})
    print('chat luong=0 cua V15', dict(C.Counter(P[k] for k in P if not pub[k]['rubric']['code_quality'])))
    print('bien dich=0 cua V15', dict(C.Counter(P[k] for k in P if not pub[k]['rubric']['compilable'])))
