"""Doc lai phieu Qwen2.5 7B da luu o vong 17 (khong goi mo hinh)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
def votes():
    from src.experiments.round17_judge import score
    from src.paths import RELEASE, SAMPLE
    return {'sample': score(SAMPLE), 'public': score(RELEASE)}
if __name__ == '__main__':
    import collections as C
    from claude.build import BEST, OUT, SAMPLE, by_id, load
    from claude.hieu_chuan import prepare
    v = votes(); g = {r['sample_id']: r['output']['total_score'] for r in load(SAMPLE / 'task1_grading.json')['samples']}
    print({k: len(x) for k, x in v.items()})
    for k, x in v['sample'].items(): print(k, 'that', g[k], 'phieu', x)
    ids, nhom, *_ = prepare(); cur = by_id(OUT / 'Task1_v5/predictions.json'); G = C.defaultdict(list)
    for k, h in zip(ids, nhom):
        if k in v['public']: G[h].append((round(sum(map(sum, v['public'][k])) / 2, 1), cur[k]['total_score']))
    for h, a in sorted(G.items()): print(h, len(a), sorted(a))
