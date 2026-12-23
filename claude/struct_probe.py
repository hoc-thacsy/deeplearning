"""Bien dich bai nhieu cau khi bo sung struct/thu vien ma de da cho. Chi bien dich, khong chay. WSL GCC 11."""
import json, os, re, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compile_probe import SETS, STD, ROOT, cc
def given(statement):
    """Lay dung cac struct trong de theo thu tu."""
    return re.findall(r'struct\s+(\w+)\s*\{(.*?)\}\s*;', statement, re.S)
def one(a):
    d, i, f, st = a
    s = open(d + f, encoding='utf-8-sig', errors='replace').read()
    c = re.sub(r'/\*.*?\*/|//[^\n]*', '', s, flags=re.S)
    miss = [(n, b) for n, b in given(st) if not re.search(r'\bstruct\s+%s\s*[{:]' % n, c)]
    pre = STD + ''.join('struct %s {%s};\n' % x for x in miss)
    # Loi thieu dau ; sau struct: chi ghi nhan rieng, khong tinh la bien dich duoc
    fixed = re.sub(r'(struct\s+\w+\s*\{[^{}]*\})(\s*)(?!\s*;)(?=\s*(?:struct|[A-Za-z/#]))', r'\1;\2', s)
    full = STD + ''.join('struct %s {%s};\n' % x for x in given(st))
    return i, {'ok': cc(s)[0], 'missing': [n for n, _ in miss], 'given': cc(s, pre=pre)[0], 'given_err': cc(s, pre=pre)[1:],
               'given_perm': cc(s, '-fpermissive', '-w', pre=pre)[0], 'semi': cc(fixed, pre=pre)[0],
               'full_dup': cc(s, pre=full)[0], 'npred': len(re.findall(r'\bprob[1-4]\s*\([^;{]*\)\s*\{', c))}
if __name__ == '__main__':
    jobs = []
    for d in SETS.values():
        ex = {e['exam_id']: e for e in json.load(open(d + 'exams.json', encoding='utf8'))['exams']}
        jobs += [(d, x['sample_id'], x['input']['code_file'], ex[x['input']['exam_id']]['statement']) for x in
                 json.load(open(d + 'task1_grading.json', encoding='utf8'))['samples'] if x['input']['exam_type'] == 'multi_problem']
    with ThreadPoolExecutor(14) as p: out = dict(p.map(one, jobs))
    json.dump(out, open(ROOT + '/claude/struct_probe.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
