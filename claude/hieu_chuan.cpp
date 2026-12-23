// Bo lay mau cho hieu_chuan2.py. g++ -O3 -march=native -pthread. Vao: tep van ban. Ra: tep van ban.
#include <bits/stdc++.h>
#include <thread>
using namespace std;
int n,A,G,nf,nm,nv; vector<int> g,yo,pat; vector<vector<double>> base; vector<vector<int>> cnt0; vector<float> F; int S,npat;
vector<double> T,Sx,Sxx,Q; vector<int> useq; vector<vector<int>> mem;
double en(const vector<double>&s){double e=0;for(int j=0;j<nf;j++)e+=1.5*(s[j]-T[j])*(s[j]-T[j]);for(int j=nf;j<nf+nm;j++)e+=.8*(s[j]-T[j])*(s[j]-T[j]);
 double sy=s[S-2],syy=s[S-1];for(int v=0;v<nv;v++){if(!useq[v])continue;double D=Sxx[v]+syy-2*Sx[v]*sy/n,E=Sxx[v]+syy-2*s[nf+nm+v],z=(1-E/D-Q[v])/.0001;e+=.5*z*z;}return e;}
struct R{double mean;vector<vector<int>> d;};
void chain(int seed,long long steps,R*out){mt19937_64 r(seed);uniform_real_distribution<double>U(0,1);auto y=yo;auto c=cnt0;for(int i=0;i<n;i++)c[g[i]][y[i]]++;
 auto f=[&](int i,int a){return &F[((size_t)pat[i]*A+a)*S];};
 vector<double>s(S,0),t(S);for(int i=0;i<n;i++)for(int j=0;j<S;j++)s[j]+=f(i,y[i])[j];double e=en(s),sum=0;int m=0;
 for(long long k=0;k<steps;k++){double h=(double)k/steps,temp=h<.6?max(1.,400*pow(1-h/.6,3)):1.;int i=r()%n,gi=g[i],o=y[i];auto&w=c[gi];int z,j=-1;
  if(U(r)<.6){w[o]--;double tot=0;for(int a=0;a<A;a++)tot+=w[a]+base[gi][a];double u=U(r)*tot;z=0;while(z<A-1&&(u-=w[z]+base[gi][z])>0)z++;w[o]++;if(z==o)goto rec;}
  else{j=mem[gi][r()%mem[gi].size()];z=y[j];if(z==o)goto rec;}
  {auto p=f(i,o),q=f(i,z);for(int a=0;a<S;a++)t[a]=s[a]-p[a]+q[a];if(j>=0){auto p2=f(j,z),q2=f(j,o);for(int a=0;a<S;a++)t[a]+=q2[a]-p2[a];}
   double e2=en(t);if(e2<=e||U(r)<exp((e-e2)/temp)){swap(s,t);e=e2;y[i]=z;if(j>=0)y[j]=o;else{w[o]--;w[z]++;}}}
  rec:if(h>.7&&k%(steps/300)==0){sum+=e;m++;out->d.push_back(y);}}
 out->mean=sum/max(1,m);}
int main(int c,char**v){ifstream in(v[1]);long long steps=atoll(v[3]);int nc=atoi(v[4]);in>>n>>A>>G>>nf>>nm>>nv>>npat;S=nf+nm+nv+2;
 g.resize(n);yo.resize(n);pat.resize(n);for(auto&x:g)in>>x;for(auto&x:yo)in>>x;for(auto&x:pat)in>>x;base.assign(G,vector<double>(A));cnt0.assign(G,vector<int>(A));for(auto&b:base)for(auto&x:b)in>>x;for(auto&b:cnt0)for(auto&x:b)in>>x;
 T.resize(nf+nm);for(auto&x:T)in>>x;Sx.resize(nv);Sxx.resize(nv);Q.resize(nv);useq.resize(nv);for(int i=0;i<nv;i++)in>>Sx[i]>>Sxx[i]>>Q[i]>>useq[i];F.resize((size_t)npat*A*S);for(auto&x:F)in>>x;
 mem.resize(G);for(int i=0;i<n;i++)mem[g[i]].push_back(i);vector<R>o(nc);vector<thread>th;for(int i=0;i<nc;i++)th.emplace_back(chain,i+1,steps,&o[i]);for(auto&x:th)x.join();
 ofstream f(v[2]);for(auto&r:o){f<<r.mean<<" "<<r.d.size()<<"\n";for(auto&y:r.d){for(int x:y)f<<x<<" ";f<<"\n";}}}
