// fit GRAPH ROUNDS SETS T S HOME SEED SECONDS MOST : looks for an area in which a cover can be changed as wanted, as far as flows modulo 8 and modulo 3 tell (after all states are gone that lead nowhere in the area).
// GRAPH: for each state its six and the three next states (or the same with orbits, for covers with a symmetry). ROUNDS: one round of the cover per line (its sixes; a line "- x y ..." for sixes that are out now). SETS: sets of sixes that may stay out, one per line ("-": none).
// T, S: the six of rounds (HOME) is to be entered in state T and left from S (-1 -1: it is a six like the others). Rounds are taken in random order until there are about MOST sixes; if the flows allow it, rounds are given
// back as long as they still do. Prints for each area found: the sixes that stay out, a bar, the other sixes.
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <string>
#include <sstream>
#include <fstream>
#include <iostream>
#include <random>
#include <algorithm>
#include <chrono>
using namespace std;typedef short I;static int NS=0,N6=0;static int SIX[10080],NX[10080][3];static vector<int>STATES[840];static int T,S,HOME;
static bool flows(const vector<char>&in,int p,int k){int q=1;for(int i=0;i<k;i++)q*=p;static int no[840];int m=0;for(int x=0;x<N6;x++)no[x]=in[x]?m++:-1;int M=(m+15)/16*16;static vector<int>id(10081);int N=0;vector<int>V;static vector<char>live(10080);static vector<int>pre[10080];if(pre[NX[0][0]].empty())for(int v=0;v<NS;v++)for(int c=0;c<3;c++)pre[NX[v][c]].push_back(v);
 // states that lead nowhere inside the area, or that nothing inside leads to, are thrown away, again and again; a six with no state left ends it
 auto out_=[&](int v){return !(T>=0&&SIX[v]==HOME&&v!=S);};auto in_=[&](int v){return !(T>=0&&SIX[v]==HOME&&v!=T);};
 for(int x=0;x<N6;x++)for(int v:STATES[x])live[v]=in[x]&&(out_(v)||in_(v));for(bool more=true;more;){more=false;for(int x=0;x<N6;x++)if(in[x]){int left=0;for(int v:STATES[x])if(live[v]){bool a=!out_(v),b=!in_(v);if(!a)for(int c=0;c<3;c++){int w=NX[v][c];if(live[w]&&in_(w)&&SIX[w]!=x)a=true;}if(!b)for(int u:pre[v])if(live[u]&&out_(u)&&SIX[u]!=x)b=true;if(a&&b)left++;else{live[v]=0;more=true;}}if(T>=0&&x==HOME){if(!live[S]||!live[T])return false;}else if(!left)return false;}}
 for(int x=0;x<N6;x++)if(in[x])for(int v:STATES[x])if(live[v]){id[v]=N++;V.push_back(v);}int OUT=N++;
 struct Ed{int a,b,s;};vector<Ed>E;for(int v:V)for(int c=0;c<3;c++){int w=NX[v][c];if(!live[w])continue;if(T>=0&&((SIX[v]==HOME&&v!=S)||(SIX[w]==HOME&&w!=T)))continue;E.push_back({T>=0&&v==S?OUT:id[v],id[w],no[SIX[w]]});}
 vector<vector<pair<int,int>>>adj(N);for(int e=0;e<(int)E.size();e++){adj[E[e].a].push_back({e,1});adj[E[e].b].push_back({e,-1});}
 vector<I>ps((size_t)N*M,0);vector<int>comp(N,-1);vector<char>tree(E.size(),0);vector<int>st;for(int r=0;r<N;r++)if(comp[r]<0){comp[r]=r;st={r};for(size_t i=0;i<st.size();i++){int v=st[i];for(auto&z:adj[v]){auto&e=E[z.first];int w=z.second>0?e.b:e.a;if(comp[w]>=0)continue;comp[w]=r;tree[z.first]=1;I*a=&ps[(size_t)w*M],*b=&ps[(size_t)v*M];for(int j=0;j<m;j++)a[j]=b[j];a[e.s]=((a[e.s]+z.second)%q+q)%q;st.push_back(w);}}}
 vector<I>want(M,0);for(int j=0;j<m;j++)want[j]=1;if(T>=0){if(comp[OUT]!=comp[id[T]])return false;I*a=&ps[(size_t)id[T]*M],*b=&ps[(size_t)OUT*M];for(int j=0;j<m;j++)want[j]=((1-a[j]+b[j])%q+q)%q;}
 vector<vector<I>>C;for(size_t e=0;e<E.size();e++)if(!tree[e]){vector<I>x(M,0);I*a=&ps[(size_t)E[e].a*M],*b=&ps[(size_t)E[e].b*M];bool nz=false;for(int j=0;j<m;j++)x[j]=a[j]-b[j];x[E[e].s]+=1;for(int j=0;j<m;j++){x[j]=(x[j]%q+q)%q;nz|=x[j]!=0;}if(nz)C.push_back(move(x));}
 // rows are used as pivots, first those with a unit entry, then entries p, p^2; "want" is reduced along
 vector<int>inv(q,0);for(int a=1;a<q;a++)for(int b=1;b<q;b++)if(a*b%q==1)inv[a]=b;int pe=1;
 for(int e=0;e<k;e++,pe*=p){vector<vector<I>>rest;struct Pv{int c;vector<I>x;};vector<Pv>P;for(auto&row:C){I*x=row.data();for(auto&z:P){int f=x[z.c]/pe%q;if(f){const I*y=z.x.data();int g=q-f%q;for(int j=0;j<M;j++)x[j]=(x[j]+g*y[j])%q;}}
   int c=-1;for(int j=0;j<m;j++)if(x[j]%(pe*p)!=0){c=j;break;}if(c<0){bool nz=false;for(int j=0;j<m;j++)nz|=x[j]!=0;if(nz)rest.push_back(move(row));continue;}int u=inv[x[c]/pe%q];if(!u){u=1;for(int a=1;a<q;a++)if((x[c]*a)%q==pe){u=a;break;}}for(int j=0;j<M;j++)x[j]=x[j]*u%q;P.push_back({c,move(row)});}
  // the later pivots are cleared from the leftover rows, and "want" is reduced
  for(auto&z:P){if(want[z.c]%pe)return false;int f=want[z.c]/pe;if(f){const I*y=z.x.data();for(int j=0;j<M;j++)want[j]=((want[j]-f*y[j])%q+q)%q;}}
  for(auto&row:rest)for(auto&z:P){int f=row[z.c]/pe;if(f){const I*y=z.x.data();for(int j=0;j<M;j++)row[j]=((row[j]-f*y[j])%q+q)%q;}}
  C.clear();for(auto&row:rest){bool nz=false;for(I a:row)nz|=a!=0;if(nz)C.push_back(move(row));}}
 for(int j=0;j<m;j++)if(want[j])return false;return true;}
