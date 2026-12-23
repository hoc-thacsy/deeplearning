"""Task 1 V4: ban rut gon cua V3 sau khi co du chi so cua luot 0,9218. Luat theo nhom, khong theo ma bai.

Chay: python claude/task1_v4.py
"""
import collections as C, hashlib, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from claude.build import BASE, BEST, OUT, PUBLIC, ROOT, SAMPLE, TESTS, by_id, grade, load, rows, silent, task1  # noqa: E402
from claude.hieu_chuan import group  # noqa: E402
from src.quickcheck import grading, validate  # noqa: E402
NAME = 'Task1_v4'

def score(multi, src, run, old):
    new, why = task1(multi, src, run, old)
    if why == 'chu_thich_dung': return new, why
    g, t, q = group(multi, src, run, bool(old['rubric']['compilable'])), old['total_score'], run.get('tests') or []
    if multi and g.startswith('N_P1_') and g.endswith('_cau'):                      # P1 khong vang loi
        n = int(g.split('_')[3])
        if n == 3 and t < 8: return grade(1, 1, 3, 1, 1, 1), 'du_3_cau'             # mau: 9, 9, 9, 10
        if n in (1, 2) and silent(multi, run, old): return grade(1, 1, 0, 0, 0, 0), 'p1_sai_lam_do'
    if g.startswith(('M_dung_60_80', 'M_dung_80')) and q.count('ok') > 2 / 3 * len(q) and t < 9: return grade(1, 1, 4, 1, 1, 1), 'dung_tren_2_phan_3'
    if g == 'M_dung_het' and t < 10: return grade(1, 1, 4, 2, 1, 1), 'dung_het'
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
    (ROOT / 'claude/thay_doi_task1_v4.json').write_text(json.dumps(log, ensure_ascii=False, indent=1), encoding='utf-8')
    print(NAME, len(log), hashlib.sha256(f.read_bytes()).hexdigest()[:12], dict(C.Counter(w[0] for w in log.values())))
    for k, w in log.items(): print('  ', k, *w)
    gold = {r['sample_id']: r['output']['total_score'] for r in load(SAMPLE / 'task1_grading.json')['samples']}
    base = by_id(ROOT / 'results/runs/experiments/task1_v15/sample.json')
    s = {k: score(x['exam_type'] == 'multi_problem', c, run(k), base[k])[0]['total_score'] for k, x, c in rows(SAMPLE, 1)}
    print('mau', grading([gold[k] for k in gold], [s[k] for k in gold]), 'V15', grading([gold[k] for k in gold], [base[k]['total_score'] for k in gold]))

if __name__ == '__main__': main()
