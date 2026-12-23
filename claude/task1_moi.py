"""Task 1 ban moi: diem bai nhieu cau theo cac cau da lam that, khi P1 sai nhung khong vang loi.

Chi doc ma nguon va ket qua chay thu. Khong doc feedback, muc phan hoi hay nhan Task 2/3. Khong nhac ma bai.
Chay: python claude/task1_moi.py
"""
import hashlib, itertools, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from claude.build import (BASE, BEST, OUT, PUBLIC, ROOT, SAMPLE, TESTS, by_id, close, code_only, grade, load, rows, silent, task1)
from src.quickcheck import grading, validate  # noqa: E402

# So cau lam that -> rubric. Lay tu 6 bai mau co P1 khong vang loi: {2}=6; {2,4}=7; {2,3,4}=9,9,9,10.
FULL = {1: (1, 1, 1, 1, 1, 1), 2: (1, 1, 2, 1, 1, 1), 3: (1, 1, 4, 1, 1, 1)}
# Ban than trong: lui 1-2 diem ve phia muc cu vi bang chung it.
SAFE = {1: (1, 1, 1, 0, 0, 1), 2: (1, 1, 1, 1, 1, 1), 3: (1, 1, 3, 1, 1, 1)}

def body(code, name):
    m = re.search(r'\b%s\s*\([^;{}]*\)\s*\{' % name, code)
    return code[m.end():close(code, m.end() - 1, '{', '}') - 1] if m else ''

def done(src):
    """Cac cau P2-P4 co lam that. P2 phai co vong lap hoac de quy vi can dung ca danh sach/cay."""
    code, out = code_only(src), []
    for q in (2, 3, 4):
        t = re.sub(r'\breturn\b[^;]*;', '', body(code, f'prob{q}'))
        if len(re.sub(r'\s', '', t)) > 25 and (q != 2 or re.search(r'\b(?:for|while|prob2)\b', t)): out.append(q)
    return out

def score(multi, src, run, old, table, passed=False):
    new, why = task1(multi, src, run, old)
    if why != 'p1_im_lang' and why: return new, why                 # bai nam trong chu thich
    if not multi: return old, None
    q = done(src)
    if silent(multi, run, old):
        return (grade(*table[len(q)]), f'p1_im_lang_{len(q)}_cau') if 2 in q else (old, None)
    if passed and isinstance((run.get('parts') or {}).get('1'), list) and len(q) == 3 and 1 < old['total_score'] < 8:
        return grade(*SAFE[3]), 'qua_p1_du_3_cau'
    return old, None

def main():
    run = lambda k: load(TESTS / (k + '.json'))
    name, sha = BASE[1]
    p = BEST / name / 'predictions.json'
    assert hashlib.sha256(p.read_bytes()).hexdigest().startswith(sha)
    old, space = by_id(p), load(PUBLIC / 'label_space.json')
    limits = {d['name']: d['range'][1] for d in space['rubric']['dimensions']}
    gold = {r['sample_id']: r['output'] for r in load(SAMPLE / 'task1_grading.json')['samples']}
    base = by_id(ROOT / 'results/runs/experiments/task1_v15/sample.json')
    a = [v['total_score'] for v in old.values()]
    den = 2 * (sum(v * v for v in a) - sum(a) ** 2 / len(a))
    log = {}
    for tag, table, passed in (('Task1_moi_luot1', SAFE, False), ('Task1_moi_luot2', FULL, True)):
        got = {k: score(x['exam_type'] == 'multi_problem', s, run(k), old[k], table, passed) for k, x, s in rows(PUBLIC, 1)}
        out = [{'sample_id': k, 'output': v} for k, (v, _) in got.items()]
        assert len(out) == 328 and set(got) == set(old)
        validate(out, set(old), 1, limits, space['taxonomy_error'])
        f = OUT / tag / 'predictions.json'; f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
        log[tag] = {k: [why, old[k]['total_score'], v['total_score']] for k, (v, why) in got.items() if why}
        print(tag, len(log[tag]), hashlib.sha256(f.read_bytes()).hexdigest()[:12]); [print('  ', k, *v) for k, v in log[tag].items()]
        s = {k: score(x['exam_type'] == 'multi_problem', c, run(k), base[k], table, passed)[0]['total_score'] for k, x, c in rows(SAMPLE, 1)}
        print('   mau (khong doc lap)', grading([gold[k]['total_score'] for k in gold], [s[k] for k in gold]))
        # Moi bai bi chan: dung (giang vien cho 6/7/9) hoac sai (that su 1). Khong doi cac bai khac.
        it = [(int(w[0].split('_')[3]), w[2]) for w in log[tag].values() if w[0].startswith('p1_im')]
        res = {}
        for r in itertools.product((0, 1), repeat=len(it)):
            d = sum((sum(FULL[n]) - 1) ** 2 - (sum(FULL[n]) - v) ** 2 if ok else -(v - 1) ** 2 for ok, (n, v) in zip(r, it))
            res.setdefault(sum(r), []).append(0.9180 + d / den)
        for n, q in sorted(res.items()):
            print(f'   dung {n}/{len(it)}: {min(q):.4f} - {max(q):.4f}, dat 0,9344: {sum(v >= .93435 for v in q)}/{len(q)} truong hop')
    print('Mau P1 khong vang loi:', {k: (done(s), gold[k]['total_score']) for k, x, s in rows(SAMPLE, 1)
          if x['exam_type'] == 'multi_problem' and isinstance((run(k).get('parts') or {}).get('1'), list)})
    (ROOT / 'claude/thay_doi_task1_moi.json').write_text(json.dumps(log, ensure_ascii=False, indent=1), encoding='utf-8')

if __name__ == '__main__': main()
