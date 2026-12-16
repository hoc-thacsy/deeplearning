"""Synthetic C++ programs with known, verified faults for Task 2 (no student code is used).

Pipeline (run inside WSL, same Bubblewrap sandbox as the real submissions):
  1. Independent correct seed programs for all six exam kinds (several styles per kind).
  2. Deliberate single-fault mutations, plus pairs of faults for multi-label examples.
  3. Compile and run every program with the exact probes used for real submissions
     (probe_cpp, detail_probes, task2_warnings), so features are computed the same way.
  4. Keep a variant only if its evidence differs from its seed's (the fault is observable).
  5. Store labels by construction, the group (seed id) for grouped splits, and the evidence.

Label conventions follow the instructors' own wording on the 32 sample submissions, e.g.
infinite loop -> logic + loop (S106, S107), stoi failure in P1 -> function (S113, S114),
fixed file name or size -> hard-code (S108, S112), placeholder `return;` -> compile only (S109),
assuming n is given -> logic (S110). These conventions are a design choice and are reported.

Usage (WSL):  python3 -u synthetic_data_generator.py [--pairs 6] [--workers 6]
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import random
import re
import tempfile

OUT = Path("runs/v5/synthetic")
DATA = Path("public-test-cham-diem-phan-hoi-2-files/public_test_release/public_test_release/data_files")
CSV = {"list": "50-best-european-generals-cleaned-first-20.csv",
       "tree": "50-best-european-generals-cleaned-first-20.csv",
       "battle": "50-european-battles-first-20.csv"}
NAMES = ["Lỗi biên dịch", "Lỗi nhập/xuất", "Lỗi logic", "Lỗi vòng lặp", "Lỗi mảng/chuỗi",
         "Lỗi hàm", "Lỗi edge case", "Lỗi thuật toán", "Lỗi hard-code", "Lỗi style"]
COMPILE, IO, LOGIC, LOOP, ARRAY, FUNC, EDGE, ALGO, HARD, STYLE = range(1, 11)
UNUSED = "int unused_a=0, unused_b=1, unused_c=2, unused_d=3;"

# ------------------------------------------------------------------ single-problem seeds
ARM_A = r"""#include <iostream>
using namespace std;
long long power(long long b,int e){ long long r=1; for(int i=0;i<e;i++) r*=b; return r; }
int countDigits(long long n){ int c=0; while(n>0){ c++; n/=10; } return c; }
bool isArmstrong(long long n){
    int d=countDigits(n);
    long long sum=0, t=n;
    while(t>0){ sum+=power(t%10,d); t/=10; }
    return sum==n;
}
int main(){
    long long n; cin>>n;
    if(isArmstrong(n)) cout<<"True"; else cout<<"False";
    return 0;
}
"""
ARM_B = r"""#include <iostream>
#include <string>
using namespace std;
int main(){
    string s; cin>>s;
    int d=s.length();
    long long total=0;
    for(int i=0;i<d;i++){
        long long p=1;
        for(int j=0;j<d;j++) p=p*(s[i]-'0');
        total=total+p;
    }
    long long n=0;
    for(int i=0;i<d;i++) n=n*10+(s[i]-'0');
    if(total==n) cout<<"True"<<endl;
    else cout<<"False"<<endl;
    return 0;
}
"""
ARM_C = r"""#include <iostream>
using namespace std;
int digits(long long n){ return n<10?1:1+digits(n/10); }
long long ipow(long long b,int e){ return e==0?1:b*ipow(b,e-1); }
long long armSum(long long n,int e){ return n==0?0:ipow(n%10,e)+armSum(n/10,e); }
int main(){
    long long n; cin>>n;
    cout<<(armSum(n,digits(n))==n?"True":"False");
    return 0;
}
"""
UNIQ_A = r"""#include <iostream>
using namespace std;
int a[10005], b[10005];
int main(){
    int n; cin>>n;
    for(int i=0;i<n;i++) cin>>a[i];
    int m=0;
    for(int i=0;i<n;i++){
        bool seen=false;
        for(int j=0;j<m;j++) if(b[j]==a[i]){ seen=true; break; }
        if(!seen){ b[m]=a[i]; m++; }
    }
    cout<<m;
    for(int i=0;i<m;i++) cout<<" "<<b[i];
    cout<<endl;
    return 0;
}
"""
UNIQ_B = r"""#include <iostream>
#include <vector>
using namespace std;
bool contains(const vector<int>& v,int x){
    for(size_t i=0;i<v.size();i++) if(v[i]==x) return true;
    return false;
}
int main(){
    int n; cin>>n;
    vector<int> res;
    for(int i=0;i<n;i++){ int x; cin>>x; if(!contains(res,x)) res.push_back(x); }
    cout<<res.size();
    for(size_t i=0;i<res.size();i++) cout<<" "<<res[i];
    cout<<"\n";
    return 0;
}
"""
UNIQ_C = r"""#include <iostream>
using namespace std;
int main(){
    int n; cin>>n;
    int* a=new int[n];
    for(int i=0;i<n;i++) cin>>a[i];
    for(int i=0;i<n;i++){
        for(int j=i+1;j<n;){
            if(a[j]==a[i]){
                for(int k=j;k<n-1;k++) a[k]=a[k+1];
                n--;
            } else j++;
        }
    }
    cout<<n;
    for(int i=0;i<n;i++) cout<<" "<<a[i];
    delete[] a;
    return 0;
}
"""
NAME_A = r"""#include <iostream>
#include <string>
using namespace std;
int main(){
    string a,b; cin>>a>>b;
    string r="";
    r+=a[0];
    for(int i=1;i<(int)a.size();i++){
        if(a[i]<b[0]) r+=a[i];
        else break;
    }
    r+=b[0];
    cout<<r<<endl;
    return 0;
}
"""
NAME_B = r"""#include <iostream>
#include <string>
using namespace std;
string best(string a,string b){
    string res=a+b;
    for(int i=1;i<=(int)a.size();i++)
        for(int j=1;j<=(int)b.size();j++){
            string c=a.substr(0,i)+b.substr(0,j);
            if(c<res) res=c;
        }
    return res;
}
int main(){
    string first,last; cin>>first>>last;
    cout<<best(first,last);
    return 0;
}
"""
NAME_C = r"""#include <iostream>
#include <cstring>
using namespace std;
int main(){
    char a[16],b[16],r[32];
    cin>>a>>b;
    int k=0;
    r[k++]=a[0];
    int i=1;
    while(a[i]!='\0' && a[i]<b[0]){ r[k++]=a[i]; i++; }
    r[k++]=b[0];
    r[k]='\0';
    cout<<r;
    return 0;
}
"""

# ------------------------------------------------------------------ multi-problem seeds
LIST_HEAD = r"""#include <iostream>
#include <fstream>
#include <sstream>
#include <string>
using namespace std;
struct Date { int day, month, year; string era; };
struct General {
    string name, nationality;
    Date born, death;
    int total_known_battles;
    string* known_battles;
};
struct Node { General general; Node* next; };
"""
LIST_A = LIST_HEAD + r"""
Date toDate(string s){
    Date d;
    stringstream ss(s);
    string part;
    getline(ss,part,'-'); d.day=stoi(part);
    getline(ss,part,'-'); d.month=stoi(part);
    getline(ss,part,' '); d.year=stoi(part);
    getline(ss,part); d.era=part;
    return d;
}
General* prob1(string filename, int& n){
    ifstream fin(filename);
    string line;
    n=0;
    getline(fin,line);
    while(getline(fin,line)) if(line!="") n++;
    fin.close();
    General* g=new General[n];
    ifstream in(filename);
    getline(in,line);
    for(int i=0;i<n;i++){
        getline(in,line);
        stringstream ss(line);
        string f[9];
        for(int k=0;k<9;k++) getline(ss,f[k],',');
        g[i].name=f[0];
        g[i].nationality=f[1];
        g[i].born=toDate(f[2]);
        g[i].death=toDate(f[3]);
        int cnt=1;
        for(size_t k=0;k<f[4].size();k++) if(f[4][k]=='|') cnt++;
        g[i].total_known_battles=cnt;
        g[i].known_battles=new string[cnt];
        stringstream bs(f[4]);
        for(int k=0;k<cnt;k++) getline(bs,g[i].known_battles[k],'|');
    }
    return g;
}
Node* prob2(General* generals, int n){
    Node* head=nullptr; Node* tail=nullptr;
    for(int i=0;i<n;i++){
        Node* p=new Node;
        p->general=generals[i];
        p->next=nullptr;
        if(head==nullptr) head=p; else tail->next=p;
        tail=p;
    }
    return head;
}
int age(General g){
    int b=g.born.era=="BC"?-g.born.year:g.born.year;
    int d=g.death.era=="BC"?-g.death.year:g.death.year;
    return d-b;
}
General prob3(Node* head){
    General best=head->general;
    Node* p=head->next;
    while(p!=nullptr){
        if(age(p->general)>age(best)) best=p->general;
        p=p->next;
    }
    return best;
}
void prob4(Node*& head, string nationality){
    while(head!=nullptr && head->general.nationality==nationality){
        Node* t=head; head=head->next; delete t;
    }
    Node* p=head;
    while(p!=nullptr && p->next!=nullptr){
        if(p->next->general.nationality==nationality){
            Node* t=p->next; p->next=t->next; delete t;
        } else p=p->next;
    }
}
"""
LIST_B = LIST_HEAD + r"""
int readYear(string s, string& era){
    int a=s.find('-');
    int b=s.find('-',a+1);
    int sp=s.find(' ');
    era=s.substr(sp+1);
    return stoi(s.substr(b+1,sp-b-1));
}
General* prob1(string filename, int& n){
    ifstream file(filename);
    string lines[200];
    string line;
    int count=0;
    getline(file,line);
    while(getline(file,line)){ if(line.size()>0){ lines[count]=line; count++; } }
    n=count;
    General* arr=new General[count];
    for(int i=0;i<count;i++){
        string cell[9];
        int c=0;
        for(size_t k=0;k<lines[i].size();k++){
            if(lines[i][k]==',') c++;
            else cell[c]+=lines[i][k];
        }
        arr[i].name=cell[0];
        arr[i].nationality=cell[1];
        arr[i].born.year=readYear(cell[2],arr[i].born.era);
        arr[i].death.year=readYear(cell[3],arr[i].death.era);
        int total=1;
        for(size_t k=0;k<cell[4].size();k++) if(cell[4][k]=='|') total++;
        arr[i].total_known_battles=total;
        arr[i].known_battles=new string[total];
        int idx=0;
        for(size_t k=0;k<cell[4].size();k++){
            if(cell[4][k]=='|') idx++;
            else arr[i].known_battles[idx]+=cell[4][k];
        }
    }
    return arr;
}
Node* prob2(General* generals, int n){
    Node* head=nullptr;
    for(int i=n-1;i>=0;i--){
        Node* node=new Node;
        node->general=generals[i];
        node->next=head;
        head=node;
    }
    return head;
}
General prob3(Node* head){
    Node* oldest=head;
    for(Node* cur=head;cur!=nullptr;cur=cur->next){
        int a1=cur->general.death.year-cur->general.born.year;
        if(cur->general.born.era=="BC" && cur->general.death.era=="AD") a1=cur->general.death.year+cur->general.born.year-1;
        if(cur->general.born.era=="BC" && cur->general.death.era=="BC") a1=cur->general.born.year-cur->general.death.year;
        int a2=oldest->general.death.year-oldest->general.born.year;
        if(oldest->general.born.era=="BC" && oldest->general.death.era=="AD") a2=oldest->general.death.year+oldest->general.born.year-1;
        if(oldest->general.born.era=="BC" && oldest->general.death.era=="BC") a2=oldest->general.born.year-oldest->general.death.year;
        if(a1>a2) oldest=cur;
    }
    return oldest->general;
}
void prob4(Node*& head, string nationality){
    Node dummy;
    dummy.next=head;
    Node* prev=&dummy;
    while(prev->next!=nullptr){
        if(prev->next->general.nationality==nationality){
            Node* del=prev->next;
            prev->next=del->next;
            delete del;
        } else prev=prev->next;
    }
    head=dummy.next;
}
"""
TREE_A = r"""#include <iostream>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>
using namespace std;
struct Date { int day, month, year; string era; };
struct General {
    string name, nationality;
    Date born, death;
    vector<string> known_battles;
};
struct Node { General general; Node* left; Node* right; };

