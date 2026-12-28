// Ties the rounds of a set from touch.cpp into one touch: the sixes stay as they are cut, only the pairing of ends inside the groups changes (cooling on: rounds, then calls).
// tie SYSTEM SETS PART PARTS SECONDS CBOB CSINGLE [LIST]     every PARTS-th line of SETS from PART on (only the numbers of changes in the file LIST); prints touches as ring.py reads them: "changes kind at calls"; stderr: what was left in pieces
// SHOW=k in the environment: sets left with at most k rounds are printed, too, as "# changes rounds end-end ...", for finish4.py
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cmath>
#include <vector>
#include <array>
#include <string>
#include <set>
#include <chrono>
#include <algorithm>
using namespace std;typedef uint64_t u64;static u64 a_,b_;static u64 rnd(){u64 x=a_,y=b_;a_=y;x^=x<<23;b_=x^y^(x>>17)^(y>>26);return b_+y;}static double U(){return ((rnd()>>11)+.5)*0x1p-53;}
int nq,nf,ne,ng;vector<int> S,E1,E2,N,G,first,kind_;vector<array<int,3>> J;vector<string> row;vector<vector<array<int,2>>> nb;
static string change(string r,int three){for(int i=three?0:1;i+1<7;i+=2){if(three&&i==2)i=3;if(i+1<7)swap(r[i],r[i+1]);}return r;}
int main(int c,char**v){FILE*f=fopen(v[1],"r");if(!f||fscanf(f,"%d%d%d%d",&nq,&nf,&ne,&ng)!=4)return 2;S.resize(nf);E1=E2=N=S;G.resize(ne);J.resize(ne);first.assign(nq,-1);kind_.resize(ne);row.resize(ne);int x;
  for(int i=0;i<nf;i++){if(fscanf(f,"%d%d%d%d",&S[i],&E1[i],&E2[i],&N[i])!=4)return 2;if(first[S[i]]<0)first[S[i]]=i;}for(int i=0;i<ne;i++)if(fscanf(f,"%d%d%d%d%d",&G[i],&x,&J[i][0],&J[i][1],&J[i][2])!=5)return 2;
  for(int i=0;i<ne;i++){char s[16];if(fscanf(f,"%15s%d",s,&kind_[i])!=2)return 2;row[i]=s;}fclose(f);
  nb.resize(ne);for(int i=0;i<ne;i++)for(int k=0;k<3;k++){array<int,2> a{J[i][k],k},b{i,k};if(find(nb[i].begin(),nb[i].end(),a)==nb[i].end())nb[i].push_back(a);auto&z=nb[J[i][k]];if(find(z.begin(),z.end(),b)==z.end())z.push_back(b);}
  int show=getenv("SHOW")?atoi(getenv("SHOW")):0;set<int> want;if(c>8){FILE*h=fopen(v[8],"r");while(h&&fscanf(h,"%d",&x)==1)want.insert(x);if(h)fclose(h);}
  int part=atoi(v[3]),parts=atoi(v[4]);double sec=atof(v[5]),cost[3]={0,atof(v[6]),atof(v[7])};f=fopen(v[2],"r");if(!f)return 2;int n,e0;long line=-1;
  while(fscanf(f,"%d%d",&n,&e0)==2){vector<int> l(nq);bool ok=true;for(int&y:l)ok&=fscanf(f,"%d",&y)==1;if(!ok)break;line++;if(line%parts!=part||(!want.empty()&&!want.count(n)))continue;
    a_=line*0x9E3779B97F4A7C15ull+n;b_=a_^0xD1B54A32D192ED03ull;for(int i=0;i<20;i++)rnd();
    vector<int> oth(ne,-1),mate(ne,-1),seen(ne,0),sixes;vector<vector<int>> use(ng);int rows=0;for(int q=0;q<nq;q++){int w=first[q]+l[q];rows+=N[w];if(E1[w]<0)continue;oth[E1[w]]=E2[w];oth[E2[w]]=E1[w];sixes.push_back(E1[w]);use[G[E1[w]]].push_back(E1[w]);use[G[E2[w]]].push_back(E2[w]);}if(rows!=n)return 7;
    typedef vector<array<int,3>> M;vector<vector<M>> P(ng);bool bad=false;for(int g=0;g<ng;g++){M cur;auto go=[&](auto&&go,vector<int> left)->void{if(left.empty()){P[g].push_back(cur);return;}int x=left[0];for(auto&z:nb[x]){int y=z[0],k=z[1];auto it=find(left.begin()+1,left.end(),y);if(it==left.end())continue;vector<int> r;for(int z:left)if(z!=x&&z!=y)r.push_back(z);cur.push_back({x,y,k});go(go,r);cur.pop_back();}};go(go,use[g]);bad|=P[g].empty();}
    if(bad){fprintf(stderr,"%d: a group has no pairing\n",n);return 5;}
    vector<int> ch(ng,0),fr;for(int g=0;g<ng;g++)if(P[g].size()>1)fr.push_back(g);double cc=0;int stamp=0;auto set=[&](int g,int k){for(auto&t:P[g][ch[g]])cc-=cost[t[2]];ch[g]=k;for(auto&t:P[g][k]){mate[t[0]]=t[1];mate[t[1]]=t[0];cc+=cost[t[2]];}};
    for(int g=0;g<ng;g++){for(auto&t:P[g][0])cc+=cost[t[2]];set(g,rnd()%P[g].size());}
    auto blocks=[&]{stamp++;int b=0;for(int s:sixes)if(seen[s]!=stamp){b++;int x=s;do{seen[x]=stamp;x=oth[x];seen[x]=stamp;x=mate[x];}while(seen[x]!=stamp);}return b;};
    auto t0=chrono::steady_clock::now();int b=blocks(),b0=b;double E=b+cc,best=E;vector<int> keep=ch;double T=1;if(!fr.empty())for(u64 k=0;;k++){if(!(k&63)){double t=chrono::duration<double>(chrono::steady_clock::now()-t0).count();if(t>sec)break;double x=fmod(t/sec*3,1.0);T=pow(0.03,x);}
      int g=fr[rnd()%fr.size()],o=ch[g],y=rnd()%(P[g].size()-1);y+=y>=o;set(g,y);double e=blocks()+cc;if(e<=E||U()<exp((E-e)/T)){E=e;if(E<best-1e-9){best=E;keep=ch;}}else set(g,o);}
    for(int g=0;g<ng;g++)set(g,keep[g]);b=blocks();if(b>1){fprintf(stderr,"%d: %d rounds, of %d at first\n",n,b,b0);if(show&&b<=show){printf("# %d %d",n,b);for(int e=0;e<ne;e++)if(mate[e]>e)printf(" %d-%d",e,mate[e]);printf("\n");fflush(stdout);}continue;}
    int h=first[0]+l[0];string out[2];for(int s=0;s<2;s++){int e=s?E1[h]:E2[h],o=s?E2[h]:E1[h];string r=row[e];int p=0,three=!kind_[e];while(r!="1234567"){r=change(r,three);three^=1;if(++p>5)return 8;}out[s]=to_string(n)+" "+to_string(kind_[e])+" "+to_string(5-p)+" ";
      while(true){int m=mate[e];for(auto&z:nb[e])if(z[0]==m){out[s]+="pbs"[z[1]];break;}if(m==o)break;e=oth[m];}}
    printf("%s\n",min(out[0],out[1]).c_str());fflush(stdout);}
}
