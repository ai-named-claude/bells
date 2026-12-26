// Complete breadth-first search with one or two bits per position, for the large puzzles of Dudeney.
//   big frogs N | big ring N | big garage        positions are numbered as permutations of N counters times the place of the gap
#include <algorithm>
#include <atomic>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <thread>
#include <vector>
using u64=uint64_t;static u64 F[21];static int n,N;static std::vector<std::vector<int>>adj;
// row: n+1 cells, 0 = gap. number = gap * n! + rank of the permutation of the counters read without the gap
static u64 rank_(const int*c){int g=0;int p[16],k=0;for(int i=0;i<N;i++)if(c[i])p[k++]=c[i]-1;else g=i;u64 r=0;unsigned used=0;for(int i=0;i<n;i++){int x=p[i]-__builtin_popcount(used&((1u<<p[i])-1));used|=1u<<p[i];r=r*(n-i)+x;}return g*F[n]+r;}
static void unrank(u64 r,int*c){int g=r/F[n];r%=F[n];int d[16];for(int i=n-1;i>=0;i--){d[i]=r%(n-i);r/=n-i;}unsigned freeb=(1u<<n)-1;int k=0;for(int i=0;i<N;i++){if(i==g){c[i]=0;continue;}unsigned f=freeb;for(int j=0;j<d[k];j++)f&=f-1;int b=__builtin_ctz(f);freeb^=1u<<b;c[i]=b+1;k++;}}
int main(int a,char**v){F[0]=1;for(int i=1;i<21;i++)F[i]=F[i-1]*i;std::string w=v[1];n=atoi(v[2]);N=n+1;bool ring=w=="ring";int T=a>3?atoi(v[3]):8;
 for(int i=0;i<N;i++){adj.push_back({});for(int k:{-2,-1,1,2}){int q=ring?(i+k+N)%N:i+k;if(q>=0&&q<N&&q!=i&&std::find(adj[i].begin(),adj[i].end(),q)==adj[i].end())adj[i].push_back(q);}}
 u64 tot=F[n]*N;std::vector<std::atomic<uint8_t>>*st=new std::vector<std::atomic<uint8_t>>(tot/4+1); // 2 bits: 0 new, 1 this level, 2 next level, 3 done
 auto get=[&](u64 x){return (*st)[x>>2].load(std::memory_order_relaxed)>>(2*(x&3))&3;};
 int c[16],e[16];c[0]=0;e[0]=0;for(int i=1;i<=n;i++)c[i]=i,e[i]=n+1-i;u64 s=rank_(c),goal=rank_(e);int chk[16];unrank(goal,chk);if(memcmp(chk,e,sizeof(int)*N)||rank_(chk)!=goal)return 3;
 (*st)[s>>2]=1<<(2*(s&3));u64 done=1;for(int d=0;;d++){int cur=1+d%2,nxt=3-cur;(void)nxt; // levels alternate between the marks 1 and 2; older ones become 3
  std::atomic<u64>made{0},next{0};auto work=[&]{u64 m=0;int p[16];for(;;){u64 b=next.fetch_add(1<<16);if(b>=tot/4+1)break;for(u64 y=b;y<std::min<u64>(b+(1<<16),tot/4+1);y++){uint8_t z=(*st)[y].load(std::memory_order_relaxed);if(!z)continue;for(int k=0;k<4;k++)if((z>>(2*k)&3)==cur){u64 x=y*4+k;unrank(x,p);int g=x/F[n];for(int q:adj[g]){std::swap(p[g],p[q]);u64 t=rank_(p);std::swap(p[g],p[q]);if(get(t))continue;uint8_t bit=nxt<<(2*(t&3)),old=(*st)[t>>2].load();while(!(old>>(2*(t&3))&3))if((*st)[t>>2].compare_exchange_weak(old,old|bit)){m++;break;}}(*st)[y].fetch_or(3<<(2*k));}}}made+=m;};
  std::vector<std::thread>th;for(int i=0;i<T;i++)th.emplace_back(work);for(auto&t:th)t.join();done+=made;if(get(goal)){printf("%s %d: %d moves (positions seen %llu of %llu)\n",w.c_str(),n,d+1,(unsigned long long)done,(unsigned long long)tot);return 0;}if(!made){printf("%s %d: not reachable, %llu positions\n",w.c_str(),n,(unsigned long long)done);return 0;}}}
