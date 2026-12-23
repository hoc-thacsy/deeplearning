"""Black-box contrast tests and independent fault controls, development only."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256

from src.grading.refined import write
from src.models.joint_llm import KINDS, PRIVATE
from src.paths import SAMPLE, RELEASE, RUNS
from src.probes.paired_boundary import compile_mode, sandbox, encode, classify
from src.probes.task1_recheck import grading_inputs
from src.quickcheck import require, read

OUT = RUNS / "experiments/contrast23"


def panel(kind):
    if kind == "name":
        for x,y in (("a","m"),("z","b"),("m","z"),("b","a")):
            for a,b in [(x,y),(x,y+"abc"),(x+"az",y),(x+"az",y+"abc"),
                        (x+y+"a",y+"abc"),(x+"zab",y+"abc"),
                        (x+"aaaz",y+"abc"),(x+"a"*8+"z",y+"abc"),
                        (x+"az",y+"abcdabcda"),(x+"a"*8+"z",y+"abcdabcda")]:
                yield (a,b)
    elif kind=="uniq":
        for a,b,c in [(3,1,2),(0,2,1),(-3,-7,-2),(10**9,-10**9,0)]:
            for seq in [(a,), (a,a), (a,b), (a,b,c), (a,a,b,c), (a,b,a,c), (a,b,c,a),
                        (a,b,c,b,a,b), (a,a,a,a,a), (a,c,b,c,c,a,a,a)]:
                yield seq
    elif kind=="arm":
        for n in (1,2,5,9,10,11,99,100,123,152,153,154,369,370,371,407,408,1633,1634,
                  1635,8208,9474,9475,54748,92727,93084,548834,1741725,4210818,9800817,
                  9926315,24678050,24678051,24678052,88593477,146511208,472335975,
                  912985153,999999999,10**9):
            yield n
    else:
        raise ValueError(kind)


def verdict(kind, x, text):
    if kind == "arm":
        correct = sum(int(c)**len(str(x)) for c in str(x))==x
        return "ok" if text.strip()==str(correct) else "wrong"
    if kind=="uniq":
        vals = text.split()
        for mode,target in (("sorted", sorted(set(x))), ("adjacent",[v for i,v in enumerate(x) if not i or v!=x[i-1]]),
                            ("last",[v for i,v in enumerate(x) if v not in x[i+1:]])):
            if target != list(dict.fromkeys(x)) and vals == list(map(str,[len(target),*target])):
                return mode
    return classify(kind,x,text)


def controls():
    """Labels describe the planted mechanism, not predictions of human annotation."""
    head = '#include <bits/stdc++.h>\nusing namespace std;\nint main(){\n'
    for kind,start,end,versions in [
        ("name", 'string a,b;cin>>a>>b;string r=a+b; for(int i=1;i<=a.size();++i) '
         'for(int j=1;j<=b.size();++j)r=min(r,a.substr(0,i)+b.substr(0,j));',
         'cout<<r;', [
          ("clean", ""), ("edge", 'if(a.size()==1) r=a;'),("edge",'if(b.size()==1) r=a+b;'),
          ("edge",'if(a.size()==10)r=a+b;'),("edge",'if(b.size()==10)r+=b.back();'),
          ("algorithm",'r=a+b;'),("algorithm",'r=a.substr(0,1)+b.substr(0,1);'),
          ("algorithm",'r=a+b.substr(0,1);'),("algorithm",'r=a.substr(0,1)+b;'),
          ("other",'r=b+a;'),("other",'r.pop_back();'),("other",'cout<<"Login: ";')]),
        ("uniq",'int n;cin>>n;vector<int>a(n),r;set<int>s; for(auto&x:a){cin>>x;if(s.insert(x).second)r.push_back(x);}',
         'cout<<r.size();for(auto x:r)cout<<" "<<x;', [
          ("clean", ""),("edge","if(n==1)r.clear();"),("edge","if(r.size()==1)r.clear();"),
          ("edge","if(s.count(-1000000000))r.clear();"),("edge","if(s.count(1000000000))r.clear();"),
          ("algorithm","sort(r.begin(),r.end());"),("algorithm","r=a;r.erase(unique(r.begin(),r.end()),r.end());"),
          ("algorithm","r.clear();for(int i=0;i<n;i++)if(find(a.begin()+i+1,a.end(),a[i])==a.end())r.push_back(a[i]);"),
          ("algorithm","sort(r.rbegin(),r.rend());"),("other","r.pop_back();"),
          ("other",'cout<<"Result: ";'),("other","r.push_back(a[0]);")]),
        ("arm","long long n;cin>>n;auto f=[&](int e){long long s=0;for(long long a=n;a;a/=10){"
         "long long t=1;for(int j=0;j<e;++j)t*=a%10;s+=t;}return s==n;};bool r=f(to_string(n).size());",
         'cout<<(r?"True":"False");', [
          ("clean",""),("edge","if(n<10)r=false;"),("edge","if(n==1)r=false;"),
          ("edge","if(n==1000000000)r=true;"),("edge","if(n>=100000000)r=false;"),
          ("algorithm","r=f(2);"),("algorithm","r=f(3);"),("algorithm","r=f(4);"),
          ("algorithm","r=f(1);"),("other","r=!r;"),("other",'cout<<"Result: ";'),
          ("other",'cout<<(r?"true":"false");return 0;')])]:
        for j,(label,mutation) in enumerate(versions):
            yield f"control_{kind}_{j}", kind, head+start+mutation+end+"}", label


def measure(job):
    key,kind,source,label=job
    runs=[]
    with TemporaryDirectory(dir="/tmp") as temp:
        path=Path(temp)
        (path/"main.cpp").write_text(source,encoding="utf8")
        for flag in ("-O0","-O2"):
            compile_mode(path,flag)
            values=[]
            for x in panel(kind):
                rc,out=sandbox(path,["./main"],str(x)+"\n" if kind=="arm" else encode(kind,x))
                values.append("failed" if rc else verdict(kind,x,out))
                if rc==124 or values.count("failed")>=2:
                    break
            runs.append(values)
    return key,dict(kind=kind,label=label,runs=runs,source=sha256(source.encode()).hexdigest())


def jobs():
    yield from controls()
    for folder in (SAMPLE, RELEASE):
        for key,exam,src in grading_inputs(folder):
            if exam["exam_type"]!="single_problem":
                continue
            probe=read(RUNS/"experiments/gcc11/rl/tests"/(key+".json"))
            if probe["compile"] and "time" not in probe["tests"]:
                yield key,KINDS[exam["exam_id"]],src,None


def run():
    require(not PRIVATE,"Public experiment only")
    cases=list(jobs())
    with ThreadPoolExecutor(4) as pool:
        data={}
        for k,r in pool.map(measure,cases):
            require(k not in data,"Duplicate")
            data[k]=r
            if len(data)%20==0:
                print(len(data),len(cases),flush=True)
    write(OUT/"observations.json",data)


if __name__=="__main__":
    run()
