"""Linux/WSL-only, C++11 probes. Never fall back to native unsandboxed execution."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
from pathlib import Path
import json
import re
import shutil
import subprocess
import tempfile
from contextlib import ExitStack
from joint_llm import PUBLIC, SAMPLE, KINDS, WORK, clean
from quickcheck import load, require

BWRAP = shutil.which('bwrap') or str(Path('runs/tools/usr/bin/bwrap').resolve())
LIMIT = 131072


def sandbox(folder, cmd, stdin="", compile=False):
    """Isolate the process tree. No project, home, host PID namespace or network."""
    options = [BWRAP,'--die-with-parent','--new-session','--unshare-all','--cap-drop','ALL',
               '--clearenv','--setenv','PATH','/usr/bin','--setenv','LC_ALL','C',
               '--ro-bind','/usr','/usr','--symlink','usr/lib','/lib','--symlink','usr/lib64','/lib64',
               '--symlink','usr/bin','/bin','--dev','/dev','--tmpfs','/tmp',
               '--bind' if compile else '--ro-bind',str(folder),'/job','--chdir','/job',
               '/usr/bin/prlimit','--core=0','--nofile=64',
               '--nproc=4096' if compile else '--nproc=1',
               '--as=805306368' if compile else '--as=134217728',
               '--cpu=8' if compile else '--cpu=1',
               '--fsize=8388608' if compile else '--fsize=131072','--']
    with tempfile.TemporaryFile() as out, ExitStack() as stack:
        fds=[]
        if not compile:
            # Give std::fstream a writable, ephemeral copy. The source CSV stays read-only.
            copies=[]
            for path in folder.glob("*.csv"):
                fd=stack.enter_context(path.open("rb")).fileno()
                fds.append(fd)
                copies.extend(["--file",str(fd),"/tmp/"+path.name])
            options[options.index("--chdir")+1]="/tmp"
            options[options.index("--chdir"):options.index("--chdir")]=copies
            cmd=["/job/main",*cmd[1:]]
        try:
            result = subprocess.run(options+cmd, input=stdin.encode(), stdout=out,
                                    stderr=subprocess.STDOUT, pass_fds=fds, timeout=20 if compile else 1.6)
            status = result.returncode
        except subprocess.TimeoutExpired:
            return 124, ""
        out.seek(0)
        msg = out.read(LIMIT).decode("utf-8","replace")
        if msg.startswith(('bwrap:', 'prlimit:')):
            raise RuntimeError(msg[:200])
        return status, msg


def build(folder, code, syntax=False):
    (folder/"main.cpp").write_text(code,encoding="utf-8")
    cmd = ["g++","-std=c++11","-O0","-w","-fmax-errors=3","main.cpp"]
    rc, msg = sandbox(folder,cmd+(["-fsyntax-only"] if syntax else ["-o","main"]),compile=True)
    if rc == 124 or "Killed signal" in msg:
        raise RuntimeError("compiler budget exceeded")
    return rc == 0,msg


def cases(kind):
    if kind == "arm":
        for n in [1634,123,153,7,10,370,371,407,100,8208,9474,9475,54748,548834,912985153,999999999,1000000000,
                  1,9,11,99,9473,92727,93084,1741725,24678050,472335975,100000001]:
            digits=str(n)
            yield digits+'\n',str(n==sum(int(c)**len(digits) for c in digits))
    if kind == "uniq":
        for arr in [[5,5,5,5,5],[2,1,2,4,1],[7],[0,-1,0,2,-1],[-10**9,10**9,-10**9],
                    [3,2,1],[2,2,2,1,1,1,2,2],[0,0,0,0],[4,1,4,3,7,1,4],
                    [1,5,3,7,2,3,2,5,2,6,5,6,5,7,2,3],
                    [1,2,3,4,4,4,4,5],list(range(120,0,-1))*2,[v%97-48 for v in range(10000)],
                    [0],[1,-1,0,-1,1,0,1],[-999,999,-999,1],[-1,-1,-1,2,2,-1],
                    [8,7,6,8,8,7,6,6,5,5,6,4,3],list(range(10000)),[3]*10000]:
            ref=list(dict.fromkeys(arr))
            yield str(len(arr))+"\n"+" ".join(map(str,arr))+"\n",str(len(ref))+" "+" ".join(map(str,ref))
    if kind == "name":
        for a,b in [("harry","potter"),("tom","riddle"),("a","a"),("ab","b"),("bbab","b"),("z","apple"),
                    ("anna","z"),("abc","a"),("baca","c"),("aaaa","aaa"),("baaa","b"),("zxy","y"),
                    ("baaaaaaaab","zzzzzzzzzz"),("aba","b"),("zzzy","z"),("aaaaz","b"),("cabc","b"),("abca","d"),
                    ("aaaaaaaaaa","z"),("jazz","ab"),("abbbba","b"),("a","z"),("zip","zebra"),
                    ("abc","bca"),("abcdefghij","k"),("zazaz","za"),("bebop","f"),("alfaa","alpha")]:
            yield a+" "+b+"\n", min(a[:i]+b[:j] for i in range(1,len(a)+1) for j in range(1,len(b)+1))


def check_single(folder, kind):
    results=[]
    for x,y in cases(kind):
        rc,out=sandbox(folder,["./main"],x)
        actual=" ".join(out.split())
        if rc in (124,-9,-24,137,152):
            results.append("time")
        elif rc:
            results.append("crash")
        elif actual==y:
            results.append("ok")
        elif actual.lower()==y.lower() or (y in ("True","False") and actual==str(int(y=="True"))):
            results.append("case")
        elif actual=="":
            results.append("silent")
        elif (actual.endswith(y) and actual!=y and
              re.search(r"[:=\s]$",actual[:-len(y)]) and
              (kind!="uniq" or re.search(r"[a-zA-Z:=]", actual[:-len(y)]))):
            results.append("format")
        else:
            results.append("wrong")
        if len(results)>=3 and results[-3:]==["time"]*3:
            break
    return results


def harness(kind, code, filename, names_only=False):
    # P1 evaluated on the supplied CSV and an unseen subset. P2-P4 tested independently.
    tree=kind=="tree"
    battle=kind=="battle"
    typ="Battle" if battle else "General"
    field="battle" if battle else "general"
    available=[n for n in range(1,5) if re.search(r"\bprob"+str(n)+r"\s*\([^)]*\)\s*\{",clean(code))]
    if 1 not in available:
        return "",[]
    calls=["1","5"] if tree else ["1","5","6","7"]
    body = '#define main student_main\n'+code+'\n#undef main\n#include <iostream>\n#include <string>\nusing namespace std;\nint main(int argc,char** argv){int id=argv[1][0]-48;\n'
    body+='if(id==1 || id>=5){int n=id==6?20:(id==7?5:0); string path=(id==1||id==6)?"'+filename+'":"small.csv";'
    body+=("auto a=prob1(path); n=a.size();" if tree else "auto a=prob1(path,n);")
    body+='int expected=(id==1||id==6)?20:5; cout<<"@N "<<n<<endl; if(n<=0||n>100)return 0;'
    if names_only:
        body+='for(int j=0;j<n && j<expected;j++)cout<<"@R "<<j<<"|"<<a[j].name<<endl;return 0;}return 0;}'
        return body,calls
    body+='for(int j=0;j<n && j<expected;j++){cout<<"@R "<<j<<"|"<<a[j].name<<"|"<<a[j].'
    if battle:
        body+='location<<"|"<<a[j].from_date<<"|"<<a[j].to_date<<"|"<<a[j].total_famous_generals<<endl;'
        body+='if(a[j].total_famous_generals>0)cout<<"@F "<<j<<"|"<<a[j].list_famous_generals[0]<<endl;'
    else:
        count="known_battles.size()" if tree else "total_known_battles"
        body+='nationality<<"|"<<a[j].born.year<<"|"<<a[j].death.year<<"|"<<a[j].'+count+'<<endl;'
        body+='if(a[j].'+count+'>0)cout<<"@F "<<j<<"|"<<a[j].known_battles[0]<<endl;'
    body+='}return 0;}\n'
    if not any(n in available for n in (2,3,4)):
        return body+'return 0;}',calls
    body+=('vector<General> a(5);' if tree else typ+' *a=new '+typ+'[5]();')
    body+='int yrs[]={1900,1800,1950,1850,1970};for(int j=0;j<5;j++){a[j].name=string(1,char(65+j));'
    if battle:
        body+='a[j].location="X";a[j].from_date="01-01-"+to_string(yrs[j]);a[j].to_date="02-02-"+to_string(yrs[j]);a[j].total_famous_generals=1;a[j].list_famous_generals=new string[1]{(j==2||j==4)?"keep":"gone"};'
    else:
        body+='a[j].nationality=(j==2||j==4)?"keep":"gone";a[j].born.day=a[j].born.month=a[j].death.day=a[j].death.month=1;a[j].born.era=a[j].death.era="AD";a[j].born.year=yrs[j];a[j].death.year=yrs[j]+(j==3?80:50);'
        if tree:
            body+='a[j].known_battles.push_back((j==2||j==4)?"keep":"gone");'
    body+="}\n"
    if tree:
        body+='auto dump=[](Node* root){auto walk=[](auto&& self,Node* x)->void{if(x){self(self,x->left);cout<<x->general.name;self(self,x->right);}};cout<<"@A ";walk(walk,root);cout<<endl;};'
        body=body.replace('auto walk=[](auto&& self,Node* x)->void','std::function<void(Node*)> walk=[&](Node* x)').replace('self(self,','walk(').replace('walk(walk,root)','walk(root)').replace('#undef main','#undef main\n#include <functional>')
    else:
        body+='auto dump=[](Node* x){cout<<"@A ";for(int j=0;x&&j<7;j++,x=x->next) cout<<x->'+field+'.name;cout<<endl;};'
    if 2 in available:
        calls.append("2")
        body+='if(id==2){Node* x=prob2('+('a' if tree else 'a,5')+');dump(x);return 0;}\n'
    if 3 in available or 4 in available:
        body+='Node *v[5];for(int j=0;j<5;j++){v[j]=new Node();v[j]->'+field+'=a[j];'
        body+=('v[j]->left=v[j]->right=nullptr;' if tree else 'v[j]->next=nullptr;')+'}Node *x=v[0];'
        body+=('x->left=v[1];x->right=v[2];v[1]->right=v[3];v[2]->right=v[4];' if tree else 'for(int j=0;j<4;j++)v[j]->next=v[j+1];')
    if 3 in available:
        calls.append("3")
        expr='prob3(x,"1800 AD")' if tree else ('prob3(x,"1850","1950")' if battle else 'prob3(x).name')
        body+='if(id==3){auto answer='+expr+';cout<<"@A "<<answer<<endl;return 0;}'
    if 4 in available:
        calls.append("4")
        body+='if(id==4){prob4(x,"'+("keep" if tree or battle else "gone")+'");dump(x);}'
    return body+'return 0;}',calls


def check_multi(folder, kind, code, csvfile):
    rows=list(csv.reader(csvfile.read_text(encoding="utf-8-sig").splitlines()))
    for name,n in [(csvfile.name,20),("small.csv",5)]:
        with (folder/name).open("w",newline="") as f:
            csv.writer(f,lineterminator="\n").writerows(rows[:n+1])
    h,ids=harness(kind,code,csvfile.name)
    if not h:
        return {"1":"absent"}
    ok,msg=build(folder,h)
    if not ok:
        # Signature variations in later functions must not be charged against P1.
        h=h.split("return 0;}\n",1)[0]+"return 0;}\n}"
        ok,msg=build(folder,h)
        ids=[item for item in ids if item in ("1","5","6","7")]
    result={}
    if not ok:
        h,ids=harness(kind,code,csvfile.name,names_only=True)
        ok,msg=build(folder,h)
        if not ok:
            return {"1":"unknown"}
        result["limited"]=True
    for opt in ids:
        rc,msg=sandbox(folder,["./main",opt])
        if rc:
            result[opt]="time" if rc in (124,-9,-24,137,152) else "crash"
            continue
        if opt in ("1","5","6","7"):
            expected=20 if opt in ("1","6") else 5
            allrows=rows[1:expected+1]
            parsed={int(i):v.split("|") for i,v in re.findall(r"@R (\d+)\|([^\n]*)",msg)}
            first=dict(re.findall(r"@F (\d+)\|([^\n]*)",msg))
            names=correct=0
            for j,r in enumerate(allrows):
                val=parsed.get(j,[])
                if not val or val[0]!=r[0]:
                    continue
                names+=1
                if kind=="battle":
                    parts=r[6].split(";")
                    ref=r[:4]+[str(len(parts))]
                else:
                    parts=r[4].split("|")
                    ref=r[:2]+[str(int(x.split("-")[2].split()[0])) for x in r[2:4]]+[str(len(parts))]
                correct+=int(val==ref and first.get(str(j))==parts[0])
            result[opt]=[int("@N "+str(expected)+"\n" in msg),round(names/expected,3),round(correct/expected,3)]
        else:
            expected={"2":"BDACE" if kind=="tree" else "ABCDE",
                      "3":{"tree":"1","battle":"3","list":"D"}[kind],"4":"CE"}[opt]
            result[opt]="ok" if "@A "+expected+"\n" in msg else "wrong"
    return result


def probe(item):
    k,kind,code,csvfile=item
    out=WORK/"tests"/(k+".json")
    if out.exists() and json.loads(out.read_text()).get('revision')==4:
        return
    with tempfile.TemporaryDirectory(dir="/tmp") as tmp:
        folder=Path(tmp)
        multi=kind in ("list","tree","battle")
        ok,msg=build(folder,code,syntax=multi)
        result={"compile":ok,"kind":kind,"revision":4}
        if not ok:
            match=re.search(r"main\.cpp:(\d+):\d+: (?:fatal )?error: (.*)",msg)
            result["line"]=int(match[1]) if match else None
            result["err"]=match[2][:140] if match else "link"
        if ok and multi:
            result["parts"]=check_multi(folder,kind,code,csvfile)
        if ok and not multi:
            result["tests"]=check_single(folder,kind)
        out.write_text(json.dumps(result))


def main():
    require(Path(BWRAP).is_file(),"Need bubblewrap on Linux")
    parser=argparse.ArgumentParser()
    parser.add_argument("--workers",type=int,default=6)
    args=parser.parse_args()
    (WORK/"tests").mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir="/tmp") as t:
        folder=Path(t)
        require(build(folder,'#include<iostream>\nint main(){std::cout<<42;}')[0],"compiler")
        require(sandbox(folder,["./main"])==(0,"42"),"sandbox")
    items=[]
    for root in (SAMPLE,PUBLIC):
        exams,_,_,tables,files=load(root)
        for k,c in files.items():
            e=exams[tables[0][k]["input"]["exam_id"]]
            csvfile=PUBLIC/"data_files"/(e.get("data_file") or "50-best-european-generals-cleaned-first-20.csv")
            items.append((k,KINDS[e["exam_id"]],c,csvfile))
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        for i,_ in enumerate(pool.map(probe,items),1):
            if i%40==0:
                print(i,flush=True)


if __name__=="__main__":
    main()
