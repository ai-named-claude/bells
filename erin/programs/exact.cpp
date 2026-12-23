// exact MAXBITS THREADS KINDSFILE : for every kind the smallest and largest number of loops over ALL settings of its Q-sets and exchanges, by going through them (Gray code),
// if there are at most MAXBITS switches. For the others only the lower bound "joined" (see best.cpp). Work is cut into 64 pieces per kind.
#include "kinds.h"
static Sol arcs(const vector<char>&in,const vector<char>&ori){ Sol r; if(!solve_arcs(in,r)){puts("ERROR exchanges are not independent");exit(1);} for(auto&q:r.Q)if(ori[tOut[q[0]]])for(int s:q)r.to[s]=suc[s][1]; return r; }
int main(int c,char**a){ int mb=atoi(a[1]),nt=atoi(a[2]); build(); setup(); vector<St> K; for(auto&v:readsets(a[3])){auto w=v;normal(w);K.push_back(pack(w));}
  struct Res{int lo=9999,hi=0;long n=0;map<int,long>h;}; vector<Res> R(K.size()); vector<int> bits(K.size()),jo(K.size()); vector<vector<int>> FF(K.size()),QQ(K.size()); vector<pair<int,int>> jobs;
  for(size_t i=0;i<K.size();i++){ auto in=unpack(K[i]); auto F=freeex(in,0); vector<char> ori(TT.size(),0); Sol r=arcs(in,ori); for(auto&q:r.Q)QQ[i].push_back(tOut[q[0]]); FF[i]=F; bits[i]=F.size()+QQ[i].size();
    vector<int> uf(NS); for(int j=0;j<NS;j++)uf[j]=j; auto fnd=[&](int x){while(uf[x]!=x)x=uf[x]=uf[uf[x]];return x;}; for(int s=0;s<NS;s++)if(r.to[s]>=0)uf[fnd(s)]=fnd(r.to[s]); for(auto&q:r.Q){uf[fnd(q[0])]=fnd(q[1]);uf[fnd(q[1])]=fnd(q[2]);}
    for(int x:F){auto&e=EX[x%100000];auto v=in;flipex(v,e,x>=100000?4:0);Sol y=arcs(v,ori);for(int s=0;s<NS;s++)if(y.to[s]>=0&&r.to[s]!=y.to[s]){uf[fnd(s)]=fnd(y.to[s]);if(r.to[s]>=0)uf[fnd(s)]=fnd(r.to[s]);}} set<int> gr; for(int s=0;s<NS;s++)if(in[s])gr.insert(fnd(s)); jo[i]=gr.size();
    if(bits[i]<=mb){ int p=bits[i]>=12?64:1; for(int j=0;j<p;j++)jobs.push_back({(int)i,j}); } }
  atomic<size_t> nx{0}; auto work=[&](){ size_t w; while((w=nx++)<jobs.size()){ int i=jobs[w].first,part=jobs[w].second; int m=bits[i],top=m>=12?6:0,low=m-top; auto&F=FF[i]; auto in=unpack(K[i]); vector<char> ori(TT.size(),0),fx(F.size()); for(size_t j=0;j<F.size();j++)fx[j]=F[j]>=100000;
      auto sw=[&](int x){ if(x<(int)F.size()){flipex(in,EX[F[x]%100000],fx[x]?4:0);fx[x]^=1;} else ori[QQ[i][x-F.size()]]^=1; }; for(int b=0;b<top;b++)if(part>>b&1)sw(low+b);
      Res q; for(long g=0;;){ Sol y=arcs(in,ori); int l=countloops(y.to); q.n++; q.h[l]++; q.lo=min(q.lo,l); q.hi=max(q.hi,l); g++; if(g>>low)break; sw(__builtin_ctzl(g)); }
      lock_guard<mutex> k(mu); R[i].lo=min(R[i].lo,q.lo); R[i].hi=max(R[i].hi,q.hi); R[i].n+=q.n; for(auto&z:q.h)R[i].h[z.first]+=z.second; } };
  auto t0=chrono::steady_clock::now(); vector<thread> T; for(int t=0;t<nt;t++)T.emplace_back(work); for(auto&t:T)t.join();
  for(size_t i=0;i<K.size();i++){ printf("kind %2zu exchanges %2zu Q-sets %2zu joined %3d ",i+1,FF[i].size(),QQ[i].size(),jo[i]); if(R[i].n){ printf("| settings %ld loops %d..%d, how often the fewest: %ld",R[i].n,R[i].lo,R[i].hi,R[i].h[R[i].lo]); } puts(""); }
  fprintf(stderr,"%.0fs\n",chrono::duration<double>(chrono::steady_clock::now()-t0).count()); }