int main(int c,char**v){{ifstream f(v[1]);int a_,b_,c_,d_;while(f>>a_>>b_>>c_>>d_){SIX[NS]=a_;NX[NS][0]=b_;NX[NS][1]=c_;NX[NS][2]=d_;STATES[a_].push_back(NS);NS++;N6=max(N6,a_+1);}}
 vector<vector<int>>R,Z;vector<int>out;{ifstream f(v[2]);string l;while(getline(f,l)){bool o=l[0]=='-';if(o)l=l.substr(1);istringstream s(l);vector<int>a;int x;while(s>>x)a.push_back(x);if(o)out=a;else if(!a.empty())R.push_back(a);}}
 if(string(v[3])!="-"){ifstream f(v[3]);string l;while(getline(f,l)){istringstream s(l);vector<int>a;int x;while(s>>x)a.push_back(x);Z.push_back(a);}}else Z.push_back({});
 T=atoi(v[4]);S=atoi(v[5]);HOME=atoi(v[6]);mt19937 g(atoi(v[7]));double sec=atof(v[8]);int most=atoi(v[9]);auto t0=chrono::steady_clock::now();auto el=[&]{return chrono::duration<double>(chrono::steady_clock::now()-t0).count();};vector<int>of(840,-1);for(size_t i=0;i<R.size();i++)for(int x:R[i])of[x]=i;long tried=0,good=0;
 while(el()<sec){auto&z=Z[g()%Z.size()];vector<char>must(R.size(),0);for(int x:z)if(of[x]>=0)must[of[x]]=1;if(T>=0)must[of[HOME]]=1;vector<int>o(R.size());for(size_t i=0;i<o.size();i++)o[i]=i;shuffle(o.begin(),o.end(),g);stable_sort(o.begin(),o.end(),[&](int a,int b){return must[a]>must[b];});vector<int>take;int n=out.size();for(int i:o)if(must[i]||n+(int)R[i].size()<=most){take.push_back(i);n+=R[i].size();}if(n>most+40)continue;
  auto area=[&](const vector<int>&t){vector<char>in(840,0);for(int i:t)for(int x:R[i])in[x]=1;for(int x:out)in[x]=1;for(int x:z)in[x]=0;return in;};auto ok=[&](const vector<int>&t){auto in=area(t);return flows(in,3,1)&&flows(in,2,3);};tried++;if(!ok(take))continue;good++;
  for(int i=(int)take.size()-1;i>=0;i--)if(!must[take[i]]){auto t=take;t.erase(t.begin()+i);if(ok(t))take=t;}
  auto in=area(take);for(int x:z)printf("%d ",x);printf("|");for(int x=0;x<N6;x++)if(in[x])printf(" %d",x);puts("");fflush(stdout);}
 fprintf(stderr,"%ld areas tried, %ld possible\n",tried,good);}
