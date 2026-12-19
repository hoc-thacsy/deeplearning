"""Sandbox controls for the supplementary multi-problem test drivers."""
from src.paths import RUNS
from src.probes.probe_task1_v4 import driver, execute
from src.quickcheck import require
from src.grading.refined import write

HEADER = """
#include <string>
#include <vector>
using namespace std;
struct Date { int day, month, year; string era; };
struct General { string name, nationality; Date born,death; MEMBERS };
struct Battle {
  string name, location, from_date, to_date;
  int total_famous_generals;
  string *list_famous_generals;
};
"""
LIST = """
struct Node { TYPE FIELD; Node *next; };
Node* prob2(TYPE *a,int n) {
    Node *x=nullptr;
    for(int i=n-1;i>=0;--i) x=new Node{a[i],x};
    return x;
}
void prob4(Node *&x,string label) {
    Node **slot=&x;
    while(*slot) {
        if(COND) *slot=(*slot)->next;
        else slot=&(*slot)->next;
    }
}
"""
TREE = """
struct Node { General general; Node *left, *right; };
Node* prob2(vector<General> a) {
    Node *x=nullptr;
    for(auto g:a){
        Node **p=&x;
        while(*p) p=g.born.year < (*p)->general.born.year ? &(*p)->left : &(*p)->right;
        *p=new Node{g,nullptr,nullptr};
    }
    return x;
}
int prob3(Node *x,string born) {
    if(!x) return 0;
    return (to_string(x->general.born.year)+" AD"==born)+prob3(x->left,born)+prob3(x->right,born);
}
void prob4(Node *&x,string label) {
    if(!x)return;
    prob4(x->left,label);
    prob4(x->right,label);
    if(x->general.known_battles[0]==label)return;
    Node *l=x->left,*r=x->right;
    if(!r){x=l;return;}
    Node **s=&r;
    while((*s)->left)s=&(*s)->left;
    x=*s;
    *s=x->right;
    x->left=l;
    x->right=r;
}
"""


def control(kind):
    header = HEADER.replace("MEMBERS","vector<string> known_battles;" if kind=="tree" else
                            "int total_known_battles;string *known_battles;")
    if kind=="tree":
        return header + TREE
    if kind=="list":
        source=LIST.replace("TYPE","General").replace("FIELD","general")
        return header+source.replace("COND","(*slot)->general.nationality==label")+"""
General prob3(Node *x){
    General best=x->general;
    for(;x;x=x->next){
        General g=x->general;
        if(g.death.year-g.born.year>best.death.year-best.born.year)best=g;
    }
    return best;
}
"""
    source=LIST.replace("TYPE","Battle").replace("FIELD","battle")
    return header+source.replace("COND","(*slot)->battle.list_famous_generals[0]!=label")+"""
int prob3(Node *x,string lo,string hi){
    int count=0;
    for(;x;x=x->next){
        string y=x->battle.from_date.substr(6);
        count+=lo<=y && y<=hi;
    }
    return count;
}
"""


def main():
    report = {}
    for kind in ("list","tree","battle"):
        for p in "234":
            code,answers=driver(control(kind),kind,p)
            results=execute(code,answers)
            require(results==["ok"]*len(answers),f"Control failed {kind} {p} {results}")
            report[kind+p]=len(answers)
    for kind in ("list","tree"):
        source=control(kind).replace("day, month, year","day, month_value, year")
        # A distant alternative name must not cause an unrestricted rewrite.
        code,answers=driver(source,kind,"2")
        require(execute(code,answers)==["unsupported"],"Adapter too permissive")
    source=control("list").replace("day, month, year","day, monthh, year")
    meta={}
    results=execute(*driver(source,"list","2"),metadata=meta)
    require(meta.get("adapted") and results==["ok"]*5,"Near-spelling adapter test")
    wrong=control("list").replace("i=n-1;i>=0;--i","i=0;i<n;++i")
    require(execute(*driver(wrong,"list","2"))==["wrong","ok","wrong","wrong","wrong"],"Order control")
    write(RUNS / "v10/controls.json",report)
    print(report,flush=True)


if __name__=="__main__":
    main()
