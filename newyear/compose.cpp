// compose SEED SECONDS [WSINGLE WMUSIC] : two touches of Stedman Triples, 2026 and 2027 changes, that come round, are true, and have no six in common but the one of rounds.
// A touch is a walk over sixes; it grows and is polished by exchanging pieces: a stretch of the walk is replaced by another one between the same two starts.
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <map>
#include <string>
#include <array>
#include <random>
#include <chrono>
#include <algorithm>
#include <unordered_map>
using namespace std;typedef array<char,7> Row;
static Row ch(Row r,int c){auto s=[&](int i){swap(r[i-1],r[i]);};switch(c){case 1:s(2);s(4);s(6);break;case 3:s(1);s(4);s(6);break;case 7:s(1);s(3);s(5);break;case 5:s(1);s(3);s(6);break;case 0:s(1);s(3);break;}return r;}   // 0 = single, places 5, 6 and 7
static int IN[2][5]={{3,1,3,1,3},{1,3,1,3,1}},CALL[3]={7,5,0};
struct St{Row r;int k;};static vector<St>S;static map<pair<Row,int>,int>num;static vector<array<int,3>>nx,pv;static vector<int>six;static map<Row,int>sixno;static vector<int>bonus;
// a six is the set of its rows: named by the one with the front bells in order (the back pairs change places with every step)
static Row canon(Row r){int o=(r[0]>r[1])+(r[0]>r[2])+(r[1]>r[2]);sort(r.begin(),r.begin()+3);if(o&1){swap(r[3],r[4]);swap(r[5],r[6]);}return r;}
static int add(Row r,int k){auto p=num.emplace(make_pair(r,k),(int)S.size());if(p.second)S.push_back({r,k});return p.first->second;}
static mt19937_64 rng;static int R(int n){return rng()%n;}
struct Walk{vector<int>st;vector<int>c;};            // st.size()=c.size()+1; the first and the last state lie in the six of rounds and are not counted as used
static size_t LIMIT=3000;static int MAXW=18;static vector<char>used;static double wS=1,wM=0;
struct Piece{int s;double cost;vector<signed char>c;vector<int>sx;};
static double lam=1;static int KM=3;static bool G=true;static double price(int c){return G?(c==1?0:lam):(c==0?0:c==1?1:wS);}   // while growing, runs of bobs are cheap: 84 of them cover everything
// all ways of exactly d steps from s with at most K calls over unused sixes; forward: the sixes entered, backward the same
static void walk(int s,int d,int K,bool back,bool lastfree,vector<Piece>&out,size_t lim){Piece p;p.s=s;p.cost=0;struct F{int s,i;};auto rec=[&](auto&&self,int x,int left,int k)->void{if(out.size()>=lim)return;if(!left){Piece q=p;q.s=x;out.push_back(q);return;}
  int o[3]={0,1,2};for(int i=2;i>0;i--)swap(o[i],o[R(i+1)]);for(int c:o){if(c&&!k)continue;int y=back?pv[x][c]:nx[x][c],z=six[y];if(used[z]&&!(back&&left==1&&false))continue;used[z]=1;p.c.push_back(c);p.sx.push_back(y);double a=price(c);p.cost+=a;self(self,y,left-1,k-(c>0));p.cost-=a;p.c.pop_back();p.sx.pop_back();used[z]=0;}};rec(rec,s,d,K);(void)lastfree;}
