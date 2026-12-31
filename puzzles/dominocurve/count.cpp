// count.cpp : how many coverings of the N x 2N rectangle by dominoes have a motif (one diagonal in every domino, together
// one line from the lower left corner to the upper right one)?  Douglas McKenna, "The Art of Space-Filling Domino Curves", 2024.
//   ./count N KIND [HALF [W]]     KIND 0: all; 1: only motifs that never touch themselves; 2: the drawing may fall into pieces; HALF 1: only coverings that a half turn leaves alone
//                             W: any other width than 2N (with HALF it has to be even)
// Cell by cell, column by column.  The lower left corner of the first free cell has all its other dominoes already,
// so the diagonal of the domino laid there is forced: a covering has at most one drawing, and coverings = drawings.
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <unordered_map>
#include <string>
#include <vector>
using namespace std;
typedef unsigned __int128 u128;
static int N,KIND,HALF,WIDE;
struct St{ uint8_t a[17],b[17],c[16]; // points of this column, points of the next one: label*2+parity; cells: 0 free, 1 filled, 2+s+2*label a domino that sticks out
  bool operator==(const St&o)const{return !memcmp(this,&o,sizeof(St));} };
struct H{size_t operator()(const St&s)const{uint64_t h=1469598103934665603ull; uint64_t w[7]; memset(w,0,sizeof w); memcpy(w,&s,sizeof(St)); for(auto x:w){h^=x;h*=0x9E3779B97F4A7C15ull;h^=h>>29;} return h;}};
typedef unordered_map<St,u128,H> M;
static void norm(St&s){
  if(KIND==2){ for(int i=0;i<=N;i++){ s.a[i]&=1; s.b[i]&=1; } for(int i=0;i<N;i++) if(s.c[i]>=2) s.c[i]=2+((s.c[i]-2)&1); return; }
  uint8_t m[128]; memset(m,0,sizeof m); int k=0;
  auto f=[&](int l){ if(!l) return 0; if(!m[l]) m[l]=++k; return (int)m[l]; };
  for(int i=0;i<=N;i++) s.a[i]=f(s.a[i]>>1)*2+(s.a[i]&1);
  for(int i=0;i<=N;i++) s.b[i]=f(s.b[i]>>1)*2+(s.b[i]&1);
  for(int i=0;i<N;i++) if(s.c[i]>=2) s.c[i]=2+((s.c[i]-2)&1)+2*f((s.c[i]-2)>>1); }
static void join(St&s,int from,int to){ if(from==to) return;
  for(int i=0;i<=N;i++){ if(s.a[i]>>1==from) s.a[i]=to*2+(s.a[i]&1); if(s.b[i]>>1==from) s.b[i]=to*2+(s.b[i]&1); }
  for(int i=0;i<N;i++) if(s.c[i]>=2&&((s.c[i]-2)>>1)==from) s.c[i]=2+((s.c[i]-2)&1)+2*to; }
