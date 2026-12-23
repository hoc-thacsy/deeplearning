"""Task 1 V6 = V4 (public 0,9283), rieng de nhieu cau dung mot bang chinh sach cau tien quyet (ham gate). Khong theo ma bai.

Chay: python claude/task1_v6.py
"""
import collections as C, hashlib, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from claude.build import BASE, BEST, OUT, PUBLIC, ROOT, SAMPLE, TESTS, by_id, grade, load, rows  # noqa: E402
from claude.hieu_chuan import p1_state  # noqa: E402
from claude.task1_moi import done  # noqa: E402
from claude.task1_v4 import score as v4  # noqa: E402
from src.quickcheck import grading, validate  # noqa: E402
NAME = 'Task1_v6'

def gate(src, run, old):
    """Chinh sach cau tien quyet cua de nhieu cau. Cong P1 dong khi moi cach goi P1 deu vang loi, treo hoac thieu ham."""
    q, t = done(src), old['total_score']; n = len(q) if 2 in q else 0
    p2 = run['parts'].get('2') == 'ok'
    if p1_state(run) == 'het': return (grade(1, 1, 0, 0, 0, 0), 'cong_dong_du_bai') if n == 3 and t < 2 else (old, None)   # mau S106, S107: 2; S105, S113, S114: 1
    if n == 3: return (grade(1, 1, 3, 1, 1, 1), 'cong_mo_du_3_cau') if t < 8 else (old, None)                                # mau S102, S104, S112, S115: 9-10
    if n and p2: return (grade(1, 1, 2, 1, 1, 1), 'cong_mo_2_cau') if n == 2 and t < 7 else (grade(1, 1, 1, 1, 1, 1), 'cong_mo_1_cau') if n == 1 and t < 6 else (old, None)  # mau S101, S110: 8, 7; S108: 6
    if n and t == 1: return grade(1, 1, 0, 0, 0, 0), 'cong_mo_P2_hong'                                                       # khong co bai mau: giu muc 2 cua V4
    return old, None

def score(multi, src, run, old):
    if multi and run.get('parts') and run.get('compile', True): return gate(src, run, old)
    return v4(multi, src, run, old)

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
    (ROOT / 'claude/thay_doi_task1_v6.json').write_text(json.dumps(log, ensure_ascii=False, indent=1), encoding='utf-8')
    print(NAME, len(log), hashlib.sha256(f.read_bytes()).hexdigest()[:12], dict(C.Counter(w[0] for w in log.values())))
    for k, w in log.items(): print('  ', k, *w)
    gold = {r['sample_id']: r['output']['total_score'] for r in load(SAMPLE / 'task1_grading.json')['samples']}
    base = by_id(ROOT / 'results/runs/experiments/task1_v15/sample.json')
    s = {k: score(x['exam_type'] == 'multi_problem', c, run(k), base[k])[0]['total_score'] for k, x, c in rows(SAMPLE, 1)}
    print('mau', grading([gold[k] for k in gold], [s[k] for k in gold]), 'V15', grading([gold[k] for k in gold], [base[k]['total_score'] for k in gold]))

if __name__ == '__main__': main()
