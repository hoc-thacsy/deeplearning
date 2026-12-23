"""Task 1 V3: chinh V15 theo nhom ket qua chay thu, muc diem lay tu hieu_chuan.py (cap nhom, khong theo ma bai).

Chay: python claude/task1_v3.py
"""
import hashlib, json, sys, collections as C
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from claude.build import BASE, BEST, OUT, PUBLIC, ROOT, SAMPLE, TESTS, by_id, grade, load, rows, task1  # noqa: E402
from claude.hieu_chuan import group  # noqa: E402
from src.quickcheck import grading, validate  # noqa: E402
NAME = 'Task1_v3'
P1_SAI = {1: (1, 1, 1, 0, 0, 0), 2: (1, 1, 1, 0, 0, 1), 3: (1, 1, 2, 1, 1, 1)}     # so cau P2-P4 lam that -> 3, 4, 7

def score(multi, src, run, old):
    new, why = task1(multi, src, run, old)
    if why and why != 'p1_im_lang': return new, why                                  # bai nam trong chu thich
    g, t = group(multi, src, run, bool(old['rubric']['compilable'])), old['total_score']
    q = run.get('tests') or []
    # Nguong 2/3: bai mau S208 dung 61% ca thu nhung chi duoc 7.
    if g.startswith(('M_dung_60_80', 'M_dung_80')) and q.count('ok') > 2 / 3 * len(q) and t < 9: return grade(1, 1, 4, 1, 1, 1), 'dung_tren_2_phan_3'
    if g == 'M_dung_het' and t < 10: return grade(1, 1, 4, 2, 1, 1), 'dung_het'
    if g == 'M_sai_het' and t in (3, 4): return grade(1, 1, 1, 0, 1, 1), 'chay_nhung_sai_het'
    if g == 'M_sai_het' and t == 2: return grade(1, 0, 0, 0, 1, 1), 'chay_nhung_sai_het'
    n = int(g.split('_')[3]) if why and g.startswith('N_P1_') and g.endswith('_cau') else 0
    if n: return grade(*P1_SAI[n]), 'p1_sai'
    return old, None

def main():
    run = lambda k: load(TESTS / (k + '.json'))
    p = BEST / BASE[1][0] / 'predictions.json'
    assert hashlib.sha256(p.read_bytes()).hexdigest().startswith(BASE[1][1])
    old, space = by_id(p), load(PUBLIC / 'label_space.json')
    got = {k: score(x['exam_type'] == 'multi_problem', s, run(k), old[k]) for k, x, s in rows(PUBLIC, 1)}
    out = [{'sample_id': k, 'output': v} for k, (v, _) in got.items()]
    assert len(out) == 328 and set(got) == set(old)
    validate(out, set(old), 1, {d['name']: d['range'][1] for d in space['rubric']['dimensions']}, space['taxonomy_error'])
    f = OUT / NAME / 'predictions.json'; f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    log = {k: [w, old[k]['total_score'], v['total_score']] for k, (v, w) in got.items() if w}
    (ROOT / 'claude/thay_doi_task1_v3.json').write_text(json.dumps(log, ensure_ascii=False, indent=1), encoding='utf-8')
    print(NAME, len(log), hashlib.sha256(f.read_bytes()).hexdigest()[:12], dict(C.Counter(w[0] for w in log.values())))
    for k, w in log.items(): print('  ', k, *w)
    gold = {r['sample_id']: r['output']['total_score'] for r in load(SAMPLE / 'task1_grading.json')['samples']}
    base = by_id(ROOT / 'results/runs/experiments/task1_v15/sample.json')
    s = {k: score(x['exam_type'] == 'multi_problem', c, run(k), base[k])[0]['total_score'] for k, x, c in rows(SAMPLE, 1)}
    print('mau', grading([gold[k] for k in gold], [s[k] for k in gold]), 'V15', grading([gold[k] for k in gold], [base[k]['total_score'] for k in gold]))

if __name__ == '__main__': main()