// a line with label l ends in point p; false if the point may not be touched again
static bool touch(St&s,uint8_t&p,int l){ int o=p>>1; if(KIND==1&&o&&!(p&1)) return false; p=l*2+((p&1)^1); if(o) join(s,o,l); return true; }
static bool alive(const St&s,int l){ for(int i=0;i<=N;i++) if(s.a[i]>>1==l||s.b[i]>>1==l) return true; for(int i=0;i<N;i++) if(s.c[i]>=2&&((s.c[i]-2)>>1)==l) return true; return false; }
static bool retire(St&s,int y){ if(s.a[y]&1) return false; int l=s.a[y]>>1; s.a[y]=0; return KIND==2||!l||alive(s,l); }
static string dec(u128 x){ string s; do s.insert(s.begin(),char('0'+(int)(x%10))),x/=10; while(x); return s; }
int main(int c,char**v){ N=atoi(v[1]); KIND=c>2?atoi(v[2]):0; HALF=c>3?atoi(v[3]):0; WIDE=c>4?atoi(v[4]):2*N; if(N>15||(HALF&&WIDE%2)) return 2;
  M cur,nxt; St s; memset(&s,0,sizeof s); s.a[0]=1; cur[s]=1; size_t top=1; int X=HALF?WIDE/2:WIDE;
  for(int x=0;x<X;x++){
    for(int y=0;y<N;y++){ nxt.clear();
      for(auto&kv:cur){ const St&o=kv.first; u128 w=kv.second; const int L=60; // a label that is not in use
        auto put=[&](St&t){ if(!retire(t,y)) return; if(y==N-1&&!retire(t,N)) return; norm(t); nxt[t]+=w; };
        if(o.c[y]==1){ St t=o; t.c[y]=0; put(t); }
        else if(o.c[y]>=2){ St t=o; int q=(o.c[y]-2)&1,l=(o.c[y]-2)>>1; t.c[y]=0; if(touch(t,t.b[q?y+1:y],l)) put(t); }
        else { int q=o.a[y]&1; // 1: the diagonal must start in the lower left corner
          if(x+1<WIDE){ St t=o; if(touch(t,t.a[q?y:y+1],L)){ t.c[y]=2+q+2*L; put(t);} }
          if(y+1<N&&o.c[y+1]==0){ St t=o; if(touch(t,t.a[q?y:y+2],L)&&touch(t,t.b[q?y+2:y],L)){ t.c[y+1]=1; put(t);} } } }
      swap(cur,nxt); if(cur.size()>top) top=cur.size(); }
    // the next column.  c[] now says what sticks out into it
    nxt.clear(); for(auto&kv:cur){ St t=kv.first; memcpy(t.a,t.b,sizeof t.a); memset(t.b,0,sizeof t.b); norm(t); nxt[t]+=kv.second; } swap(cur,nxt); }
  u128 tot=0;
  for(auto&kv:cur){ const St&t=kv.first; bool ok=true;
    if(!HALF){ for(int i=0;i<=N;i++) if((t.a[i]&1)!=(i==N)) ok=false; for(int i=0;i<N;i++) if(t.c[i]) ok=false; for(int i=0;i<=N;i++) if(t.a[i]>>1>1) ok=false; }
    else { // glue the half to its own turned copy
      int k=0; for(int i=0;i<=N;i++) if(t.a[i]>>1>k) k=t.a[i]>>1; for(int i=0;i<N;i++) if(t.c[i]>=2&&(t.c[i]-2)>>1>k) k=(t.c[i]-2)>>1;
      vector<int> p(2*k+2); for(int i=0;i<2*k+2;i++) p[i]=i; auto f=[&](int a){while(p[a]!=a) a=p[a]; return a;};
      for(int i=0;i<N&&ok;i++){ int q=N-1-i; if((t.c[i]>=2)!=(t.c[q]>=2)) ok=false; else if(t.c[i]>=2){ if(((t.c[i]^t.c[q])&1)) ok=false; p[f((t.c[i]-2)>>1)]=f(k+((t.c[q]-2)>>1)); } }
      for(int i=0;i<=N&&ok;i++){ int q=N-i,a=t.a[i]>>1,b=t.a[q]>>1; if((t.a[i]^t.a[q])&1) ok=false; if(a&&b) p[f(a)]=f(k+b); if(KIND==1&&a&&b){ int da=(t.a[i]&1)?1:2,db=(t.a[q]&1)?1:2; if(da+db>2) ok=false; } }
      int r=-1; for(int i=1;i<=2*k&&ok;i++){ if(r<0) r=f(i); else if(f(i)!=r&&KIND!=2) ok=false; } }
    if(ok) tot+=kv.second; }
  if(c>4) printf("%d rows, %d columns",N,WIDE); else printf("order %d",N);
  printf("%s%s: %s   (at most %zu states)\n",KIND==1?", without self-contact":KIND==2?", pieces allowed":"",HALF?", rotatable":"",dec(tot).c_str(),top); }
