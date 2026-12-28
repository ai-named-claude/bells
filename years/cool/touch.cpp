// Sets of rounds in Stedman Triples with one of them from rounds to rounds, for many lengths at once, by cooling.
// Energy: U x (ends without a partner) + A x singles + B x bobs + M x (sixes left out), each group paired as cheaply as it can be. No move is ever refused: all moves are kept sorted by cost, one is drawn by its rate, the time waited is counted.
// touch SYSTEM OUT SEED SECONDS MOVES U A B LOW HIGH MANY START|- T:M T:M ...     each T:M is a replica; neighbours are exchanged
// GAP=g in the environment: no record sets, but MANY sets at least g rounds apart
// LIST=file in the environment: only these numbers of changes are written
// TIE=t in the environment: a group is t x log2(its pairings) cheaper, so that rounds can be tied later
// OUT=k PRICE=x in the environment: x more for each six left out above or below k
// HOME6=k in the environment: the six of rounds stays in its k-th way
// OUT: "changes cost way way ..." whenever a complete set for LOW <= changes <= HIGH is cheaper than all before it for that number (or one of the first MANY)
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <cmath>
#include <vector>
#include <map>
#include <array>
#include <chrono>
#include <algorithm>
using namespace std; typedef uint64_t u64;
struct Rng{u64 a,b;void seed(u64 s){a=s*0x9E3779B97F4A7C15ull+1;b=a^0xD1B54A32D192ED03ull;for(int i=0;i<20;i++)next();}u64 next(){u64 x=a,y=b;a=y;x^=x<<23;b=x^y^(x>>17)^(y>>26);return b+y;}
  uint32_t below(uint32_t n){return (uint32_t)(((next()>>32)*(u64)n)>>32);}double u(){return ((next()>>11)+0.5)*0x1p-53;}} R;
