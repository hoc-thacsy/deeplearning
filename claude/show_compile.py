import json,collections as C
r=json.load(open('compile_probe.json',encoding='utf8'))
p={x['sample_id']:x['output'] for x in json.load(open('../results/NOP_BAI/01_TOT_NHAT/Task1_V15_0.9180/predictions.json'))}
gold={x['sample_id']:x['output'] for x in json.load(open('../data/public-test-cham-diem-phan-hoi-2-files/sample_dataset/sample_dataset/task1_grading.json',encoding='utf8'))['samples']}
print('sample mismatch',[(i,v['ok'],gold[i]['total_score']) for i,v in r.items() if i in gold and v['ok']!=bool(gold[i]['rubric']['compilable'])])
c=C.defaultdict(C.Counter)
for i,v in r.items():
  if i in p:
    e=i.rsplit('-',1)[0]; c[e]['n']+=1
    if not v['ok']:
      for k in('prelude','permissive','both','cpp17'): c[e][k]+=v[k]
      c[e]['fail']+=1
      print(i,p[i]['total_score'],[k for k in('prelude','permissive','both','cpp17') if v[k]],v['nerr'],v['err'][:2])
    if v['ok']!=bool(p[i]['rubric']['compilable']): c[e]['diff_v15']+=1
for e in c:print(e,dict(c[e]))
