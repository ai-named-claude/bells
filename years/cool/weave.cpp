// One touch of Stedman Triples at a time, by cooling: like touch.cpp, but the calls are part of the state and every separate round costs something. So it makes touches, not only sets of rounds, and touches with few calls.
// Energy: U x (ends without a partner) + A x singles + B x bobs + L x (rounds and loose pieces) + PRICE x |sixes left out - OUT|.
// A move cuts one six in another way (or takes it out, or in) and draws the calls in the groups of its ends anew, with their exact weights (table Z of each temperature). Moves are chosen by their rate without the rounds; then the change in the number of rounds decides whether the move is made.
// weave SYSTEM OUTFILE SEED SECONDS MOVES U A B L LOW HIGH START|- T T T ...
// environment: HOME6=k (the six of rounds stays in its k-th way), OUT=k, PRICE=x, LIST=file (only these numbers), STAY=a,b,c (just these sixes stay out), STOPAT=c (stop when the touch costs at most c), SETS=file (write finished sets of rounds, up to SMANY=200, at least SGAP=0 seconds apart, as start lines, with PAIRS=1 also their calls), FIRST=1 (stop at the first), FEW=file (states with the fewest loose ends so far, with their calls, for close.py; up to FMANY=40, SGAP apart). With L = 0 the rounds are not counted while ends are loose: faster
// OUTFILE: touches as ring.py reads them, each cheaper than all before it for its number of changes
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <cmath>
#include <vector>
#include <map>
#include <set>
#include <array>
#include <string>
#include <chrono>
#include <algorithm>
using namespace std; typedef uint64_t u64;
struct Rng{u64 a,b;void seed(u64 s){a=s*0x9E3779B97F4A7C15ull+1;b=a^0xD1B54A32D192ED03ull;for(int i=0;i<20;i++)next();}u64 next(){u64 x=a,y=b;a=y;x^=x<<23;b=x^y^(x>>17)^(y>>26);return b+y;}
  uint32_t below(uint32_t n){return (uint32_t)(((next()>>32)*(u64)n)>>32);}double u(){return ((next()>>11)+0.5)*0x1p-53;}} R;
const int Z0=300,NC=601,D=4; int nq,nf,ne,ng,HOME=-1,OUT=-1,XX=0,dlo=NC,dhi=0; double U_,A_,B_,L_,co[3]; vector<int> S,E1,E2,N,G,At,first,cnt,kindof,quick; vector<array<int,3>> J; vector<string> row; vector<vector<int>> inw,ends; vector<char> odd; vector<vector<array<int,2>>> nb; vector<vector<int>> adjs; int nk; vector<char> stay;
struct Heat{double T;vector<double> Z[8];vector<int> F[8];vector<double> w;                     // for one temperature: weights of the masks, their free energies in units of 1/D, rates of the classes
  void make(double t){T=t;double lu=exp(-U_/T);for(int k=0;k<nk;k++){auto&z=Z[k];z.assign(8192,0);z[0]=1;F[k].assign(8192,0);for(int m=1;m<8192;m++){int l=__builtin_ctz(m),r0=m&(m-1);double s=lu*z[r0];for(int j=l+1;j<13;j++)if(m>>j&1&&adjs[k][l*13+j]>=0)s+=exp(-co[adjs[k][l*13+j]]/T)*z[r0&~(1<<j)];z[m]=s;F[k][m]=(int)lround(-T*log(s)*D);}}
    w.assign(3*NC,0);for(int y=0;y<3;y++)for(int d=0;d<NC;d++){double s=(d-Z0)/(double)D+(y-1)*XX;w[y*NC+d]=s<=0?1:exp(-s/T);}}};