const int Z=250,NC=501; int HOME=-1,dlo=NC,dhi=0; int nq,nf,ne,ng; vector<int> S,E1,E2,N,G,At,first,cnt; vector<array<int,3>> J; vector<const int*> tab,ftab; int OUT=-1,XX=0; vector<vector<int>> inw; vector<char> odd;
struct Rep{ int M=0; vector<int> cur; vector<uint16_t> m; int E,F,n,out; vector<int> val; vector<int> cl; vector<int> pos; vector<int> li[3*NC]; int k[3*NC];
  int one(int e){int g=G[e],x=m[g];return tab[g][x^(1<<At[e])]-tab[g][x];}
  int both(int f){return E1[f]<0?0:one(E1[f])+one(E2[f]);}
  int pen(int f){return E1[f]<0?M:HOME>=0&&S[f]==0&&f!=HOME?40:0;}
  int direct(int a,int f){int es[4]={E1[a],E2[a],E1[f],E2[f]},d=0;for(int e:es)if(e>=0){d+=one(e);m[G[e]]^=1<<At[e];}for(int e:es)if(e>=0)m[G[e]]^=1<<At[e];return d;}
  void put(int f,int c){int o=cl[f];if(o==c)return;if(o<3*NC){int p=pos[f],l=li[o][--k[o]];li[o][p]=l;pos[l]=p;}cl[f]=c;if(c<3*NC){dlo=min(dlo,c%NC);dhi=max(dhi,c%NC);li[c][k[c]]=f;pos[f]=k[c]++;}}
  void setf(int f){int q=S[f],a=cur[q],d=(odd[q]?direct(a,f):val[a]+val[f])+pen(f)-pen(a);if(d<=-Z||d>=Z){fprintf(stderr,"cost out of range: %d\n",d);exit(9);}put(f,d+Z+NC*(1+(E1[f]<0)-(E1[a]<0)));}   // class: cost, and whether a six goes out or comes in
  void init(){m.assign(ng,0);E=F=n=out=0;for(int f:cur){if(E1[f]>=0){m[G[E1[f]]]|=1<<At[E1[f]];m[G[E2[f]]]|=1<<At[E2[f]];}else out++;E+=pen(f);n+=N[f];}for(int g=0;g<ng;g++)E+=tab[g][m[g]],F+=ftab[g][m[g]];
    val.assign(nf,0);cl.assign(nf,9999);pos.assign(nf,0);for(int c=0;c<3*NC;c++){li[c].assign(nf,0);k[c]=0;}for(int f=0;f<nf;f++)val[f]=both(f);for(int f=0;f<nf;f++)if(cur[S[f]]!=f)setf(f);}
  void go(int f){int q=S[f],a=cur[q];E+=cl[f]%NC-Z;n+=N[f]-N[a];out+=(E1[f]<0)-(E1[a]<0);put(f,9999);int es[4]={E1[a],E2[a],E1[f],E2[f]};for(int e:es)if(e>=0){int g=G[e];F-=ftab[g][m[g]];m[g]^=1<<At[e];F+=ftab[g][m[g]];}cur[q]=f;
    val[a]=both(a);val[f]=both(f);for(int x=first[q];x<first[q]+cnt[q];x++)if(x!=f)setf(x);
    for(int i=0;i<4;i++){if(es[i]<0)continue;int g=G[es[i]];bool again=false;for(int j=0;j<i;j++)again|=es[j]>=0&&G[es[j]]==g;if(again)continue;
      for(int z:inw[g]){int s=S[z],v=both(z);if(cur[s]==z){if(odd[s]||v!=val[z]){val[z]=v;for(int x=first[s];x<first[s]+cnt[s];x++)if(x!=z)setf(x);}}else if(odd[s]||v!=val[z]){val[z]=v;setf(z);}}}}
};
int main(int c,char**v){FILE*f=fopen(v[1],"r");if(!f||fscanf(f,"%d%d%d%d",&nq,&nf,&ne,&ng)!=4)return 2;S.resize(nf);E1=E2=N=S;G.resize(ne);At.resize(ne);J.resize(ne);first.assign(nq,-1);cnt.assign(nq,0);inw.resize(ng);odd.assign(nq,0);
  for(int i=0;i<nf;i++){if(fscanf(f,"%d%d%d%d",&S[i],&E1[i],&E2[i],&N[i])!=4)return 2;if(first[S[i]]<0)first[S[i]]=i;cnt[S[i]]++;}for(int i=0;i<ne;i++)if(fscanf(f,"%d%d%d%d%d",&G[i],&At[i],&J[i][0],&J[i][1],&J[i][2])!=5)return 2;fclose(f);
  for(int i=0;i<nf;i++)if(E1[i]>=0){inw[G[E1[i]]].push_back(i);if(G[E2[i]]!=G[E1[i]])inw[G[E2[i]]].push_back(i);}
  for(int q=0;q<nq;q++){vector<int> g;for(int i=first[q];i<first[q]+cnt[q];i++)if(E1[i]>=0)g.push_back(G[E1[i]]),g.push_back(G[E2[i]]);sort(g.begin(),g.end());odd[q]=unique(g.begin(),g.end())!=g.end();}
  if(getenv("HOME6"))HOME=first[0]+atoi(getenv("HOME6"));
  R.seed(strtoull(v[3],0,10));double sec=atof(v[4]);int moves=atoi(v[5]),U=atoi(v[6]),co[3]={0,atoi(v[8]),atoi(v[7])},lo=atoi(v[9]),hi=atoi(v[10]),many=atoi(v[11]);
  double tie=getenv("TIE")?atof(getenv("TIE")):0;if(getenv("OUT"))OUT=atoi(getenv("OUT")),XX=atoi(getenv("PRICE"));
  map<vector<int>,int> kinds;static vector<int> tabs[8],ftabs[8];vector<vector<int>> adjs(ng,vector<int>(169,99));for(int i=0;i<ne;i++)for(int k=0;k<3;k++){auto&a=adjs[G[i]];int x=At[i],y=At[J[i][k]];a[x*13+y]=a[y*13+x]=co[k];}
  for(int g=0;g<ng;g++){auto&a=adjs[g];auto it=kinds.find(a);int z;if(it==kinds.end()){z=kinds.size();kinds[a]=z;if(z>7)return 6;vector<int> t(8192,0),u(8192,0),p(8192,0);p[0]=1;
      for(int m=1;m<8192;m++){int l=__builtin_ctz(m),r0=m&(m-1),b=U+t[r0],w=1+u[r0];for(int j=l+1;j<13;j++)if(m>>j&1&&a[l*13+j]<99){int r=r0&~(1<<j);b=min(b,t[r]+a[l*13+j]);w=min(w,u[r]);p[m]+=p[r];}t[m]=b;u[m]=w;}
      for(int m=1;m<8192;m++)if(p[m]>1)t[m]-=(int)lround(tie*log2(p[m]));tabs[z]=t;ftabs[z]=u;}else z=it->second;tab.push_back(tabs[z].data());ftab.push_back(ftabs[z].data());}
  vector<double> T;vector<int> M;for(int i=13;i<c;i++){double t;int m;if(sscanf(v[i],"%lf:%d",&t,&m)!=2)return 2;T.push_back(t);M.push_back(m);}int K=T.size();vector<vector<int>> st;
  if(strcmp(v[12],"-")){FILE*h=fopen(v[12],"r");int a,b,x;while(h&&fscanf(h,"%d%d",&a,&b)==2){vector<int> w(nq);for(int q=0;q<nq;q++){if(fscanf(h,"%d",&x)!=1)return 2;w[q]=first[q]+x;}st.push_back(w);}if(h)fclose(h);}
  vector<Rep> r(K);vector<int> at(K);vector<double> bud(K,0),sF(K,0),sE(K,0),sn(K,0);vector<u64> sw(K,0);for(int i=0;i<K;i++){at[i]=i;Rep&x=r[i];x.M=M[i];x.cur.resize(nq);for(int q=0;q<nq;q++)x.cur[q]=first[q]+R.below(q?cnt[q]-1:cnt[q]);if(!st.empty())x.cur=st[R.next()%st.size()];if(HOME>=0)x.cur[0]=HOME;x.init();}
  vector<int> best(6000,1<<30),had(6000,0);vector<long> lastr(6000,-1000000);long gap=getenv("GAP")?atol(getenv("GAP")):0;if(getenv("LIST")){for(int&b:best)b=-(1<<30);for(int&b:had)b=1<<30;FILE*h=fopen(getenv("LIST"),"r");int n;while(h&&fscanf(h,"%d",&n)==1)best[n]=1<<30,had[n]=0;if(h)fclose(h);}FILE*o=fopen(v[2],"a");auto t0=chrono::steady_clock::now();auto now=[&]{return chrono::duration<double>(chrono::steady_clock::now()-t0).count();};u64 rounds=0,mv=0,hits=0;bool stop=false;const double*w[3];vector<vector<double>> ew(K,vector<double>(3*NC));for(int i=0;i<K;i++)for(int y=0;y<3;y++)for(int d=0;d<NC;d++){int s=d-Z+(y-1)*XX;ew[i][y*NC+d]=s<=0?1:exp(-s/T[i]);}const int WARM=200;auto far=[&](int o){return OUT<0?0:XX*abs(o-OUT);};
  while(!stop){for(int i=0;i<K;i++){Rep&x=r[at[i]];int wo=-1;double t=0;auto weigh=[&]{wo=x.out;for(int y=0;y<3;y++){int s=far(wo+y-1)-far(wo);w[y]=&ew[i][s<0?0:s>0?2*NC:NC];}};
      for(int k=0;rounds<WARM?k<moves:t<bud[i];k++){if(x.out!=wo)weigh();double Q=0;for(int y=0;y<3;y++)for(int d=dlo;d<=dhi;d++)if(x.k[y*NC+d])Q+=w[y][d]*x.k[y*NC+d];t+=1/Q;double z=R.u()*Q,p=0;int d=-1;for(int y=0;y<3;y++)for(int g=dlo;g<=dhi;g++)if(x.k[y*NC+g]){d=y*NC+g;p=w[y][g];if(z<p*x.k[d]){y=3;break;}z-=p*x.k[d];}x.go(x.li[d][min((int)(z/p),x.k[d]-1)]);mv++;
        if(!x.F&&x.n>=lo&&x.n<=hi&&(OUT<0||x.out==OUT)){hits++;int e=x.E-x.M*x.out;if(e<best[x.n]&&!gap||had[x.n]<many&&(long)rounds>=lastr[x.n]+gap){lastr[x.n]=rounds;best[x.n]=min(best[x.n],e);had[x.n]++;fprintf(o,"%d %d",x.n,e);for(int q=0;q<nq;q++)fprintf(o," %d",x.cur[q]-first[q]);fprintf(o,"\n");}}}
      if(rounds<WARM)bud[i]+=t/WARM;else sF[i]+=x.F,sE[i]+=x.E-x.M*x.out,sn[i]+=x.out;}
    for(int i=rounds&1;i+1<K;i+=2){Rep&x=r[at[i]],&y=r[at[i+1]];int fx=far(x.out),fy=far(y.out);double d=(x.E+fx+(M[i+1]-M[i])*x.out)/T[i+1]+(y.E+fy+(M[i]-M[i+1])*y.out)/T[i]-(x.E+fx)/T[i]-(y.E+fy)/T[i+1];if(d<=0||R.u()<exp(-d)){swap(at[i],at[i+1]);sw[i]++;if(M[i]!=M[i+1])for(int j:{i,i+1}){r[at[j]].M=M[j];r[at[j]].init();}}}
    rounds++;if(!(rounds&15)&&now()>sec)stop=true;}
  int have=0;for(int n=lo;n<=hi;n++)have+=had[n]>0&&had[n]<1<<30;double n=max(1.0,rounds-(double)WARM);fprintf(stderr,"%.0f s rounds %llu moves %.3g complete %llu, for %d numbers\n",now(),(unsigned long long)rounds,(double)mv,(unsigned long long)hits,have);
  for(int i=0;i<K;i++)fprintf(stderr,"  T %.2f M %d faults %.1f cost %.0f left out %.1f swap %.2f\n",T[i],M[i],sF[i]/n,sE[i]/n,sn[i]/n,2.0*sw[i]/rounds);
  for(auto&x:r){int E=x.E,F=x.F;auto a=x.cl;x.init();if(E!=x.E||F!=x.F||a!=x.cl){fprintf(stderr,"WRONG BOOKS\n");return 3;}}fprintf(stderr,"books right\n");}
