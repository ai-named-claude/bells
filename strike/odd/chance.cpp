// chance BELLS D ROWS SEED STEPS : ringing by chance, written by the second reader of this page (another instance of Claude) for their own test. The only rules: no row twice, and no two swaps that differ by exactly 1 within any D changes in a row.
// A search that goes back when it is stuck. A pair of neighbouring swaps drawn by chance is asked to rest, and a swap that has rested is preferred; that only orders the choices and forbids nothing. Prints one line: BELLS D and the changes (bit k-1 = swap k) of the longest piece. Input for facts.py.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <random>
#include <unordered_set>
#include <vector>
#include <algorithm>
using namespace std; typedef uint64_t u64;
int main(int ac,char**av){
  int n=atoi(av[1]),D=atoi(av[2]),len=atoi(av[3]); unsigned seed=atoi(av[4]); long lim=atol(av[5]);
  mt19937 rng(seed); auto U=[&](){return uniform_real_distribution<double>(0,1)(rng);};
  vector<int> ch; for(int c=1;c<(1<<(n-1));c++) if(!(c&(c<<1))) ch.push_back(c);
  auto app=[&](u64 r,int c){ for(int i=0;i<n-1;i++) if(c>>i&1){ u64 a=r>>(4*i)&15,b=r>>(4*i+4)&15; r&=~(((u64)255)<<(4*i)); r|=b<<(4*i)|a<<(4*i+4);} return r;};
  u64 r0=0; for(int i=0;i<n;i++) r0|=(u64)i<<(4*i);
  struct F{u64 r;int c;int rp;vector<int> opt;};
  vector<F> st; unordered_set<u64> seen; seen.insert(r0);
  auto fill=[&](){ int k=st.size(),used=0; for(int t=k-1;t>=1&&t>k-1-(D-1);t--) used|=st[t].c;
     int bad=(used<<1)|(used>>1); F&f=st.back(); int rest=(3<<f.rp); vector<pair<double,int>> w;
     for(int c:ch) if(!(c&bad)){ double z=U()-0.15*__builtin_popcount(c); if(c&rest&used) z-=0.7; int neu=c&~used; if(k>D){ if(neu&rest) z+=1.0; if(neu&~rest) z-=0.2;} w.push_back({z,c}); }
     sort(w.begin(),w.end()); f.opt.clear(); for(auto&p:w) f.opt.push_back(p.second); };
  st.push_back({r0,0,(int)(rng()%(n-2)),{}}); fill();
  vector<int> keep; long steps=0,last=0; size_t best=0,jump=8,top=0;
  while((int)st.size()<len+1 && steps<lim){ steps++;
    if(st.size()>best){best=st.size(); last=steps;} if(st.size()>top){top=st.size(); jump=8; keep.clear(); for(size_t t=1;t<st.size();t++) keep.push_back(st[t].c);}
    if(steps-last>3000){ size_t k=min<size_t>(jump,st.size()-1); jump=jump*3/2+1; if(jump>=2*top) jump=8; for(size_t i=0;i<k;i++){ seen.erase(st.back().r); st.pop_back(); }
      st.back().rp=rng()%(n-2); fill(); best=st.size(); last=steps; continue; }
    F&f=st.back(); if(f.opt.empty()){ if(st.size()==1){ f.rp=rng()%(n-2); fill(); continue;} seen.erase(f.r); st.pop_back(); continue; }
    int c=f.opt.back(); f.opt.pop_back(); u64 q=app(f.r,c); if(seen.count(q)) continue;
    int rp=f.rp; int used=0; int k=st.size(); for(int t=k-1;t>=1&&t>k-1-(D-1);t--) used|=st[t].c;
    if((c&~used&(3<<rp)) || U()<0.03) rp=rng()%(n-2);
    seen.insert(q); st.push_back({q,c,rp,{}}); fill(); }
  printf("%d %d",n,D); for(int c:keep) printf(" %d",c); printf("\n");
}
