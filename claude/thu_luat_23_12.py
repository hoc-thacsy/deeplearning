"""Thu 15 luat cap nhom tren bon lan hieu chuan (du, du2, an_v5, an_v45). Khong tao tep nop."""
import sys,json,collections as C,statistics as st
sys.path.insert(0,'.')
from claude.chinh_sach import *
from claude.build import by_id,OUT,DIMS
cur=by_id(OUT/'Task1_v4/predictions.json')
def get(f,cut=15):
  d=json.load(open(f'claude/hc_{f}.json'));lo=min(d['nang_luong']);w=[m for e,m in zip(d['nang_luong'],d['mau']) if e<lo+cut]
  return d,[y for m in w for y in m],w
ng=lambda *a:(lambda g:g.startswith(a))
def up(pre,a,b):return lambda g,t:b if g.startswith(pre) and not g.endswith('cokhong') and t==a else t
R={'A 80+ 9->10':up('M_dung_80',9,10),'B 60-80 9->10':up('M_dung_60_80',9,10),'C ca hai 9->10':up(('M_dung_80','M_dung_60_80'),9,10),
'D P1 3 cau 9->10':up('N_P1_dung_3_cau',9,10),'E 3 cau 8->9':up('N_P1_dung_3_cau',8,9),'F A+B+D':up(('M_dung_80','M_dung_60_80','N_P1_dung_3_cau'),9,10),
'G 10-40 tru 1':lambda g,t:t-1 if g=='M_dung_10_40' and t>4 else t,'H 40-60 7->8':up('M_dung_40_60',7,8),'I dinh dang 9->10':up('M_dinh_dang',9,10),
'J sai het 2->3':up('M_sai_het',2,3),'K P1 vang thieu 1->2':up('N_P1_vang_thieu',1,2),'L khong bd don 1->2':up('M_khong_bien_dich',1,2),'M het 10->9':up('M_dung_het',10,9),
'N P1 sai 1-2 cau 2->4':up(('N_P1_sai_1','N_P1_sai_2'),2,4),'O vang 2->3':up('M_vang',2,3)}
Z={}
for f in('du','du2','an_v5','an_v45'):
  d,Y,w=get(f,25);tot=[sum(a) for a in d['rubric']];Z[f]=(d,[[tot[z] for z in y] for y in Y[::max(1,len(Y)//250)]],len(w))
print({k:v[2] for k,v in Z.items()},{k:'%.4f'%judge([cur[i]['total_score'] for i in v[0]['ids']],v[1])[0] for k,v in Z.items()})
for n,fn in R.items():
  o=[];
  for k,(d,Y,_) in Z.items():
    x=[cur[i]['total_score'] for i in d['ids']];y=[fn(g,t) for g,t in zip(d['nhom'],x)];c=sum(a!=b for a,b in zip(x,y))
    D=[qwk(y,z)-qwk(x,z) for z in Y];o.append('%+.4f/%3.0f%%'%(st.mean(D),100*sum(a>0 for a in D)/len(D)))
  print(f'{n:24} n={c:2}',*o)
