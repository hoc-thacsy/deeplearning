"""Bo sinh 6 tep nop (2 luot x 3 task) tu Task1 V15, Task2 V13, Task3 V18b cua Codex.

Luat chung, tat dinh, khong nhac ma bai, khong goi LLM moi.
Task 1/2 chi doc ma nguon va ket qua chay thu; KHONG doc muc phan hoi hay feedback.
Task 3 doc target_feedback_level vi do la dau vao hop le cua task nay.
Chay: python claude/build.py
"""
import hashlib, json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.quickcheck import grading, validate  # noqa: E402

DATA = ROOT / 'data/public-test-cham-diem-phan-hoi-2-files'
SAMPLE, PUBLIC = DATA / 'sample_dataset/sample_dataset', DATA / 'public_test_release/public_test_release'
BEST, TESTS, OUT = ROOT / 'results/NOP_BAI/01_TOT_NHAT', ROOT / 'results/runs/rl/tests', ROOT / 'claude/NOP_BAI'
DIMS = ('compilable', 'io_format', 'logic', 'edge_case', 'complexity', 'code_quality')
BASE = {1: ('Task1_V15_0.9180', '1a077c1536b8'), 2: ('Task2_V13_0.3718', 'e1bb446a533e'), 3: ('Task3_V18b_0.5282', 'd59855d5380f')}
IO, STYLE, EDGE, FUNC, LOGIC, ALGO = 'Lỗi nhập/xuất', 'Lỗi style', 'Lỗi edge case', 'Lỗi hàm', 'Lỗi logic', 'Lỗi thuật toán'
FIVE, SEVEN = (1, 1, 1, 0, 1, 1), (1, 1, 2, 1, 1, 1)
PRAISE = 'Bài làm của em đạt yêu cầu chính của đề. Em tiếp tục phát huy nhé!'
SLOW = ('Kết quả đúng trên các ca đã thử. Điểm cần xem lại là độ hiệu quả: bài dùng vòng lặp lồng nhau nên số phép so sánh '
        'tăng nhanh khi dãy gần 10000 phần tử.')
HINT = ' Em thử ước lượng số phép so sánh ở kích thước lớn nhất rồi nghĩ cách giảm bớt.'