static double music(const vector<int>&sx){double m=0;for(int x:sx)m+=bonus[six[x]];return m;}
// exchange the stretch i..j of w by one of n steps; T temperature. Returns true if done
static bool trade(Walk&w,int i,int j,int n,double T,double gain){int a=w.st[i],b=w.st[j];double old=0,om=0;for(int k=i;k<j;k++)old+=price(w.c[k]);for(int k=i+1;k<j;k++){used[six[w.st[k]]]=0;om+=bonus[six[w.st[k]]];}
  // forward f steps from a, backward g steps from b; they meet in one state
  int f=(n+1)/2,g=n-f;vector<Piece>A,B;walk(a,f,KM,false,false,A,LIMIT);walk(b,g,KM,true,false,B,LIMIT);unordered_map<int,vector<int>>by;for(size_t k=0;k<B.size();k++)by[B[k].s].push_back(k);
  double best=-1e9;int bA=-1,bB=-1;int cnt=0;(void)cnt;for(size_t k=0;k<A.size();k++){auto it=by.find(A[k].s);if(it==by.end())continue;for(int q:it->second){bool ok=true;
     // sixes: A's all f (the last is the meeting state), B's first g-1.. all but its last (the meeting state)
     for(int x=0;x<g-1&&ok;x++)for(int y:A[k].sx)if(six[B[q].sx[x]]==six[y]){ok=false;break;}if(!ok)continue;double m=music(A[k].sx);for(int x=0;x<g-1;x++)m+=bonus[six[B[q].sx[x]]];
     double v=old-A[k].cost-B[q].cost+wM*(m-om)+gain;double u=v+T*-log(-log((rng()%1000003+1)/1000005.));if(u>best&&(v>-1e8)){best=u;bA=k;bB=q;}}}
  double keep=0+T*-log(-log((rng()%1000003+1)/1000005.));bool go=bA>=0&&best>keep;
  if(go){vector<int>st(w.st.begin(),w.st.begin()+i+1),c(w.c.begin(),w.c.begin()+i);for(int x=0;x<f;x++){st.push_back(A[bA].sx[x]);c.push_back(A[bA].c[x]);}for(int x=g-1;x>=0;x--){c.push_back(B[bB].c[x]);st.push_back(x?B[bB].sx[x-1]:b);}
   for(size_t k=j+1;k<w.st.size();k++)st.push_back(w.st[k]);for(size_t k=j;k<w.c.size();k++)c.push_back(w.c[k]);w.st=st;w.c=c;j=i+n;}
  for(int k=i+1;k<j;k++)used[six[w.st[k]]]=1;return go;}
