// refill SEED SECONDS EXTENTS THREADS POP STEPS HOLE NODES THOT TCOLD ALPHA [START] < sorts.txt : the most of the 147 methods in EXTENTS times all 720 rows.
// Always at a true solution: every row EXTENTS times, 30 leads to an extent.  Take out HOLE/2 to 3 HOLE/2 leads that lie together, fill the hole exactly in another way (depth first, at most NODES steps), and accept as in annealing.
// Points: every method that is there 1; a sort that comes n times too often costs ALPHA n^2.  Population annealing: POP runs, STEPS temperatures from THOT to TCOLD, at each step the runs are drawn anew by weight.
// START: a file with numbers of leads (after a colon); else single-method extents.  Output: BEST n : numbers of leads.
#include <bits/stdc++.h>
#include <thread>
#include <mutex>
using namespace std; typedef mt19937_64 G; typedef unsigned char B;
int N,K,EXT; vector<array<short,24>> row; vector<int> kind,inc,need; vector<vector<int>> by; vector<vector<short>> ofrow; mutex mu; int best=0; vector<int> bestsol; chrono::steady_clock::time_point t0; double now(){ return chrono::duration<double>(chrono::steady_clock::now()-t0).count(); } double alpha;
struct Run{ G g; int hole; long nodes,left; double T; vector<int> sol; vector<int> cnt; int f,odds; double pt; vector<array<short,16>> cov; int nleft; long tries=0,moved=0; alignas(64) B res[736]; vector<int> pick,out,openr; vector<char> gone; vector<vector<short>> cd; vector<array<B,736>> cs; vector<int> mk; int ms=0; vector<vector<pair<float,int>>> od;
  double u(){ return (g()>>11)*0x1p-53; }
  int score(){ int s=0; for(int k=0;k<K;k++)s+=min(cnt[k],need[k]); return s; } double points(){ double s=0; for(int k=0;k<K;k++){ s+=min(cnt[k],need[k]); int z=cnt[k]-need[k]; if(z>0)s-=alpha*z*z; } return s; }
  bool fits(int l){ const auto&r=row[l]; for(int q:r)if(!res[q])return false; return true; }
  bool dfs(int d){ if(!nleft)return true; if(--left<0)return false; auto&src=cd[d]; auto&dst=cd[d+1]; dst.clear(); auto&c=cs[d]; c.fill(0); for(int l:src)if(fits(l)){ dst.push_back(l); for(int q:row[l])c[q]++; }
    int bc=256,b=-1; { // least count among the open rows, a random one of them
      B m=255; for(int q=0;q<720;q++){ B z=res[q]?c[q]:255; m=min(m,z); } if(!m)return false; bc=m; int st=g()%720; for(int i=0;i<720;i++){ int q=st+i; if(q>=720)q-=720; if(res[q]&&c[q]==bc){ b=q; break; } } }
    auto&o=od[d]; o.clear(); for(int l:dst){ bool h=false; for(int q:row[l])h|=q==b; if(h){ float w=u(); if(cnt[kind[l]]<need[kind[l]])w+=.7f; o.push_back({-w,l}); } } sort(o.begin(),o.end());
    for(size_t i=0;i<o.size();i++){ int l=o[i].second; for(int q:row[l])res[q]--; cnt[kind[l]]++; pick.push_back(l); nleft--; if(dfs(d+1))return true; nleft++; pick.pop_back(); cnt[kind[l]]--; for(int q:row[l])res[q]++; if(left<0)return false; } return false; }
  void index(){ cov.assign(720,{}); vector<int> n(720); for(size_t i=0;i<sol.size();i++)for(int q:row[sol[i]])cov[q][n[q]++]=i; for(int x:n)if(x!=EXT){ puts("not true"); exit(1); } }
  void start(vector<int> s){ cnt.assign(K,0); cd.resize(70); cs.resize(70); od.resize(70); mk.assign(720,0); if(s.empty())for(int e=0;e<EXT;e++){ int k=g()%K,p=e>=odds; for(int l:by[k])if(inc[l]==p)s.push_back(l); } sol=s; for(int l:sol)cnt[kind[l]]++; index(); f=score(); pt=points(); memset(res,0,736); }
  void step(){ tries++; memset(res,0,736); out.clear(); gone.assign(sol.size(),0); int want; { int miss[128],m=0; if(g()%4)for(int k=0;k<K;k++)if(cnt[k]<need[k])miss[m++]=k; int k=m?miss[g()%m]:g()%K; want=by[k][g()%by[k].size()]; }
    int lim=hole/2+g()%(hole+1); 
    while((int)out.size()<lim){ openr.clear(); for(int q:row[want])if(!res[q])openr.push_back(q);
      if(openr.empty()){ int bl=-1,bs=-1; for(int t=0;t<60;t++){ int l=g()%N,s=0; for(int q:row[l])s+=res[q]>0; if(s<24){ int z=s*4+(int)(g()%8); if(z>bs){ bs=z; bl=l; } } } if(bl<0)break; want=bl; continue; }
      ms++; for(int q:openr)mk[q]=ms; int q=openr[g()%openr.size()],bi=-1; double bw=-1; for(int z=0;z<EXT;z++){ int i=cov[q][z]; if(gone[i])continue; int s=0; for(int x:row[sol[i]])s+=mk[x]==ms; int k=kind[sol[i]]; double w=s+3*u()+(cnt[k]>need[k]?1.5:0); if(w>bw){ bw=w; bi=i; } }
      gone[bi]=1; out.push_back(bi); for(int x:row[sol[bi]])res[x]++; }
    for(int i:out)cnt[kind[sol[i]]]--; auto&c=cd[0]; c.clear(); for(int l=0;l<N;l++)if(fits(l))c.push_back(l); pick.clear(); nleft=out.size(); left=nodes; bool ok=dfs(0);
    if(!ok){ for(int l:pick)cnt[kind[l]]--; for(int i:out)cnt[kind[sol[i]]]++; return; } double p=points();
    if(p>=pt||exp((p-pt)/T)>u()){ static thread_local vector<int> a,b; a.clear(); for(int i:out)a.push_back(sol[i]); b=pick; sort(a.begin(),a.end()); sort(b.begin(),b.end()); if(a==b)return; moved++;
      for(int i:out)for(int q:row[sol[i]])for(int z=0;z<EXT;z++)if(cov[q][z]==i){ cov[q][z]=-1; break; } for(size_t i=0;i<out.size();i++){ sol[out[i]]=pick[i]; for(int q:row[pick[i]])for(int z=0;z<EXT;z++)if(cov[q][z]==-1){ cov[q][z]=out[i]; break; } }
      f=score(); pt=p; if(f>best){ lock_guard<mutex> l(mu); if(f>best){ best=f; bestsol=sol; fprintf(stderr,"%.0f s: %d methods\n",now(),best); } } }
    else { for(int l:pick)cnt[kind[l]]--; for(int i:out)cnt[kind[sol[i]]]++; } } };