Date makeDate(string s){
    Date d;
    d.day=stoi(s.substr(0,2));
    d.month=stoi(s.substr(3,2));
    size_t sp=s.find(' ');
    d.year=stoi(s.substr(6,sp-6));
    d.era=s.substr(sp+1);
    return d;
}
vector<General> prob1(string filename){
    vector<General> result;
    ifstream fin(filename);
    string line;
    getline(fin,line);
    while(getline(fin,line)){
        if(line.empty()) continue;
        stringstream ss(line);
        string name,nat,born,death,battles;
        getline(ss,name,','); getline(ss,nat,','); getline(ss,born,',');
        getline(ss,death,','); getline(ss,battles,',');
        General g;
        g.name=name; g.nationality=nat;
        g.born=makeDate(born); g.death=makeDate(death);
        stringstream bs(battles);
        string one;
        while(getline(bs,one,'|')) g.known_battles.push_back(one);
        result.push_back(g);
    }
    return result;
}
long long key(Date d){
    long long y=d.era=="BC"?-d.year:d.year;
    return y*10000+d.month*100+d.day;
}
bool before(General a, General b){
    if(key(a.born)!=key(b.born)) return key(a.born)<key(b.born);
    return key(a.death)<key(b.death);
}
Node* insert(Node* root, General g){
    if(root==nullptr){ Node* p=new Node; p->general=g; p->left=p->right=nullptr; return p; }
    if(before(g,root->general)) root->left=insert(root->left,g);
    else root->right=insert(root->right,g);
    return root;
}
Node* prob2(vector<General> generals){
    Node* root=nullptr;
    for(size_t i=0;i<generals.size();i++) root=insert(root,generals[i]);
    return root;
}
int prob3(Node* root, string born_year){
    if(root==nullptr) return 0;
    string y=to_string(root->general.born.year)+" "+root->general.born.era;
    return (y==born_year?1:0)+prob3(root->left,born_year)+prob3(root->right,born_year);
}
bool joined(General g, string battle){
    for(size_t i=0;i<g.known_battles.size();i++) if(g.known_battles[i]==battle) return true;
    return false;
}
Node* removeNode(Node* root){
    if(root->left==nullptr){ Node* r=root->right; delete root; return r; }
    if(root->right==nullptr){ Node* l=root->left; delete root; return l; }
    Node* parent=root; Node* m=root->right;
    while(m->left!=nullptr){ parent=m; m=m->left; }
    root->general=m->general;
    if(parent==root) parent->right=m->right; else parent->left=m->right;
    delete m;
    return root;
}
void prob4(Node*& root, string battle){
    if(root==nullptr) return;
    prob4(root->left,battle);
    prob4(root->right,battle);
    if(!joined(root->general,battle)) root=removeNode(root);
}
"""
TREE_B = TREE_A.replace(r"""int prob3(Node* root, string born_year){
    if(root==nullptr) return 0;
    string y=to_string(root->general.born.year)+" "+root->general.born.era;
    return (y==born_year?1:0)+prob3(root->left,born_year)+prob3(root->right,born_year);
}""", r"""int prob3(Node* root, string born_year){
    int count=0;
    Node* cur=root;
    while(cur!=nullptr){
        if(cur->left==nullptr){
            if(to_string(cur->general.born.year)+" "+cur->general.born.era==born_year) count++;
            cur=cur->right;
        } else {
            Node* pre=cur->left;
            while(pre->right!=nullptr && pre->right!=cur) pre=pre->right;
            if(pre->right==nullptr){ pre->right=cur; cur=cur->left; }
            else {
                pre->right=nullptr;
                if(to_string(cur->general.born.year)+" "+cur->general.born.era==born_year) count++;
                cur=cur->right;
            }
        }
    }
    return count;
}""")
BATTLE_HEAD = r"""#include <iostream>
#include <fstream>
#include <sstream>
#include <string>
using namespace std;
struct Battle {
    string name, location;
    string from_date, to_date;
    int total_famous_generals;
    string* list_famous_generals;
};
struct Node { Battle battle; Node* next; };
"""
BATTLE_A = BATTLE_HEAD + r"""
Battle* prob1(string filename, int& n){
    ifstream fin(filename);
    string line;
    n=0;
    getline(fin,line);
    while(getline(fin,line)) if(!line.empty()) n++;
    fin.close();
    Battle* b=new Battle[n];
    ifstream in(filename);
    getline(in,line);
    for(int i=0;i<n;i++){
        getline(in,line);
        stringstream ss(line);
        string f[7];
        for(int k=0;k<7;k++) getline(ss,f[k],',');
        b[i].name=f[0]; b[i].location=f[1];
        b[i].from_date=f[2]; b[i].to_date=f[3];
        int cnt=1;
        for(size_t k=0;k<f[6].size();k++) if(f[6][k]==';') cnt++;
        b[i].total_famous_generals=cnt;
        b[i].list_famous_generals=new string[cnt];
        stringstream gs(f[6]);
        for(int k=0;k<cnt;k++) getline(gs,b[i].list_famous_generals[k],';');
    }
    return b;
}
Node* prob2(Battle* battles, int n){
    Node* head=nullptr; Node* tail=nullptr;
    for(int i=0;i<n;i++){
        Node* p=new Node; p->battle=battles[i]; p->next=nullptr;
        if(head==nullptr) head=p; else tail->next=p;
        tail=p;
    }
    return head;
}
int prob3(Node* head, string start_year, string end_year){
    int s=stoi(start_year), e=stoi(end_year), count=0;
    for(Node* p=head;p!=nullptr;p=p->next){
        int y=stoi(p->battle.from_date.substr(6,4));
        if(y>=s && y<=e) count++;
    }
    return count;
}
bool inBattle(Battle b, string general){
    for(int i=0;i<b.total_famous_generals;i++) if(b.list_famous_generals[i]==general) return true;
    return false;
}
void prob4(Node*& head, string general){
    while(head!=nullptr && !inBattle(head->battle,general)){
        Node* t=head; head=head->next; delete t;
    }
    Node* p=head;
    while(p!=nullptr && p->next!=nullptr){
        if(!inBattle(p->next->battle,general)){
            Node* t=p->next; p->next=t->next; delete t;
        } else p=p->next;
    }
}
"""
BATTLE_B = BATTLE_HEAD + r"""
int countLines(string filename){
    ifstream f(filename);
    string s; int c=-1;
    while(getline(f,s)) if(s.size()>0) c++;
    return c;
}
Battle* prob1(string filename, int& n){
    n=countLines(filename);
    Battle* arr=new Battle[n];
    ifstream f(filename);
    string s;
    getline(f,s);
    int i=0;
    while(i<n && getline(f,s)){
        string cols[7]; int c=0;
        for(size_t k=0;k<s.size();k++){ if(s[k]==',') c++; else cols[c]+=s[k]; }
        arr[i].name=cols[0]; arr[i].location=cols[1];
        arr[i].from_date=cols[2]; arr[i].to_date=cols[3];
        int total=1;
        for(size_t k=0;k<cols[6].size();k++) if(cols[6][k]==';') total++;
        arr[i].total_famous_generals=total;
        arr[i].list_famous_generals=new string[total];
        int idx=0;
        for(size_t k=0;k<cols[6].size();k++){
            if(cols[6][k]==';') idx++; else arr[i].list_famous_generals[idx]+=cols[6][k];
        }
        i++;
    }
    return arr;
}
Node* prob2(Battle* battles, int n){
    Node* head=nullptr;
    for(int i=n-1;i>=0;i--){ Node* x=new Node; x->battle=battles[i]; x->next=head; head=x; }
    return head;
}
int prob3(Node* head, string start_year, string end_year){
    int total=0;
    Node* cur=head;
    while(cur!=nullptr){
        string y=cur->battle.from_date.substr(cur->battle.from_date.size()-4);
        if(y>=start_year && y<=end_year) total++;
        cur=cur->next;
    }
    return total;
}
void prob4(Node*& head, string general){
    Node** pp=&head;
    while(*pp!=nullptr){
        bool found=false;
        for(int i=0;i<(*pp)->battle.total_famous_generals;i++)
            if((*pp)->battle.list_famous_generals[i]==general) found=true;
        if(!found){ Node* d=*pp; *pp=d->next; delete d; }
        else pp=&((*pp)->next);
    }
}
"""

SEEDS = {"arm": {"armA": ARM_A, "armB": ARM_B, "armC": ARM_C},
         "uniq": {"uniqA": UNIQ_A, "uniqB": UNIQ_B, "uniqC": UNIQ_C},
         "name": {"nameA": NAME_A, "nameB": NAME_B, "nameC": NAME_C},
         "list": {"listA": LIST_A, "listB": LIST_B},
         "tree": {"treeA": TREE_A, "treeB": TREE_B},
         "battle": {"battleA": BATTLE_A, "battleB": BATTLE_B}}


def stub(name):
    """Empty body for one function, as the exam regulations ask for unsolved problems.
    Labelled logic: instructors label unfinished work "Lỗi logic" (S210 "Chưa hoàn thiện",
    S217, S101 "P3 không làm"), never "Lỗi hàm"."""
    return ("stub_" + name, [("@STUB " + name, "")], {LOGIC})


# Each mutation: (name, [(find, replace), ...], labels). `find` must occur exactly once.
MUTATIONS = {
    "armA": [
        ("exp_fixed", [("power(t%10,d)", "power(t%10,3)")], {LOGIC}),
        ("power_add", [("r*=b; return r;", "r+=b; return r;")], {FUNC}),
        ("power_int", [("long long power(long long b,int e){ long long r=1;", "int power(int b,int e){ int r=1;")], {ALGO}),
        ("skip_digit", [("while(t>0){ sum", "while(t>9){ sum")], {LOGIC, LOOP}),
        ("no_advance", [("sum+=power(t%10,d); t/=10; }", "sum+=power(t%10,d); }")], {LOGIC, LOOP}),
        ("count_bound", [("while(n>0){ c++; n/=10; }", "while(n>=10){ c++; n/=10; }")], {LOGIC, LOOP}),
        ("upper_case", [('"True"', '"TRUE"'), ('"False"', '"FALSE"')], {IO}),
        ("lead_space", [('cout<<"True"', 'cout<<" True"'), ('cout<<"False"', 'cout<<" False"')], {IO}),
        ("hardcode", [("    int d=countDigits(n);\n", "    return n<10||n==153||n==370||n==371||n==407||n==1634||n==8208||n==9474;\n    int d=countDigits(n);\n")], {HARD}),
        ("missing_semicolon", [("long long sum=0, t=n;", "long long sum=0, t=n")], {COMPILE}),
        ("undeclared", [("return sum==n;", "return total==n;")], {COMPILE}),
        ("unused_vars", [("long long n; cin>>n;", "long long n; cin>>n; " + UNUSED)], {STYLE}),
        ("missing_return", [("return sum==n;", "if(sum==n) return true;")], {FUNC}),
        ("int_sum", [("long long sum=0, t=n;", "int sum=0; long long t=n;")], {LOGIC}),
        ("library_pow", [("#include <iostream>", "#include <iostream>\n#include <cmath>"),
                         ("sum+=power(t%10,d);", "sum+=(long long)pow(t%10,d);")], {ALGO}),
    ],
    "armB": [
        ("start_one", [("for(int i=0;i<d;i++){\n        long long p=1;", "for(int i=1;i<d;i++){\n        long long p=1;")], {LOGIC, LOOP}),
        ("le_bound", [("for(int j=0;j<d;j++)", "for(int j=0;j<=d;j++)")], {LOGIC, LOOP}),
        ("add_not_mul", [("p=p*(s[i]-'0');", "p=p+(s[i]-'0');")], {LOGIC}),
        ("char_buffer", [("#include <string>", "#include <string>\n#include <cstring>"),
                         ("string s; cin>>s;", "char s[4]; cin>>s;"), ("int d=s.length();", "int d=strlen(s);")], {ARRAY}),
        ("lower_case", [('"True"', '"true"'), ('"False"', '"false"')], {IO}),
        ("missing_semicolon", [("long long total=0;", "long long total=0")], {COMPILE}),
        ("unused_vars", [("string s; cin>>s;", "string s; cin>>s; " + UNUSED)], {STYLE}),
        ("print_number", [('if(total==n) cout<<"True"<<endl;\n    else cout<<"False"<<endl;', 'cout<<(total==n)<<endl;')], {IO}),
        ("int_total", [("long long total=0;", "int total=0;"), ("long long p=1;", "int p=1;")], {LOGIC}),
    ],
    "armC": [
        ("ipow_zero", [("e==0?1:b*ipow", "e==0?0:b*ipow")], {FUNC}),
        ("digits_zero", [("n<10?1:1+digits", "n<10?0:1+digits")], {FUNC}),
        ("recursion_no_progress", [("b*ipow(b,e-1)", "b*ipow(b,e)")], {FUNC}),
        ("sum_skip", [("armSum(n/10,e)", "armSum(n/100,e)")], {LOGIC}),
        ("yes_no", [('"True":"False"', '"Yes":"No"')], {IO}),
        ("no_namespace", [("using namespace std;\n", "")], {COMPILE}),
        ("unused_vars", [("long long n; cin>>n;", "long long n; cin>>n; " + UNUSED)], {STYLE}),
    ],
    "uniqA": [
        ("le_seen", [("for(int j=0;j<m;j++)", "for(int j=0;j<=m;j++)")], {LOGIC, LOOP}),
        ("no_increment", [("if(!seen){ b[m]=a[i]; m++; }", "if(!seen){ b[m]=a[i]; }")], {LOGIC}),
        ("missing_count", [("cout<<m;\n    for(int i=0;i<m;i++) cout<<\" \"<<b[i];", "for(int i=0;i<m;i++) cout<<b[i]<<\" \";")], {IO}),
        ("count_only", [("    for(int i=0;i<m;i++) cout<<\" \"<<b[i];\n", "")], {IO}),
        ("small_array", [("int a[10005], b[10005];", "int a[100], b[100];")], {ARRAY}),
        ("not_equal", [("if(b[j]==a[i])", "if(b[j]!=a[i])")], {LOGIC}),
        ("drop_last", [("for(int i=0;i<n;i++){\n        bool", "for(int i=0;i<n-1;i++){\n        bool")], {LOGIC, LOOP}),
        ("missing_semicolon", [("int m=0;", "int m=0")], {COMPILE}),
        ("unused_vars", [("int n; cin>>n;", "int n; cin>>n; " + UNUSED)], {STYLE}),
        ("label_text", [("cout<<m;", "cout<<\"Count: \"<<m;")], {IO}),
    ],
    "uniqB": [
        ("always_false", [("if(v[i]==x) return true;", "if(v[i]==x) return false;")], {FUNC}),
        ("missing_return", [("    return false;\n}", "}")], {FUNC}),
        ("le_size", [("i<v.size();i++) if", "i<=v.size();i++) if")], {ARRAY}),
        ("print_n", [("cout<<res.size();", "cout<<n;")], {LOGIC}),
        ("label_text", [("cout<<res.size();", "cout<<\"Result: \"<<res.size();")], {IO}),
        ("missing_semicolon", [("vector<int> res;", "vector<int> res")], {COMPILE}),
        ("unused_vars", [("int n; cin>>n;", "int n; cin>>n; " + UNUSED)], {STYLE}),
        ("sorted", [("#include <vector>", "#include <vector>\n#include <algorithm>"),
                    ("cout<<res.size();", "sort(res.begin(),res.end()); cout<<res.size();")], {LOGIC}),
    ],
    "uniqC": [
        ("skip_after_shift", [("} else j++;", "} j++;")], {LOGIC, LOOP}),
        ("no_shrink", [("                n--;\n", "")], {LOGIC, LOOP}),
        ("comma_sep", [('cout<<" "<<a[i];', 'cout<<","<<a[i];')], {IO}),
        ("fixed_array", [("int* a=new int[n];", "int a[50];"), ("    delete[] a;\n", "")], {ARRAY}),
        ("unused_vars", [("int n; cin>>n;", "int n; cin>>n; " + UNUSED)], {STYLE}),
        ("missing_semicolon", [("int n; cin>>n;", "int n cin>>n;")], {COMPILE}),
    ],
    "nameA": [
        ("le_compare", [("if(a[i]<b[0])", "if(a[i]<=b[0])")], {LOGIC}),
        ("no_break", [("        else break;\n", "")], {LOGIC}),
        ("whole_last", [("r+=b[0];", "r+=b;")], {LOGIC}),
        ("label_text", [("cout<<r<<endl;", "cout<<\"Login: \"<<r<<endl;")], {IO}),
        ("hardcode", [("    string r=\"\";\n", "    if(a==\"harry\"&&b==\"potter\"){ cout<<\"hap\"; return 0; }\n    if(a==\"tom\"&&b==\"riddle\"){ cout<<\"tomr\"; return 0; }\n    cout<<a<<b; return 0;\n    string r=\"\";\n")], {HARD}),
        ("missing_semicolon", [("string r=\"\";", "string r=\"\"")], {COMPILE}),
        ("unused_vars", [("string a,b; cin>>a>>b;", "string a,b; cin>>a>>b; " + UNUSED)], {STYLE}),
        ("upper_bound", [("i<(int)a.size();i++", "i<=(int)a.size();i++")], {ARRAY, LOOP}),
    ],
    "nameB": [
        ("empty_prefix", [("for(int i=1;i<=(int)a.size();i++)", "for(int i=0;i<=(int)a.size();i++)")], {LOGIC}),
        ("greater", [("if(c<res) res=c;", "if(c>res) res=c;")], {LOGIC}),
        ("only_full_last", [("for(int j=1;j<=(int)b.size();j++){", "for(int j=(int)b.size();j<=(int)b.size();j++){")], {LOGIC}),
        ("missing_return", [("    return res;\n}", "    if(res.size()>100) return res;\n}")], {FUNC}),
        ("missing_semicolon", [("string res=a+b;", "string res=a+b")], {COMPILE}),
        ("unused_vars", [("string first,last; cin>>first>>last;", "string first,last; cin>>first>>last; " + UNUSED)], {STYLE}),
        ("label_text", [("cout<<best(first,last);", "cout<<\"Login: \"<<best(first,last);")], {IO}),
    ],
    "nameC": [
        ("short_buffer", [("char a[16],b[16],r[32];", "char a[4],b[4],r[8];")], {ARRAY}),
        ("le_compare", [("a[i]<b[0]){", "a[i]<=b[0]){")], {LOGIC}),
        ("no_terminator_check", [("while(a[i]!='\\0' && a[i]<b[0])", "while(a[i]<b[0])")], {ARRAY, LOOP}),
        ("missing_semicolon", [("int k=0;", "int k=0")], {COMPILE}),
        ("unused_vars", [("cin>>a>>b;", "cin>>a>>b; " + UNUSED)], {STYLE}),
    ],
    "listA": [
        ("fixed_name", [("ifstream fin(filename);", "ifstream fin(\"generals.csv\");"),
                        ("ifstream in(filename);", "ifstream in(\"generals.csv\");")], {HARD}),
        ("fixed_size", [("while(getline(fin,line)) if(line!=\"\") n++;", "n=20;")], {HARD}),
        ("assume_n", [("    n=0;\n    getline(fin,line);\n    while(getline(fin,line)) if(line!=\"\") n++;\n", "")], {LOGIC}),
        ("bad_stoi", [("getline(ss,part,'-'); d.day=stoi(part);", "getline(ss,part,' '); d.day=stoi(s.substr(3));")], {FUNC}),
        ("p2_head_insert", [("if(head==nullptr) head=p; else tail->next=p;\n        tail=p;", "p->next=head; head=p;")], {LOGIC}),
        ("p3_no_advance", [("        if(age(p->general)>age(best)) best=p->general;\n        p=p->next;", "        if(age(p->general)>age(best)) best=p->general;")], {LOGIC, LOOP}),
        ("p3_youngest", [("if(age(p->general)>age(best))", "if(age(p->general)<age(best))")], {LOGIC}),
        ("p4_head_only", [("    Node* p=head;\n    while(p!=nullptr && p->next!=nullptr){\n        if(p->next->general.nationality==nationality){\n            Node* t=p->next; p->next=t->next; delete t;\n        } else p=p->next;\n    }\n", "")], {LOGIC}),
        ("return_stub", [("void prob4(Node*& head, string nationality){", "General prob5(){ return; }\nvoid prob4(Node*& head, string nationality){")], {COMPILE}),
        ("struct_semicolon", [("struct Node { General general; Node* next; };", "struct Node { General general; Node* next; }")], {COMPILE}),
        ("unused_vars", [("    string line;\n    n=0;", "    string line; " + UNUSED + "\n    n=0;")], {STYLE}),
        stub("prob3"), stub("prob4"),
    ],
    "listB": [
        ("fixed_name", [("ifstream file(filename);", "ifstream file(\"data.csv\");")], {HARD}),
        ("fixed_size", [("    n=count;\n", "    n=20; count=20;\n")], {HARD}),
        ("local_array", [("General* arr=new General[count];", "General arr[200];")], {LOGIC, ARRAY}),
        ("bad_stoi", [("return stoi(s.substr(b+1,sp-b-1));", "return stoi(s.substr(sp+1));")], {FUNC}),
        ("p2_drop_first", [("for(int i=n-1;i>=0;i--){", "for(int i=n-1;i>0;i--){")], {LOGIC, LOOP}),
        ("p3_youngest", [("if(a1>a2) oldest=cur;", "if(a1<a2) oldest=cur;")], {LOGIC}),
        ("p4_skip_next", [("            delete del;\n        } else prev=prev->next;", "            delete del;\n            prev=prev->next;\n        } else prev=prev->next;")], {LOGIC}),
        ("missing_semicolon", [("int count=0;", "int count=0")], {COMPILE}),
        ("unused_vars", [("    string line;\n    int count=0;", "    string line; " + UNUSED + "\n    int count=0;")], {STYLE}),
        stub("prob2"), stub("prob4"),
    ],
    "treeA": [
        ("fixed_name", [("ifstream fin(filename);", "ifstream fin(\"generals.csv\");")], {HARD}),
        ("fixed_size", [("    while(getline(fin,line)){\n        if(line.empty()) continue;", "    for(int r=0;r<20 && getline(fin,line);r++){\n        if(line.empty()) continue;")], {HARD}),
        ("bad_stoi", [("d.day=stoi(s.substr(0,2));", "d.day=stoi(s.substr(s.find(' ')+1));")], {FUNC}),
        ("p2_by_death", [("if(key(a.born)!=key(b.born)) return key(a.born)<key(b.born);\n", "")], {LOGIC}),
        ("p2_reverse", [("if(before(g,root->general)) root->left", "if(!before(g,root->general)) root->left")], {LOGIC}),
        ("p3_left_only", [("+prob3(root->left,born_year)+prob3(root->right,born_year)", "+prob3(root->left,born_year)")], {LOGIC}),
        ("p4_leaf_only", [("if(!joined(root->general,battle)) root=removeNode(root);", "if(!joined(root->general,battle) && root->left==nullptr && root->right==nullptr) root=removeNode(root);")], {LOGIC}),
        ("joined_missing_return", [("    return false;\n}\nNode* removeNode", "}\nNode* removeNode")], {FUNC}),
        ("missing_semicolon", [("vector<General> result;", "vector<General> result")], {COMPILE}),
        ("unused_vars", [("    vector<General> result;\n", "    vector<General> result; " + UNUSED + "\n")], {STYLE}),
        stub("prob3"), stub("prob4"),
    ],
    "treeB": [
        ("p3_wrong_era", [("cur->general.born.year)+\" \"+cur->general.born.era==born_year) count++;\n            cur=cur->right;\n        } else {", "cur->general.born.year)==born_year) count++;\n            cur=cur->right;\n        } else {")], {LOGIC}),
        ("p3_no_restore", [("                pre->right=nullptr;\n", "")], {LOGIC}),
        ("p2_drop_first", [("for(size_t i=0;i<generals.size();i++)", "for(size_t i=1;i<generals.size();i++)")], {LOGIC, LOOP}),
        ("missing_semicolon", [("int count=0;", "int count=0")], {COMPILE}),
        stub("prob2"),
    ],
    "battleA": [
        ("fixed_name", [("ifstream fin(filename);", "ifstream fin(\"battles.csv\");"),
                        ("ifstream in(filename);", "ifstream in(\"battles.csv\");")], {HARD}),
        ("fixed_size", [("while(getline(fin,line)) if(!line.empty()) n++;", "n=20;")], {HARD}),
        ("assume_n", [("    n=0;\n    getline(fin,line);\n    while(getline(fin,line)) if(!line.empty()) n++;\n", "")], {LOGIC}),
        ("bad_stoi", [("int y=stoi(p->battle.from_date.substr(6,4));", "int y=stoi(p->battle.name);")], {FUNC}),
        ("p3_exclusive", [("if(y>=s && y<=e) count++;", "if(y>s && y<e) count++;")], {LOGIC}),
        ("p3_no_advance", [("for(Node* p=head;p!=nullptr;p=p->next){", "for(Node* p=head;p!=nullptr;){")], {LOGIC, LOOP}),
        ("p4_keep_wrong", [("while(head!=nullptr && !inBattle(head->battle,general)){", "while(head!=nullptr && inBattle(head->battle,general)){")], {LOGIC}),
        ("p2_head_insert", [("if(head==nullptr) head=p; else tail->next=p;\n        tail=p;", "p->next=head; head=p;")], {LOGIC}),
        ("missing_semicolon", [("int s=stoi(start_year), e=stoi(end_year), count=0;", "int s=stoi(start_year), e=stoi(end_year), count=0")], {COMPILE}),
        ("unused_vars", [("    string line;\n    n=0;", "    string line; " + UNUSED + "\n    n=0;")], {STYLE}),
        stub("prob3"), stub("prob4"),
    ],
    "battleB": [
        ("fixed_name", [("ifstream f(filename);\n    string s;\n    getline(f,s);", "ifstream f(\"battles.csv\");\n    string s;\n    getline(f,s);")], {HARD}),
        ("off_by_one_count", [("string s; int c=-1;", "string s; int c=0;")], {LOGIC}),
        ("p3_wrong_substr", [("from_date.size()-4);", "from_date.size()-5);")], {LOGIC}),
        ("p4_inverted", [("if(!found){ Node* d=*pp;", "if(found){ Node* d=*pp;")], {LOGIC}),
        ("missing_semicolon", [("int total=0;", "int total=0")], {COMPILE}),
        ("unused_vars", [("    int total=0;", "    int total=0; " + UNUSED)], {STYLE}),
        stub("prob3"),
    ],
}


def function_span(code, name):
    m = re.search(r"\b" + name + r"\s*\([^)]*\)\s*\{", code)
    if not m:
        raise ValueError("no function " + name)
    depth, j = 1, m.end()
    while depth:
        depth += {"{": 1, "}": -1}.get(code[j], 0)
        j += 1
    return m.end(), j - 1  # body between the braces


def apply(code, edits):
    for find, repl in edits:
        if find.startswith("@STUB "):
            a, b = function_span(code, find.split()[1])
            code = code[:a] + code[b:]
            continue
        if code.count(find) != 1:
            raise ValueError("edit must match exactly once: " + find[:60])
        code = code.replace(find, repl)
    return code


def variants(pairs, rng):
    """Seeds, single faults and random fault pairs. Pairs never include a compile fault:
    a compiler error hides every other symptom, so its second label could not be verified."""
    items = []
    for kind, seeds in SEEDS.items():
        for sid, code in seeds.items():
            items.append(dict(id=sid, seed=sid, kind=kind, mutations=[], labels=[], code=code))
            muts = MUTATIONS[sid]
            for name, edits, labels in muts:
                items.append(dict(id=f"{sid}-{name}", seed=sid, kind=kind, mutations=[name],
                                  labels=sorted(labels), code=apply(code, edits)))
            pool = [m for m in muts if COMPILE not in m[2]]
            combos = [(a, b) for i, a in enumerate(pool) for b in pool[i + 1:]
                      if a[2] or b[2]]
            rng.shuffle(combos)
            made = 0
            for a, b in combos:
                if made >= pairs:
                    break
                try:
                    code2 = apply(apply(code, a[1]), b[1])
                except ValueError:
                    continue
                items.append(dict(id=f"{sid}-{a[0]}+{b[0]}", seed=sid, kind=kind, mutations=[a[0], b[0]],
                                  labels=sorted(a[2] | b[2]), code=code2))
                made += 1
    return items


def evidence(item):
    """Same probes, flags and limits as for real submissions."""
    from probe_cpp import build, check_single, check_multi
    from detail_probes import single, multiple
    from task2_warnings import collect
    kind, code = item["kind"], item["code"]
    multi = kind in CSV
    with tempfile.TemporaryDirectory(dir="/tmp") as tmp:
        folder = Path(tmp)
        ok, msg = build(folder, code, syntax=multi)
        probe = {"compile": ok, "kind": kind, "revision": 4}
        if not ok:
            match = re.search(r"main\.cpp:(\d+):\d+: (?:fatal )?error: (.*)", msg)
            probe["line"] = int(match[1]) if match else None
            probe["err"] = match[2][:140] if match else "link"
        elif multi:
            probe["parts"] = check_multi(folder, kind, code, DATA / CSV[kind])
        else:
            probe["tests"] = check_single(folder, kind)
    detail = {"not_compiled": True}
    if ok:
        with tempfile.TemporaryDirectory(dir="/tmp") as tmp:
            detail = multiple(Path(tmp), code, kind, DATA / CSV[kind]) if multi else single(Path(tmp), code, kind)
    warn = collect(code)["warnings"]
    return {"probe": probe, "detail": detail, "warnings": warn}


def fingerprint(ev):
    return json.dumps([ev["probe"], ev["detail"], sorted(set(ev["warnings"]))], sort_keys=True)


def seed_ok(kind, ev):
    p, d = ev["probe"], ev["detail"]
    if not p["compile"]:
        return False
    if kind in CSV:
        parts = p.get("parts", {})
        return (parts.get("1") == [1, 1.0, 1.0] and all(parts.get(i) == "ok" for i in "234")
                and not d.get("issues") and not any(d.get("fields", {}).values()))
    return all(t == "ok" for t in p["tests"]) and all(c[0] == "ok" for c in d.get("checks", []))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pairs", type=int, default=6, help="random fault pairs per seed")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()
    items = variants(args.pairs, random.Random(args.seed))
    (OUT / "programs").mkdir(parents=True, exist_ok=True)
    print(len(items), "programs", flush=True)
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        evs = list(pool.map(evidence, items))
    base = {}
    for item, ev in zip(items, evs):
        item["evidence"] = ev
        if not item["mutations"]:
            base[item["seed"]] = ev
            if not seed_ok(item["kind"], ev):
                raise SystemExit("Seed is not correct: " + item["id"] + " " + json.dumps(ev)[:600])
    rows, stats = [], {"total": len(items), "kept": 0, "rejected": []}
    seen = set()
    for item in items:
        ev = item["evidence"]
        sha = hashlib.sha256(item["code"].encode()).hexdigest()
        observable = not item["mutations"] or fingerprint(ev) != fingerprint(base[item["seed"]])
        # Style is a static property: verified by the unused-variable warnings instead of behaviour.
        if item["labels"] == [STYLE]:
            observable = ev["warnings"].count("unused-variable") >= 3
        if sha in seen or not observable:
            stats["rejected"].append(item["id"])
            continue
        seen.add(sha)
        (OUT / "programs" / (item["id"] + ".cpp")).write_text(item["code"], encoding="utf-8")
        rows.append({k: v for k, v in item.items() if k != "code"} | {"sha256": sha})
    stats["kept"] = len(rows)
    (OUT / "dataset.json").write_text(json.dumps({"labels": NAMES, "stats": stats, "rows": rows},
                                                 ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in stats.items() if k != "rejected"}), "rejected:", stats["rejected"])


if __name__ == "__main__":
    main()
