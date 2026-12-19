"""Paired C++ controls for the sandbox and probes. No student submissions are used."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from src.paths import RUNS
from src.probes.detail_probes import single
from src.probes.probe_cpp import check_multi
from src.quickcheck import require

PRELUDE="""
#include <iostream>
#include <string>
#include <vector>
#include <set>
#include <algorithm>
using namespace std;
"""
SINGLE={
    "arm":("""
int main(){
    long long n; cin>>n;
    auto digits=to_string(n);
    long long sum=0;
    for(char c:digits) {
        long long p=1;
        for(int j=0;j<(int)digits.size();j++) p*=c-'0';
        sum+=p;
    }
    cout<<(sum==n?"True":"False");
}""","j<(int)digits.size()","j<3","false_negative"),
    "uniq":("""
int main(){
    int n,x; cin>>n;
    vector<int> result; set<int> seen;
    while(n-- && cin>>x) if(seen.insert(x).second) result.push_back(x);
    cout<<result.size();
    for(int v:result) cout<<" "<<v;
}""","cout<<result.size();","sort(result.begin(),result.end()); cout<<result.size();","order"),
    "name":("""
int main(){
    string a,b; cin>>a>>b;
    string id=a.substr(0,1);
    for(int i=1;i<(int)a.size() && a[i]<b[0];i++) id+=a[i];
    cout<<id<<b[0];
}""","a[i]<b[0]","a[i]<=b[0]","excess_prefix")
}
# P1 is deliberately empty in both versions. Only the independent P3 result changes.
GENERAL="""
struct Date { int day,month,year; string era; };
struct General {
    string name,nationality;
    Date born,death;
    int total_known_battles;
    vector<string> known_battles;
};
"""
MULTI={
    "list":(GENERAL+"""
struct Node { General general; Node* next; };
General* prob1(string file,int &n){n=0;return nullptr;}
General prob3(Node* p){
    General best=p->general;
    for(;p;p=p->next){
        General cur=p->general;
        if(cur.death.year-cur.born.year>best.death.year-best.born.year) best=cur;
    }
    return best;
}""",">best.","<best."),
    "tree":(GENERAL+"""
struct Node {General general; Node *left,*right;};
vector<General> prob1(string file){return {};}
int prob3(Node* p,string target){
    if(!p) return 0;
    Date d=p->general.born;
    return int(to_string(d.year)+" "+d.era==target)
        +prob3(p->left,target)+prob3(p->right,target);
}""","+prob3(p->left,target)",""),
    "battle":("""
struct Battle {
    string name,location,from_date,to_date;
    int total_famous_generals;
    string *list_famous_generals;
};
struct Node {Battle battle; Node* next;};
Battle* prob1(string file,int &n){n=0;return nullptr;}
int prob3(Node* p,string start,string end){
    int count=0;
    for(;p;p=p->next) {
        string year=p->battle.from_date.substr(6);
        if(year>=start && year<=end) count++;
    }
    return count;
}""","year>=start","year>start")
}


def run():
    result={}
    for kind,(code,old,new,symptom) in SINGLE.items():
        result[kind]=[]
        for bad,body in enumerate((code,code.replace(old,new))):
            with TemporaryDirectory(dir="/tmp") as tmp:
                checks=single(Path(tmp),PRELUDE+body,kind)["checks"]
            failures=[bug for bug,_ in checks if bug!="ok"]
            require(symptom in failures if bad else not failures,kind+" failed paired test")
            result[kind].append(dict(tests=len(checks),failed=len(failures)))
    for kind,(code,old,new) in MULTI.items():
        result[kind]=[]
        for bad,body in enumerate((code,code.replace(old,new))):
            with TemporaryDirectory(dir="/tmp") as tmp:
                src=Path(tmp)/"fixture.csv"
                src.write_text("name,field\n"+"sample,value\n"*20)
                parts=check_multi(Path(tmp),kind,PRELUDE+body,src)
            require(parts.get("1")==[0,0,0] and parts.get("3")==("wrong" if bad else "ok"),
                    kind+" P1/P3 isolation failed")
            result[kind].append(parts["3"])
    path=RUNS / "task2_joint/synthetic.json"
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(result,indent=2))
    print(result)


if __name__=="__main__":
    run()