struct Rep{ Heat*h; vector<int> cur,val,cl,pos,oth,mate,call; vector<uint16_t> m; vector<int> li[3*NC]; int k[3*NC]; int n,out,loose,ns,nb_,comps; vector<int> seen; int stamp;
  int tb(int g,int x){return h->F[kindof[g]][x];}
  int one(int e){int g=G[e],x=m[g];return tb(g,x^(1<<At[e]))-tb(g,x);}
  int both(int f){return E1[f]<0?0:one(E1[f])+one(E2[f]);}
  int pen(int f){int q=S[f];return HOME>=0&&q==0&&f!=HOME||!stay.empty()&&q&&(E1[f]<0)!=(stay[q]>0)?60*D:0;}
  int direct(int a,int f){int es[4]={E1[a],E2[a],E1[f],E2[f]},d=0;for(int e:es)if(e>=0){d+=one(e);m[G[e]]^=1<<At[e];}for(int e:es)if(e>=0)m[G[e]]^=1<<At[e];return d;}
  void put(int f,int c){int o=cl[f];if(o==c)return;if(o<3*NC){int p=pos[f],l=li[o][--k[o]];li[o][p]=l;pos[l]=p;}cl[f]=c;if(c<3*NC){int d=c%NC;dlo=min(dlo,d);dhi=max(dhi,d);li[c][k[c]]=f;pos[f]=k[c]++;}}
  void setf(int f){int q=S[f],a=cur[q],d=(odd[q]?direct(a,f):val[a]+val[f])+pen(f)-pen(a);d=max(-Z0,min(Z0,d));put(f,d+Z0+NC*(1+(E1[f]<0)-(E1[a]<0)));}
  double cost()const{return A_*ns+B_*nb_;}
  int far(int o)const{return OUT<0?0:XX*abs(o-OUT);}
  double energy()const{return U_*loose+cost()+L_*comps+far(out);}
  void draw(int g){int x=m[g],K=kindof[g];auto&z=h->Z[K];auto&en=ends[g];while(x){int l=__builtin_ctz(x),r=x&(x-1);double y=R.u()*z[x];int e=en[l];bool hit=false;for(int j=l+1;j<13&&!hit;j++)if(x>>j&1&&adjs[K][l*13+j]>=0){int c=adjs[K][l*13+j];y-=exp(-co[c]/h->T)*z[r&~(1<<j)];if(y<0){int f=en[j];mate[e]=f;mate[f]=e;call[e]=call[f]=c;r&=~(1<<j);hit=true;}}if(!hit)mate[e]=-1,call[e]=-1;x=r;}}
  int count(){if(L_==0&&loose)return 0;stamp++;int b=0;for(int q=0;q<nq;q++){int e0=E1[cur[q]];if(e0<0||seen[e0]==stamp)continue;b++;int x=e0;while(true){seen[x]=stamp;int y=oth[x];seen[y]=stamp;x=mate[y];if(x<0||seen[x]==stamp)break;}if(x<0){x=mate[e0];while(x>=0&&seen[x]!=stamp){seen[x]=stamp;int y=oth[x];seen[y]=stamp;x=mate[y];}}}return b;}
  void sums(int g,int s){int x=m[g];while(x){int e=ends[g][__builtin_ctz(x)];x&=x-1;if(mate[e]<0)loose+=s;else if(e<mate[e]){if(call[e]==2)ns+=s;else if(call[e]==1)nb_+=s;}}}
  void lists(){val.assign(nf,0);cl.assign(nf,9999);for(int c=0;c<3*NC;c++)k[c]=0;for(int f=0;f<nf;f++)val[f]=both(f);for(int f=0;f<nf;f++)if(cur[S[f]]!=f)setf(f);}
  void init(){m.assign(ng,0);oth.assign(ne,-1);mate.assign(ne,-1);call.assign(ne,-1);seen.assign(ne,0);stamp=0;pos.assign(nf,0);n=out=0;for(int c=0;c<3*NC;c++)li[c].resize(nf);for(int f:cur){n+=N[f];if(E1[f]<0){out++;continue;}for(int e:{E1[f],E2[f]})m[G[e]]|=1<<At[e];oth[E1[f]]=E2[f];oth[E2[f]]=E1[f];}
    loose=ns=nb_=0;for(int g=0;g<ng;g++)draw(g),sums(g,1);comps=count();lists();}
  bool redraw(int g){if(!(m[g]&(m[g]-1)))return false;int e[13],mt[13],c[13],t=0;for(int x=m[g];x;x&=x-1){e[t]=ends[g][__builtin_ctz(x)];mt[t]=mate[e[t]];c[t]=call[e[t]];t++;}int o1=loose,o2=ns,o3=nb_;sums(g,-1);draw(g);sums(g,1);bool same=true;for(int i=0;i<t;i++)same&=mate[e[i]]==mt[i];if(same)return false;
    int z=count(),d=z-comps;if(d<=0||R.u()<exp(-L_*d/h->T)){comps=z;return true;}for(int i=0;i<t;i++)mate[e[i]]=mt[i],call[e[i]]=c[i];loose=o1;ns=o2;nb_=o3;return false;}
  bool go(int f){int q=S[f],a=cur[q],es[4]={E1[a],E2[a],E1[f],E2[f]},gs[4],t=0;static int oe[64],om[64],oc[64];int u=0,o1=loose,o2=ns,o3=nb_;for(int e:es)if(e>=0){int g=G[e];bool ag=false;for(int i=0;i<t;i++)ag|=gs[i]==g;if(!ag)gs[t++]=g;}
    for(int i=0;i<t;i++){sums(gs[i],-1);for(int e:ends[gs[i]])oe[u]=e,om[u]=mate[e],oc[u]=call[e],u++;}
    for(int e:es)if(e>=0)m[G[e]]^=1<<At[e];if(E1[a]>=0)oth[E1[a]]=oth[E2[a]]=-1;if(E1[f]>=0)oth[E1[f]]=E2[f],oth[E2[f]]=E1[f];for(int i=0;i<t;i++)for(int e:ends[gs[i]])mate[e]=call[e]=-1;for(int i=0;i<t;i++)draw(gs[i]),sums(gs[i],1);cur[q]=f;
    int z=count(),d=z-comps;if(!(d<=0||R.u()<exp(-L_*d/h->T))){cur[q]=a;for(int e:es)if(e>=0)m[G[e]]^=1<<At[e];if(E1[f]>=0)oth[E1[f]]=oth[E2[f]]=-1;if(E1[a]>=0)oth[E1[a]]=E2[a],oth[E2[a]]=E1[a];for(int i=0;i<u;i++)mate[oe[i]]=om[i],call[oe[i]]=oc[i];loose=o1;ns=o2;nb_=o3;return false;}
    comps=z;n+=N[f]-N[a];out+=(E1[f]<0)-(E1[a]<0);put(f,9999);val[a]=both(a);val[f]=both(f);for(int x=first[q];x<first[q]+cnt[q];x++)if(x!=f)setf(x);
    for(int i=0;i<t;i++)for(int y:inw[gs[i]]){int s=S[y],v=both(y);if(cur[s]==y){if(odd[s]||v!=val[y]){val[y]=v;for(int x=first[s];x<first[s]+cnt[s];x++)if(x!=y)setf(x);}}else if(odd[s]||v!=val[y]){val[y]=v;setf(y);}}return true;}
};
static string change(string r,int three){for(int i=three?0:1;i+1<7;i+=2){if(three&&i==2)i=3;if(i+1<7)swap(r[i],r[i+1]);}return r;}
static string line(Rep&x){int h=x.cur[0];string b;for(int s=0;s<2;s++){int e=s?E1[h]:E2[h],o=s?E2[h]:E1[h];string r=row[e];int p=0,three=!quick[e];while(r!="1234567"){r=change(r,three);three^=1;if(++p>5)exit(8);}string t=to_string(x.n)+" "+to_string(quick[e])+" "+to_string(5-p)+" ";while(true){t+="pbs"[x.call[e]];int m=x.mate[e];if(m==o)break;e=x.oth[m];}if(!s||t<b)b=t;}return b;}
int main(int c,char**v){FILE*f=fopen(v[1],"r");if(!f||fscanf(f,"%d%d%d%d",&nq,&nf,&ne,&ng)!=4)return 2;S.resize(nf);E1=E2=N=S;G.resize(ne);At.resize(ne);J.resize(ne);quick.resize(ne);row.resize(ne);first.assign(nq,-1);cnt.assign(nq,0);inw.resize(ng);ends.resize(ng);odd.assign(nq,0);
  for(int i=0;i<nf;i++){if(fscanf(f,"%d%d%d%d",&S[i],&E1[i],&E2[i],&N[i])!=4)return 2;if(first[S[i]]<0)first[S[i]]=i;cnt[S[i]]++;}for(int i=0;i<ne;i++)if(fscanf(f,"%d%d%d%d%d",&G[i],&At[i],&J[i][0],&J[i][1],&J[i][2])!=5)return 2;for(int i=0;i<ne;i++){char s[16];if(fscanf(f,"%15s%d",s,&quick[i])!=2)return 2;row[i]=s;}fclose(f);
  for(int i=0;i<nf;i++)if(E1[i]>=0){inw[G[E1[i]]].push_back(i);if(G[E2[i]]!=G[E1[i]])inw[G[E2[i]]].push_back(i);}for(int i=0;i<ne;i++){auto&z=ends[G[i]];if((int)z.size()<=At[i])z.resize(At[i]+1,-1);z[At[i]]=i;}
  for(int q=0;q<nq;q++){vector<int> g;for(int i=first[q];i<first[q]+cnt[q];i++)if(E1[i]>=0)g.push_back(G[E1[i]]),g.push_back(G[E2[i]]);sort(g.begin(),g.end());odd[q]=unique(g.begin(),g.end())!=g.end();}
  {vector<vector<int>> a(ng,vector<int>(169,-1));for(int i=0;i<ne;i++)for(int k=0;k<3;k++){auto&b=a[G[i]];if(J[i][k]<0)continue;int x=At[i],y=At[J[i][k]];b[x*13+y]=b[y*13+x]=k;}map<vector<int>,int> kinds;kindof.resize(ng);for(int g=0;g<ng;g++){auto it=kinds.find(a[g]);if(it==kinds.end()){kinds[a[g]]=nk;kindof[g]=nk++;adjs.push_back(a[g]);if(nk>7)return 6;}else kindof[g]=it->second;}}
  R.seed(strtoull(v[3],0,10));double sec=atof(v[4]);int moves=atoi(v[5]);U_=atof(v[6]);A_=atof(v[7]);B_=atof(v[8]);L_=atof(v[9]);co[0]=0;co[1]=B_;co[2]=A_;int lo=atoi(v[10]),hi=atoi(v[11]);auto env=[](const char*s,double d){const char*e=getenv(s);return e?atof(e):d;};if(getenv("HOME6"))HOME=first[0]+(int)env("HOME6",0);if(getenv("OUT"))OUT=(int)env("OUT",0),XX=(int)env("PRICE",3);double stopat=env("STOPAT",-1);
  if(getenv("STAY")){stay.assign(nq,0);string t=getenv("STAY");for(char*p=strtok(&t[0],",");p;p=strtok(0,","))stay[atoi(p)]=1;for(int q=1;q<nq;q++)if(E1[first[q]+cnt[q]-1]>=0)return 7;}
  vector<Heat> h;for(int i=13;i<c;i++){h.emplace_back();h.back().make(atof(v[i]));}int K=h.size();vector<vector<int>> st;if(strcmp(v[12],"-")){FILE*g=fopen(v[12],"r");int a,b,x;while(g&&fscanf(g,"%d%d",&a,&b)==2){vector<int> w(nq);for(int q=0;q<nq;q++){if(fscanf(g,"%d",&x)!=1)return 2;w[q]=first[q]+x;}st.push_back(w);}if(g)fclose(g);}
  vector<Rep> r(K);vector<int> at(K);vector<double> bud(K,0),sL(K,0),sC(K,0),sK(K,0),sO(K,0);vector<u64> sw(K,0);for(int i=0;i<K;i++){at[i]=i;Rep&x=r[i];x.h=&h[i];x.cur.resize(nq);for(int q=0;q<nq;q++)x.cur[q]=first[q]+R.below(cnt[q]-(E1[first[q]+cnt[q]-1]<0));if(!st.empty())x.cur=st[R.next()%st.size()];if(HOME>=0)x.cur[0]=HOME;if(!stay.empty())for(int q=1;q<nq;q++){int w=first[q]+cnt[q]-1;if(stay[q])x.cur[q]=w;else if(x.cur[q]==w)x.cur[q]=first[q]+R.below(cnt[q]-1);}x.init();}
  vector<double> best(6000,1e9);if(getenv("LIST")){best.assign(6000,-1);FILE*g=fopen(getenv("LIST"),"r");int n;while(g&&fscanf(g,"%d",&n)==1)best[n]=1e9;if(g)fclose(g);}
  FILE*sets=getenv("SETS")?fopen(getenv("SETS"),"a"):0;int nsets=0,smany=(int)env("SMANY",200),fmany=(int)env("FMANY",40);double fnext=0;bool pairs=getenv("PAIRS");double sgap=env("SGAP",0),snext=sgap;int few=1<<30,nfew=0;FILE*lowf=getenv("FEW")?fopen(getenv("FEW"),"a"):0;FILE*o=fopen(v[2],"a");auto t0=chrono::steady_clock::now();auto now=[&]{return chrono::duration<double>(chrono::steady_clock::now()-t0).count();};u64 rounds=0,mv=0,made=0,hits=0;bool stop=false;const int WARM=100;int low=1<<30;
  while(!stop){for(int i=0;i<K&&!stop;i++){Rep&x=r[at[i]];double*w=h[i].w.data();double t=0;
      for(int k=0;rounds<WARM?k<moves:t<bud[i]&&k<4*moves;k++){int s0=x.out==OUT||OUT<0?0:x.out<OUT?1:-1;auto wy=[&](int y){if(OUT<0||y==1)return w+NC;return s0==0?w+2*NC:(y==2)==(s0==1)?w:w+2*NC;};const double*W[3]={wy(0),wy(1),wy(2)};
        double Q=0;for(int y=0;y<3;y++)for(int d=dlo;d<=dhi;d++)if(x.k[y*NC+d])Q+=W[y][d]*x.k[y*NC+d];t+=1/Q;double z=R.u()*Q,p=0;int d=-1;for(int y=0;y<3;y++)for(int g=dlo;g<=dhi;g++)if(x.k[y*NC+g]){d=y*NC+g;p=W[y][g];if(z<p*x.k[d]){y=3;break;}z-=p*x.k[d];}
        bool a=x.go(x.li[d][min((int)(z/p),x.k[d]-1)]);mv++;made+=a;a|=x.redraw(R.below(ng));
        if(a&&lowf&&x.loose&&x.loose<=few&&x.n>=lo&&x.n<=hi&&best[x.n]>=0&&(x.loose<few||nfew<fmany&&now()>=fnext)){fnext=now()+sgap;if(x.loose<few)few=x.loose,nfew=0;nfew++;fprintf(lowf,"%d %d",x.n,x.loose);for(int q=0;q<nq;q++)fprintf(lowf," %d",x.cur[q]-first[q]);fputs(" :",lowf);for(int e=0;e<ne;e++)if(x.oth[e]>=0&&x.mate[e]>e)fprintf(lowf," %d-%d",e,x.mate[e]);fputs("\n",lowf);fflush(lowf);}
        if(a&&!x.loose&&sets&&nsets<smany&&now()>=snext&&x.n>=lo&&x.n<=hi&&best[x.n]>=0){snext=now()+sgap;fprintf(sets,"%d %d",x.n,x.comps);for(int q=0;q<nq;q++)fprintf(sets," %d",x.cur[q]-first[q]);if(pairs){fputs(" :",sets);for(int e=0;e<ne;e++)if(x.oth[e]>=0&&x.mate[e]>e)fprintf(sets," %d-%d",e,x.mate[e]);}fputs("\n",sets);fflush(sets);nsets++;if(getenv("FIRST"))stop=true;}
        if(a&&!x.loose&&x.comps<=low){if(x.comps<low)low=x.comps;if(x.comps==1&&x.n>=lo&&x.n<=hi){hits++;double e=x.cost();if(e<best[x.n]-1e-9){best[x.n]=e;fprintf(o,"%s\n",line(x).c_str());fflush(o);fprintf(stderr,"%.1f s: %d changes, %d singles, %d bobs, T %.2f\n",now(),x.n,x.ns,x.nb_,h[i].T);if(e<=stopat){stop=true;break;}}}}}
      if(rounds<WARM)bud[i]+=t/WARM;else sL[i]+=x.loose,sC[i]+=x.cost(),sK[i]+=x.comps,sO[i]+=x.out;}
    for(int i=rounds&1;i+1<K;i+=2){Rep&x=r[at[i]],&y=r[at[i+1]];double d=(1/h[i].T-1/h[i+1].T)*(x.energy()-y.energy());if(d>=0||R.u()<exp(d)){swap(at[i],at[i+1]);sw[i]++;for(int j:{i,i+1}){r[at[j]].h=&h[j];r[at[j]].lists();}}}
    rounds++;if(!(rounds&7)&&now()>sec)stop=true;}
  double n=max(1.0,rounds-(double)WARM);fprintf(stderr,"%.0f s rounds %llu moves %.3g made %.3g touches %llu fewest rounds %d\n",now(),(unsigned long long)rounds,(double)mv,(double)made,(unsigned long long)hits,low);for(int i=0;i<K;i++)fprintf(stderr,"  T %.2f loose %.1f calls %.0f pieces %.1f left out %.1f swap %.2f\n",h[i].T,sL[i]/n,sC[i]/n,sK[i]/n,sO[i]/n,2.0*sw[i]/rounds);
  for(auto&x:r){int a=x.loose,b=x.ns,e=x.nb_,k=x.comps;auto z=x.cl;x.lists();if(z!=x.cl){fprintf(stderr,"WRONG BOOKS\n");return 3;}x.loose=x.ns=x.nb_=0;for(int g=0;g<ng;g++)x.sums(g,1);if(a!=x.loose||b!=x.ns||e!=x.nb_||k!=x.count()){fprintf(stderr,"WRONG BOOKS 2\n");return 3;}}fprintf(stderr,"books right\n");}
