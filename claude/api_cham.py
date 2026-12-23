"""Cham thu bai mau Task 1 bang Claude thuong mai qua Claude CLI, co ghi token va chi phi.

python claude/api_cham.py <mo hinh> [so bai] [tran USD] [few]
CHI chay tren 32 bai mau. Gui di: de, ma da bo chu thich, ket qua chay. KHONG gui: ma bai, feedback, ten tep.
few: kem 31 bai mau con lai va diem cua chung (bo chinh bai dang cham va moi bai trung ma).
"""
import json, os, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from claude.build import DIMS, ROOT, SAMPLE, TESTS, load, rows  # noqa: E402
from claude.qwen_cham import MAX, SCHEMA, SYSTEM, evidence  # noqa: E402
from src.models.joint_llm import KINDS, SPEC, clean  # noqa: E402
ENV = {k: v for k, v in os.environ.items() if not k.startswith(('CLAUDE', 'ANTHROPIC'))}

def grade(model, x, code, run, shots=''):
    multi = x['exam_type'] == 'multi_problem'
    spec = SPEC[KINDS[x['exam_id']]] + (' Functions only, main is not needed. Weights P1=1, P2=4, P3=2, P4=3. If P1 is wrong the later parts normally earn nothing.' if multi else '')
    text = shots + f'TASK: {spec}\n\nEVIDENCE: {evidence(multi, run)}\n\nCODE:\n{clean(code)}\n\nGrade it.'
    t = time.time()
    with tempfile.TemporaryDirectory() as d:                                # thu muc rong: khong doc CLAUDE.md, khong cong cu
        r = subprocess.run(['claude', '-p', '--model', model, '--output-format', 'json', '--json-schema', json.dumps(SCHEMA), '--system-prompt', SYSTEM, '--tools', '',
            '--strict-mcp-config', '--setting-sources', '', '--safe-mode', '--no-session-persistence', '--max-budget-usd', '0.5'], input=text, capture_output=True, text=True, encoding='utf-8', cwd=d, env=ENV, timeout=240)
    try: o = json.loads(r.stdout)
    except ValueError: raise RuntimeError(f'CLI loi {r.returncode}: {(r.stderr or r.stdout)[:300]}')
    v = o.get('structured_output')
    if o.get('is_error') or not v: raise RuntimeError(f"khong co ket qua: {str(o.get('result'))[:300]}")
    p = [v[d] for d in DIMS]
    assert all(type(a) is int and 0 <= a <= m for a, m in zip(p, MAX))
    return {'hard': p, 'ky_vong': p, 'usd': o['total_cost_usd'], 'usage': o.get('modelUsage'), 'giay': round(time.time() - t, 1)}

def examples(key, code):
    g = {r['sample_id']: r['output']['rubric'] for r in load(SAMPLE / 'task1_grading.json')['samples']}
    out = [f"TASK: {SPEC[KINDS[x['exam_id']]]}\nEVIDENCE: {evidence(x['exam_type'] == 'multi_problem', load(TESTS / (k + '.json')))}\nCODE:\n{clean(c)}\nLECTURER GRADE: {json.dumps({d: g[k][d] for d in DIMS})}"
           for k, x, c in rows(SAMPLE, 1) if k != key and clean(c) != clean(code)]
    return 'Graded examples by the same lecturer. Follow the conventions you can infer from them.\n\n' + '\n\n---\n'.join(out) + '\n\n=== NOW GRADE THIS ONE ===\n'

def main(model, limit=32, cap=5., mode=''):
    f = ROOT / 'claude/qwen' / f'api_{model}{"_few" if mode else ""}.json'
    db = load(f) if f.exists() else {'model': model, 'cli': subprocess.run(['claude', '--version'], capture_output=True, text=True).stdout.strip(), 'bai': {}}
    todo, bad = [r for r in rows(SAMPLE, 1) if r[0] not in db['bai']][:limit], []
    def one(r):
        if sum(b['usd'] for b in db['bai'].values()) > cap: return bad.append('vuot tran chi phi')
        try: db['bai'][r[0]] = grade(model, r[1], r[2], load(TESTS / (r[0] + '.json')), examples(r[0], r[2]) if mode else '')
        except Exception as e: bad.append(f'{r[0]} {type(e).__name__}: {str(e)[:300]}')
    with ThreadPoolExecutor(6) as ex: list(ex.map(one, todo))
    f.write_text(json.dumps(db, indent=0), encoding='utf-8')
    b = db['bai'].values(); print(model, 'co', len(b), 'bai, loi', len(bad), bad[:3], 'USD %.4f' % sum(x['usd'] for x in b))

if __name__ == '__main__': main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 32, float(sys.argv[3]) if len(sys.argv) > 3 else 5., sys.argv[4] if len(sys.argv) > 4 else '')
