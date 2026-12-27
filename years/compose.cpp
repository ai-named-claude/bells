// compose SEED STEPS WSINGLE WIDE N... : for each number N a true touch of Stedman Triples with exactly N changes and few calls. One line each: N, kind of the first six (1 quick), which row of it is
// rounds (from 0), calls (p plain, b bob, s single). The usual start (rounds is the 4th row of a quick six) is taken wherever it fits the length; otherwise two other starts are tried.
// The way: from rounds to rounds through a few sixes; then it grows, a stretch being replaced by a longer one between the same two places (the fuller it is, the longer the stretch has to be); then it is
// polished with STEPS such exchanges for each of its calls, with the usual cooling: a bob costs 1, a single WSINGLE. The same seed gives the same touch.
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <map>
#include <string>
#include <array>
#include <random>
#include <algorithm>
#include <unordered_map>
using namespace std;typedef array<char,7> Row;
static Row ch(Row r,int c){auto s=[&](int i){swap(r[i-1],r[i]);};switch(c){case 1:s(2);s(4);s(6);break;case 3:s(1);s(4);s(6);break;case 7:s(1);s(3);s(5);break;case 5:s(1);s(3);s(6);break;case 0:s(1);s(3);break;}return r;}
static int IN[2][5]={{3,1,3,1,3},{1,3,1,3,1}},CALL[3]={7,5,0};struct St{Row r;int k;};static vector<St>S;static map<pair<Row,int>,int>num;static vector<array<int,3>>nx,pv;static vector<int>six;static map<Row,int>sixno;
static Row canon(Row r){int o=(r[0]>r[1])+(r[0]>r[2])+(r[1]>r[2]);sort(r.begin(),r.begin()+3);if(o&1){swap(r[3],r[4]);swap(r[5],r[6]);}return r;}
static int add(Row r,int k){auto p=num.emplace(make_pair(r,k),(int)S.size());if(p.second)S.push_back({r,k});return p.first->second;}
static mt19937_64 rng;static int R(int n){return rng()%n;}static vector<char>used;static double wS=8;static int KM=3,MAXW=40;static size_t LIMIT=8000;static bool growing;
struct Walk{vector<int>st,c;};struct Piece{int s;double cost;vector<signed char>c;vector<int>sx;};
static double price(int c){return growing?0:c==0?0:c==1?1:wS;}
static void walk(int s,int d,int K,bool back,vector<Piece>&out,size_t lim){Piece p;p.s=s;p.cost=0;auto rec=[&](auto&&self,int x,int left,int k)->void{if(out.size()>=lim)return;if(!left){Piece q=p;q.s=x;out.push_back(q);return;}
  int o[3]={0,1,2};for(int i=2;i>0;i--)swap(o[i],o[R(i+1)]);for(int c:o){if(c&&!k)continue;int y=back?pv[x][c]:nx[x][c],z=six[y];if(used[z])continue;used[z]=1;p.c.push_back(c);p.sx.push_back(y);double a=price(c);p.cost+=a;self(self,y,left-1,k-(c>0));p.cost-=a;p.c.pop_back();p.sx.pop_back();used[z]=0;}};rec(rec,s,d,K);}
static double gum(){return -log(-log((rng()%1000003+1)/1000005.));}
static bool trade(Walk&w,int i,int j,int n,double T,double gain){int a=w.st[i],b=w.st[j];double old=0;for(int k=i;k<j;k++)old+=price(w.c[k]);for(int k=i+1;k<j;k++)used[six[w.st[k]]]=0;
  int f=(n+1)/2,g=n-f;vector<Piece>A,B;walk(a,f,KM,false,A,LIMIT);walk(b,g,KM,true,B,LIMIT);unordered_map<int,vector<int>>by;for(size_t k=0;k<B.size();k++)by[B[k].s].push_back(k);double best=-1e9;int bA=-1,bB=-1;static vector<int>mark;static int stamp=0;mark.resize(used.size(),0);
  for(size_t k=0;k<A.size();k++){auto it=by.find(A[k].s);if(it==by.end())continue;stamp++;for(int y:A[k].sx)mark[six[y]]=stamp;for(int q:it->second){bool ok=true;for(int x=0;x<g-1&&ok;x++)ok=mark[six[B[q].sx[x]]]!=stamp;if(!ok)continue;double u=old-A[k].cost-B[q].cost+gain+T*gum();if(u>best){best=u;bA=k;bB=q;}}}
  bool go=bA>=0&&best>T*gum();if(go){vector<int>st(w.st.begin(),w.st.begin()+i+1),c(w.c.begin(),w.c.begin()+i);for(int x=0;x<f;x++){st.push_back(A[bA].sx[x]);c.push_back(A[bA].c[x]);}for(int x=g-1;x>=0;x--){c.push_back(B[bB].c[x]);st.push_back(x?B[bB].sx[x-1]:b);}
   for(size_t k=j+1;k<w.st.size();k++)st.push_back(w.st[k]);for(size_t k=j;k<w.c.size();k++)c.push_back(w.c[k]);w.st=st;w.c=c;j=i+n;}for(int k=i+1;k<j;k++)used[six[w.st[k]]]=1;return go;}
