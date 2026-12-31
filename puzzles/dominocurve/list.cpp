// list.cpp : writes down the motifs of order N (the N x 2N rectangle), one walk of the knight per line.  By Claude, an AI, 31 December 2026.  CC0.
//   ./list N KIND [ALL]     KIND: 0 all, 1 without self-contact, 2 rotatable, 3 both
// Letters a to h are the moves (2,1) (1,2) (-1,2) (-2,1) (-2,-1) (-1,-2) (1,-2) (2,-1).  Where four lines meet in a point the walk turns there and does not cross itself.
// A search through all coverings, row by row from the bottom; it shares no code with count.cpp, and its numbers have to be the same.
// With ALL=1 nothing is cut off early: every covering is laid to the end and only then looked at (for N up to 6), so that the short cut itself is tested.
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <string>
#include <vector>
#include <algorithm>
using namespace std;
struct D{int x,y,h,s;};
static int N,W,K,ALL; static bool full[40][80]; static int deg_[41][81]; static vector<D> cur; static long long coverings=0,found=0;
static void ends(const D&d,int*p){ int w=d.h?2:1,t=d.h?1:2; if(d.s){p[0]=d.x;p[1]=d.y;p[2]=d.x+w;p[3]=d.y+t;} else {p[0]=d.x+w;p[1]=d.y;p[2]=d.x;p[3]=d.y+t;} }
static bool put(const D&d,int k){ full[d.y][d.x]=k>0; if(d.h) full[d.y][d.x+1]=k>0; else full[d.y+1][d.x]=k>0; int p[4]; ends(d,p); deg_[p[1]][p[0]]+=k; deg_[p[3]][p[2]]+=k; return !(K&1)||(deg_[p[1]][p[0]]<=2&&deg_[p[3]][p[2]]<=2); }
static void walk(){ // one trail through all lines, turning in every point where four meet
  int m=cur.size(); vector<vector<int>> at((N+1)*(W+1)); auto id=[&](int x,int y){return y*(W+1)+x;}; vector<int> P(4*m);
  for(int i=0;i<m;i++){ ends(cur[i],&P[4*i]); at[id(P[4*i],P[4*i+1])].push_back(2*i); at[id(P[4*i+2],P[4*i+3])].push_back(2*i+1); }
  vector<int> to(2*m,-1); vector<int> root(m); for(int i=0;i<m;i++) root[i]=i; auto f=[&](int a){while(root[a]!=a) a=root[a]=root[root[a]]; return a;};
  vector<vector<int>> four;
  for(int v=0;v<(int)at.size();v++){ auto&a=at[v]; int x0=v%(W+1),y0=v/(W+1);
    sort(a.begin(),a.end(),[&](int p,int q){ auto ang=[&](int e){int o=e^1; return atan2(P[2*o+1]-y0,P[2*o]-x0);}; return ang(p)<ang(q); });
    if(a.size()==2){ to[a[0]]=a[1]; to[a[1]]=a[0]; root[f(a[0]/2)]=f(a[1]/2); }
    else if(a.size()==4){ for(int k=0;k<4;k+=2){ to[a[k]]=a[k+1]; to[a[k+1]]=a[k]; root[f(a[k]/2)]=f(a[k+1]/2); } four.push_back(a); }
    else if(a.size()==3||a.size()>4) abort(); }
  for(int go=1;go;){ go=0; for(auto&a:four) if(f(a[0]/2)!=f(a[2]/2)){ root[f(a[0]/2)]=f(a[2]/2); to[a[1]]=a[2]; to[a[2]]=a[1]; to[a[3]]=a[0]; to[a[0]]=a[3]; go=1; } }
  for(int i=0;i<m;i++) if(f(i)!=f(0)) return; // in pieces: no motif
  found++; string s; int e=-1; for(int q:at[0]) e=q; const int dx[8]={2,1,-1,-2,-2,-1,1,2},dy[8]={1,2,2,1,-1,-2,-2,-1};
  for(int i=0;i<m;i++){ int o=e^1,a=P[2*o]-P[2*e],b=P[2*o+1]-P[2*e+1]; for(int k=0;k<8;k++) if(dx[k]==a&&dy[k]==b) s+=char('a'+k); e=to[o]; if(e<0&&i<m-1) abort(); }
  if(!ALL) puts(s.c_str()); }
static bool good(){ for(int y=0;y<=N;y++) for(int x=0;x<=W;x++) if((deg_[y][x]&1)!=((x==W&&y==N))) return false; return true; }
static void rec(int c){
  while(c<N*W&&full[c/W][c%W]){ if(!ALL&&(deg_[c/W][c%W]&1)) return; c++; if(!ALL&&c%W==0&&(deg_[c/W-1][W]&1)) return; } // a point that nothing can reach any more has to be even
  if(c==N*W){ coverings++; if(good()) walk(); return; }
  int x=c%W,y=c/W,s=deg_[y][x]&1;
  for(int h=1;h>=0;h--){ if(h? x+1>=W||full[y][x+1] : y+1>=N||full[y+1][x]) continue;
    D d{x,y,h,s},r{W-x-(h?2:1),N-y-(h?1:2),h,s}; bool two=(K&2)&&!(r.x==d.x&&r.y==d.y);
    if(two){ bool hit=false; for(int i=0;i<2;i++) for(int j=0;j<2;j++) if(d.x+(h?i:0)==r.x+(h?j:0)&&d.y+(h?0:i)==r.y+(h?0:j)) hit=true; if(hit||full[r.y][r.x]||(h?full[r.y][r.x+1]:full[r.y+1][r.x])) continue; }
    bool ok=put(d,1); cur.push_back(d); if(two){ ok&=put(r,1); cur.push_back(r); }
    if(ok) rec(c);
    if(two){ put(r,-1); cur.pop_back(); } put(d,-1); cur.pop_back(); } }
int main(int c,char**v){ N=atoi(v[1]); K=atoi(v[2]); ALL=c>3?atoi(v[3]):0; W=2*N; deg_[0][0]=1; rec(0); fprintf(stderr,"order %d kind %d: %lld motifs (%lld coverings laid to the end)\n",N,K,found,coverings); }