int main(int c,char**v){int seed=atoi(v[1]);double sec=atof(v[2]);if(c>3)wS=atof(v[3]);if(c>4)wM=atof(v[4]);rng.seed(seed*7919+1);Row e={1,2,3,4,5,6,7};
 // the starts: rounds is row i (from 0) of a six of kind k (1 quick); the start of that six is found by going back
 auto at=[&](int i,int k){Row r=e;for(int x=i-1;x>=0;x--)r=ch(r,IN[k][x]);return make_pair(r,k);};
 add(e,1);for(size_t i=0;i<S.size();i++){St s=S[i];Row r=s.r;for(int x:IN[s.k])r=ch(r,x);array<int,3>a;for(int q=0;q<3;q++)a[q]=add(ch(r,CALL[q]),!s.k);nx.push_back(a);}
 int n=S.size();pv.assign(n,{-1,-1,-1});for(int i=0;i<n;i++)for(int q=0;q<3;q++)pv[nx[i][q]][q]=i;six.resize(n);for(int i=0;i<n;i++)six[i]=sixno.emplace(canon(S[i].r),sixno.size()).first->second;
 int m=sixno.size();if(n!=10080||m!=840)return 9;used.assign(m,0);bonus.assign(m,0);for(const char*t:{"1357246","1526374","1275346","7531246","7654321","1234576","1324576"}){Row r;for(int i=0;i<7;i++)r[i]=t[i]-'0';bonus[sixno.at(canon(r))]++;}
 int kB=R(2);auto id=[&](pair<Row,int>p){auto it=num.find(p);if(it==num.end())exit(8);return it->second;};int sA=id(at(3,1)),tA=id(at(1,1)),sB=id(at(5,kB)),tB=id(at(4,kB));used[six[sA]]=1;if(six[tA]!=six[sA]||six[sB]!=six[sA]||six[tB]!=six[sA])return 7;
 auto t0=chrono::steady_clock::now();auto el=[&]{return chrono::duration<double>(chrono::steady_clock::now()-t0).count();};
 const int LEN=338;Walk w[2];int ends[2][2]={{sA,tA},{sB,tB}};     // from the first six to the last there are 338 steps
 for(int z=0;z<2;z++){for(int d=8;;d+=2){vector<Piece>A,B;walk(ends[z][0],d/2,d/2,false,false,A,100000);walk(ends[z][1],d/2,d/2,true,false,B,100000);unordered_map<int,int>by;for(size_t k=0;k<B.size();k++)by[B[k].s]=k;bool done=false;for(auto&a:A){auto it=by.find(a.s);if(it==by.end())continue;auto&b=B[it->second];bool ok=true;for(size_t x=0;x+1<b.sx.size();x++)for(int y:a.sx)if(six[y]==six[b.sx[x]])ok=false;if(!ok)continue;
    w[z].st={ends[z][0]};for(size_t x=0;x<a.sx.size();x++){w[z].st.push_back(a.sx[x]);w[z].c.push_back(a.c[x]);}for(int x=b.sx.size()-1;x>=0;x--){w[z].c.push_back(b.c[x]);w[z].st.push_back(x?b.sx[x-1]:ends[z][1]);}done=true;break;}if(done)break;if(d>16)return 6;}for(size_t k=1;k+1<w[z].st.size();k++)used[six[w[z].st[k]]]=1;}
 double LAM=c>5?atof(v[5]):0,T0=c>6?atof(v[6]):.4;int ONLY=getenv("ONLY")?atoi(getenv("ONLY")):-1;if(getenv("WIDE")){MAXW=atoi(getenv("WIDE"));LIMIT=8000;}if(ONLY>=0){auto&o=w[1-ONLY];for(size_t k=1;k+1<o.st.size();k++)used[six[o.st[k]]]=0;o.st.clear();o.c.clear();}double grown=-1;double best=1e9;long it=0;while(el()<sec){it++;int z=ONLY>=0?ONLY:R(2);Walk&W=w[z];int L=W.c.size();bool full=L==LEN;int len=2+R(MAXW-3);if(len>L)continue;int i=R(L-len+1),j=i+len;int more=0;double T=0.25,gain=0;bool growing=grown<0;G=growing;if(growing){lam=LAM;KM=8;}else{KM=ONLY>=0?3:4;}
  if(growing){len=1+R(9);if(len>L)continue;i=R(L-len+1);j=i+len;int u=R(8);more=u<3?2:u<4?-2:u<5?10:u<6?4:0;if(L+more>LEN)more=0;if(len+more<1||len+more>13)continue;gain=more*1.;T=.5;}else{int u=R(10);more=u<2?2:u<4?-2:u<5?4:u<6?-4:0;double MU=1.;gain=-MU*(abs(L+more-LEN)-abs(L-LEN));if(len+more<1)continue;T=T0*max(0.,1-(el()-grown)/(sec-grown))+.04;}
  if(len+more>MAXW||len+more<2)continue;trade(W,i,j,len+more,T,gain);
  auto fine=[&](int q){return ONLY==1-q||w[q].c.size()==LEN;};if(grown<0&&fine(0)&&fine(1)){grown=el();if(getenv("FIRST")){printf("seed %d: long enough after %.1f s\n",seed,grown);return 0;}fprintf(stderr,"seed %d: both long enough after %.1f s\n",seed,grown);}
  if(grown>=0&&!G&&fine(0)&&fine(1)){double p=0;int cl=0,sg=0;for(auto&x:w)for(int q:x.c)p+=price(q),cl+=q>0,sg+=q==2;double mu=0;for(auto&x:w)for(size_t k=1;k+1<x.st.size();k++)mu+=bonus[six[x.st[k]]];p-=wM*mu;if(p<best-1e-9){best=p;{FILE*f=fopen(("best."+to_string(seed)).c_str(),"w");for(int y=0;y<2;y++){fprintf(f,"%d %d ",y?2027:2026,y?kB:1);for(int q:w[y].c)fputc("pbs"[q],f);fputc('\n',f);}fprintf(f,"calls %d singles %d music %.0f\n",cl,sg,mu);fclose(f);}}}}
 printf("seed %d: lengths %zu %zu of %d, best cost %.1f, %ld tries, start %d\n",seed,w[0].c.size(),w[1].c.size(),LEN,best,it,kB);}