int main(int c,char**v){int seed=atoi(v[1]);long steps=atol(v[2]);wS=atof(v[3]);MAXW=atoi(v[4]);Row e={1,2,3,4,5,6,7};
 add(e,1);for(size_t i=0;i<S.size();i++){St s=S[i];Row r=s.r;for(int x:IN[s.k])r=ch(r,x);array<int,3>a;for(int q=0;q<3;q++)a[q]=add(ch(r,CALL[q]),!s.k);nx.push_back(a);}int n=S.size();pv.assign(n,{-1,-1,-1});for(int i=0;i<n;i++)for(int q=0;q<3;q++)pv[nx[i][q]][q]=i;
 six.resize(n);for(int i=0;i<n;i++)six[i]=sixno.emplace(canon(S[i].r),sixno.size()).first->second;int m=sixno.size();if(n!=10080||m!=840)return 9;
 auto at=[&](int i,int k){Row r=e;for(int x=i-1;x>=0;x--)r=ch(r,IN[k][x]);return num.at(make_pair(r,k));};
 for(int a=5;a<c;a++){int N=atoi(v[a]);rng.seed(seed*7919ull+N*104729ull);struct Way{int i,k,j,len,k2;};vector<Way>ways,usual;
  for(int k=1;k>=0;k--)for(int i=0;i<6;i++)for(int j=0;j<6;j++){int whole=N-(5-i)-(j+1);if(whole<0||whole%6)continue;int len=whole/6+1,k2=len&1?!k:k;        // len calls, len-1 whole sixes; the last six is of kind k2
    // the rows of the six of rounds that are rung: 5-i after rounds, j before it; all must differ
    vector<Row>q;Row r=e;for(int x=i;x<5;x++){r=ch(r,IN[k][x]);q.push_back(r);}r=e;for(int x=j-1;x>=0;x--){r=ch(r,IN[k2][x]);q.push_back(r);}q.push_back(e);sort(q.begin(),q.end());if(unique(q.begin(),q.end())!=q.end())continue;Way w{i,k,j,len,k2};ways.push_back(w);if(i==3&&k==1)usual.push_back(w);}
  if(!usual.empty())ways=usual;else{shuffle(ways.begin(),ways.end(),rng);if(ways.size()>2)ways.resize(2);}if(ways.empty()){printf("%d none\n",N);continue;}double bestall=1e9;string line="none";
  for(auto&W:ways){used.assign(m,0);int s=at(W.i,W.k),t=at(W.j,W.k2),LEN=W.len;used[six[s]]=1;if(six[s]!=six[t])return 7;Walk w;growing=true;
   for(int d=min(LEN,20+(LEN&1));w.c.empty();d-=2){if(d<8)break;vector<Piece>A,B;int f=(d+1)/2,g=d-f;walk(s,f,f,false,A,200000);walk(t,g,g,true,B,200000);unordered_map<int,vector<int>>by;for(size_t k=0;k<B.size();k++)by[B[k].s].push_back(k);for(auto&p:A){auto it=by.find(p.s);if(it==by.end())continue;for(int z:it->second){auto&b=B[z];bool ok=true;for(int x=0;x+1<g;x++)for(int y:p.sx)ok&=six[y]!=six[b.sx[x]];if(!ok)continue;
      w.st={s};for(int x=0;x<f;x++){w.st.push_back(p.sx[x]);w.c.push_back(p.c[x]);}for(int x=g-1;x>=0;x--){w.c.push_back(b.c[x]);w.st.push_back(x?b.sx[x-1]:t);}break;}if(!w.c.empty())break;}}
   for(size_t k=1;k+1<w.st.size();k++)used[six[w.st[k]]]=1;if(w.c.empty())continue;double best=1e9;long lim=steps*LEN/ways.size(),done=0,grown=0;
   while(done<lim){int L=w.c.size();if(growing&&L==LEN)growing=false;int len,more;double T,gain;
     if(growing){if(++grown>40000000L)break;int M=L<100?20:L<350?13:L<550?18:L<700?24:32;KM=99;LIMIT=L<700?4000:20000;len=1+R(M-2);int u=R(20);bool late=L>500;more=late?(u<11?0:u<17?2:u<19?4:-2):(u<10?2:u<13?4:u<16?-2:0);if(L+more>LEN)more=0;gain=more*1.5;T=.5;if(len+more>M)continue;}
     else{done++;KM=3;LIMIT=8000;len=2+R(MAXW-3);int u=R(10);more=u<2?2:u<4?-2:u<5?4:u<6?-4:0;gain=-1.*(abs(L+more-LEN)-abs(L-LEN));T=.35*max(0.,1-double(done)/lim)+.04;}
     if(len>L||len+more<2||len+more>MAXW)continue;int i=R(L-len+1);trade(w,i,i+len,len+more,T,gain);
     if(!growing&&(int)w.c.size()==LEN){double p=0;for(int q:w.c)p+=price(q);if(p<best-1e-9){best=p;if(p<bestall-1e-9){bestall=p;line=to_string(N)+" "+to_string(W.k)+" "+to_string(W.i)+" ";for(int q:w.c)line+="pbs"[q];}}}}}
  puts(line=="none"?(to_string(N)+" none").c_str():line.c_str());fflush(stdout);}}