int main(int c,char**v){ if(c<12)return 1; int seed=atoi(v[1]); double sec=atof(v[2]); EXT=atoi(v[3]); int TH=atoi(v[4]),POP=atoi(v[5]),STEPS=atoi(v[6]),hole=atoi(v[7]); long nodes=atol(v[8]); double hot=atof(v[9]),cold=atof(v[10]); alpha=atof(v[11]); bool draw=!getenv("ALONE");
  if(scanf("%d%d",&N,&K)!=2)return 1; row.resize(N); kind.resize(N); inc.resize(N); need.resize(K); by.resize(K); for(int i=0;i<N;i++){ int k,n,p; if(scanf("%d%d%d",&k,&n,&p)!=3)return 1; kind[i]=k; need[k]=n; inc[i]=p; by[k].push_back(i); for(auto&q:row[i]){ int x; if(scanf("%d",&x)!=1)return 1; q=x; } }
  vector<int> st; if(c>12){ ifstream f(v[12]); string w; while(f>>w&&w!=":"); int x; while(f>>x)st.push_back(x); } t0=chrono::steady_clock::now(); vector<Run> R(POP); G gg(seed+77); for(int i=0;i<POP;i++){ R[i].g.seed(seed*1000+i); R[i].odds=i%(EXT/2+1); R[i].hole=hole; R[i].nodes=nodes; R[i].start(st); }
  for(int s=0;s<STEPS;s++){ auto temp=[&](int s){ return hot*pow(cold/hot,min(1.,s/(STEPS*.95))); }; double T=temp(s); if(s&&draw){ double T0=temp(s-1); if(T<T0){ double m=-1e9,sum=0; for(auto&r:R)m=max(m,r.pt); vector<double> w; for(auto&r:R){ w.push_back(exp((r.pt-m)*(1/T-1/T0))); sum+=w.back(); } double u=(gg()>>11)*0x1p-53,acc=0; vector<int> from; int j=0; for(int i=0;i<POP;i++){ double want=(i+u)*sum/POP; while(j+1<POP&&acc+w[j]<want)acc+=w[j++]; from.push_back(j); }
        vector<vector<int>> ss; for(int j:from)ss.push_back(R[j].sol); for(int i=0;i<POP;i++)if(from[i]!=i){ R[i].sol=ss[i]; fill(R[i].cnt.begin(),R[i].cnt.end(),0); for(int l:R[i].sol)R[i].cnt[kind[l]]++; R[i].index(); R[i].f=R[i].score(); R[i].pt=R[i].points(); R[i].odds=R[from[i]].odds; } } }
    double end=sec*(s+1)/STEPS; atomic<int> nx{0}; double share=(end-now())*TH/POP; vector<thread> Th; for(int i=0;i<TH;i++)Th.emplace_back([&]{ for(;;){ int j=nx++; if(j>=POP)return; R[j].T=T; double z=now(); while(now()-z<share)for(int q=0;q<50;q++)R[j].step(); } }); for(auto&t:Th)t.join();
    if(s%max(1,STEPS/12)==STEPS/12-1){ double m=0; int hi=0,lo=999; for(auto&r:R){ m+=r.f; hi=max(hi,r.f); lo=min(lo,r.f); } fprintf(stderr,"%.0f s T %.2f methods %d to %d, mean %.1f\n",now(),T,lo,hi,m/POP); } }
  long tr=0,mo=0; for(auto&r:R){ tr+=r.tries; mo+=r.moved; } fprintf(stderr,"tries %.1f million, moved %.1f million, %.0f a second and thread\n",tr/1e6,mo/1e6,tr/sec/TH); printf("BEST %d :",best); for(int l:bestsol)printf(" %d",l); puts(""); }
