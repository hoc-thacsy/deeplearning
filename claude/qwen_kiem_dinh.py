"""Do kha nang xep dung thu tu cua tung mo hinh tren 32 bai mau. python claude/qwen_kiem_dinh.py

Chi dung LLM cho tap public neu AUC nhom P1 hong >= 0,80 va khong kem moc 'V4' (diem do luat tao ra).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from claude.build import ROOT, SAMPLE, TESTS, by_id, load, rows  # noqa: E402
from claude.hieu_chuan import group  # noqa: E402
from claude.task1_v4 import score  # noqa: E402
from src.quickcheck import grading  # noqa: E402

def auc(s, g, keys):
    a = [(s[i] > s[j]) + .5 * (s[i] == s[j]) for i in keys for j in keys if g[i] > g[j]]
    return round(sum(a) / len(a), 2) if a else None

if __name__ == '__main__':
    g = {r['sample_id']: r['output']['total_score'] for r in load(SAMPLE / 'task1_grading.json')['samples']}
    b, G, V = by_id(ROOT / 'results/runs/experiments/task1_v15/sample.json'), {}, {}
    for k, x, c in rows(SAMPLE, 1):
        m, r = x['exam_type'] == 'multi_problem', load(TESTS / (k + '.json'))
        G[k], V[k] = group(m, c, r, bool(b[k]['rubric']['compilable'])), score(m, c, r, b[k])[0]['total_score']
    P = [k for k in g if G[k].startswith(('N_P1_vang', 'N_P1_sai'))]
    D = {'V4': V}
    for f in sorted((ROOT / 'claude/qwen').glob('*.json')):
        s = {k: sum(v['ky_vong']) for k, v in load(f)['bai'].items() if k in g}
        if len(s) == len(g): D[f.stem] = s
        else: print(f.stem, 'moi co', len(s), 'bai')
    for n, s in D.items():
        q = grading([g[k] for k in g], [round(s[k]) for k in g])
        print(f"{n:26} QWK {q['qwk']:.3f} MAE {q['mae']:.2f} AUC {auc(s, g, list(g))} | P1 hong n={len(P)} AUC {auc(s, g, P)}", [(k[-4:], g[k], round(s[k], 1)) for k in P])