def load(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def by_id(p): return {r['sample_id']: r['output'] for r in load(p)}
def grade(*v): return {'rubric': dict(zip(DIMS, v)), 'total_score': sum(v)}
def code_only(s): return re.sub(r'/\*.*?\*/|//[^\n]*', '', s, flags=re.S)
def rows(root, task):
    name = {1: 'task1_grading', 2: 'task2_error_taxonomy', 3: 'task3_feedback'}[task]
    for r in load(root / (name + '.json'))['samples']:
        yield r['sample_id'], r['input'], (root / r['input']['code_file']).read_text(encoding='utf-8-sig', errors='replace')

def silent(multi, run, score):
    """Bi chan o P1 (tong 1) nhung ham doc tep chay xong, khong vang loi, khong treo."""
    return multi and score['total_score'] == 1 and isinstance((run.get('parts') or {}).get('1'), list)

def task1(multi, src, run, old, points=FIVE):
    if silent(multi, run, old): return grade(*points), 'p1_im_lang'
    if not multi and src.strip() and not code_only(src).strip():     # ca bai nam trong chu thich
        if old['rubric']['logic'] == 4: return grade(1, 1, 4, 2, 1, 1), 'chu_thich_dung'
        if old['total_score'] == 0: return grade(1, 0, 0, 0, 0, 1), 'chu_thich_do_dang'
    return old, None

def task2(multi, run, score, tags, second=False):
    if not multi and score['rubric']['logic'] == 4:                  # bai duoc coi la dung logic
        new = [t for t in tags if t in (IO, STYLE, EDGE)]
        if score['rubric']['io_format'] and IO in new: new.remove(IO)
        return new, 'logic_du_diem' if new != tags else None
    if second and silent(multi, run, score) and FUNC in tags and len(tags) > 1:
        return [t for t in tags if t != FUNC], 'p1_im_lang_bo_ham'
    return tags, None

def close(s, i, a, b):
    """Vi tri ngay sau dau dong khop voi s[i]."""
    n = 0
    for j in range(i, len(s)):
        n += (s[j] == a) - (s[j] == b)
        if n == 0: return j + 1
    return len(s)

def nested(src):
    """Co vong lap nam truc tiep trong than vong lap khac (khong tinh hai vong noi tiep)."""
    s = code_only(src)
    for m in re.finditer(r'\b(?:for|while)\s*\(', s):
        i = close(s, m.end() - 1, '(', ')')
        i += len(s[i:]) - len(s[i:].lstrip())
        if re.match(r'(?:for|while)\b', s[i:]): return True
        body = s[i:close(s, i, '{', '}')] if s[i:i + 1] == '{' else s[i:].split(';', 1)[0]
        if re.search(r'\b(?:for|while)\s*\(', body): return True
    return False

def task3(level, multi, uniq, src, score, run, old, second=False):
    if multi: return old, None
    tests, tags = run.get('tests') or [], old['taxonomy_error']
    if level.startswith('Level 1') and tags:
        good = score['total_score'] >= 8 or (tests and tests.count('ok') >= 0.6 * len(tests))
        if good or (second and tests and tests.count('ok') > 0):
            return {'taxonomy_error': [], 'feedback': PRAISE}, 'level1_khen'
    if second and not level.startswith('Level 1') and not tags and uniq and nested(src):
        return {'taxonomy_error': [ALGO], 'feedback': SLOW + (HINT if level.startswith('Level 3') else '')}, 'do_hieu_qua'
    return old, None

def main():
    run = lambda k: load(TESTS / (k + '.json'))
    space = load(PUBLIC / 'label_space.json')
    limits = {d['name']: d['range'][1] for d in space['rubric']['dimensions']}
    old = {}
    for t, (name, sha) in BASE.items():
        p = BEST / name / 'predictions.json'
        assert hashlib.sha256(p.read_bytes()).hexdigest().startswith(sha), 'Sai ban goc ' + name
        old[t] = by_id(p)
    files, log = {}, {}
    def put(name, t, results):
        files[name] = (t, {k: v for k, (v, _) in results.items()})
        log[name] = {k: why for k, (_, why) in results.items() if why}
    multi = lambda x: x['exam_type'] == 'multi_problem'
    for n, (points, second) in enumerate(((FIVE, False), (SEVEN, True)), 1):
        put(f'Task1_luot{n}', 1, {k: task1(multi(x), s, run(k), old[1][k], points) for k, x, s in rows(PUBLIC, 1)})
        r2 = {k: task2(multi(x), run(k), old[1][k], old[2][k]['taxonomy_error'], second) for k, x, s in rows(PUBLIC, 2)}
        put(f'Task2_luot{n}', 2, {k: ({'taxonomy_error': a}, b) for k, (a, b) in r2.items()})
        put(f'Task3_luot{n}', 3, {k: task3(x['target_feedback_level'], multi(x), x['exam_id'] == 'Class03-Midterm-2', s, old[1][k], run(k), old[3][k], second)
                                 for k, x, s in rows(PUBLIC, 3)})
    for name, (t, pred) in files.items():
        out = [{'sample_id': k, 'output': v} for k, v in pred.items()]
        assert len(out) == 328 and set(pred) == set(old[t])
        validate(out, set(old[t]), t, limits, space['taxonomy_error'])
        if t == 3: assert min(len(v['feedback']) for v in pred.values()) >= 50, 'Phan hoi qua ngan'
        p = OUT / name / 'predictions.json'; p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
        count = {w: list(log[name].values()).count(w) for w in sorted(set(log[name].values()))}
        print(name, 'doi', sum(pred[k] != old[t][k] for k in pred), count, hashlib.sha256(p.read_bytes()).hexdigest()[:12])
    (ROOT / 'claude/thay_doi.json').write_text(json.dumps(log, ensure_ascii=False, indent=1), encoding='utf-8')
    # Bai mau: luat rut tu chinh cac bai nay, KHONG phai danh gia doc lap.
    gold = {r['sample_id']: r['output'] for r in load(SAMPLE / 'task1_grading.json')['samples']}
    base = by_id(ROOT / 'results/runs/experiments/task1_v15/sample.json')
    g = [v['total_score'] for v in gold.values()]
    print('Mau V15', grading(g, [base[k]['total_score'] for k in gold]))
    for pts in (FIVE, SEVEN):
        c = {k: task1(multi(x), s, run(k), base[k], pts) for k, x, s in rows(SAMPLE, 1)}
        print('Mau', sum(pts), grading(g, [c[k][0]['total_score'] for k in gold]), {k: gold[k]['total_score'] for k in c if c[k][1]})
    # Uoc tinh QWK theo so bai P1 im lang that su duoc giang vien cho 7 (con lai 1). Mau so xap xi.
    a = [v['total_score'] for v in old[1].values()]; n = len(a)
    den = 2 * (sum(v * v for v in a) - sum(a) ** 2 / n)
    m = sum(w == 'p1_im_lang' for w in log['Task1_luot1'].values())
    for h in (0, .25, .5, .75, 1):
        print(f'ty le dung {h:.2f}:', *(f'muc {p} -> {0.9180 + m * (h * (36 - (7 - p) ** 2) - (1 - h) * (p - 1) ** 2) / den:.4f}' for p in (5, 7)))

if __name__ == '__main__': main()
