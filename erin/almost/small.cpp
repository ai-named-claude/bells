// small.cpp : ./small K60 LINE Q MAX SECONDS SEED : all small changes of a known set of starts of Erin (line LINE of k60.txt) after which exactly Q sixes are quick and at most MAX sixes have changed (start or direction), all 5040 rows still once, plain and bob only.
// A six has six ways: three starts, slow or quick. Each way puts one start into a joint and one end into a joint (joints.py). A change is allowed if every joint has as many ends as starts and they can be paired without the forbidden connection.
// The search repairs one unbalanced joint after the other. For each change found: number of rounds even or odd (Q-sets keep that), and with Q-sets as few rounds as possible. ONE round is printed as calls. By Claude, an AI. CC0.
#include <bits/stdc++.h>
#include <assert.h>
using namespace std; typedef array<int,7> R; static const int P1[]={0,2,1,4,3,6,5},P3[]={1,0,2,4,3,6,5},P5[]={1,0,3,2,4,6,5},P7[]={1,0,3,2,5,4,6};
static R go(const R&r,const int*p){R s;for(int i=0;i<7;i++)s[i]=r[p[i]];return s;}
static bool even_(const R&r){int k=0;for(int i=0;i<7;i++)for(int j=i+1;j<7;j++)k+=r[i]>r[j];return k%2==0;}
vector<R> rows;map<R,int> ix;int cl[2520],nx[2520][2][2],sj[2520],ej[2520][2],mem[840][3];
int cur[840],qk[840];            // the way of each six: start row, quick
int bal[840];vector<int> chg;bool in[840];int Q,MX,LINE;double T0,SEC;mt19937 rng;long long nodes=0;set<vector<int>> seen;map<string,long long> tal;
vector<int> endsAt[840],startsAt[840]; // sixes that could put an end / a start into a joint (any way)
static double now(){return chrono::duration<double>(chrono::steady_clock::now().time_since_epoch()).count();}
static string nm(int i){string s;for(int c:rows[i])s+=char('1'+c);return s;}
struct Full{vector<int> st,q;};
static void finish(){vector<int> key;for(int c:chg)key.push_back(cur[c]*2+qk[c]);sort(key.begin(),key.end());if(!seen.insert(key).second)return;
  static vector<int> E[840],S[840];for(int j=0;j<840;j++)E[j].clear(),S[j].clear();for(int c=0;c<840;c++){E[ej[cur[c]][qk[c]]].push_back(c);S[sj[cur[c]]].push_back(c);}
  vector<int> to(840);vector<array<int,6>> fr;
  for(int j=0;j<840;j++){int n=E[j].size();if(!n)continue;vector<int> p(n);iota(p.begin(),p.end(),0);vector<vector<int>> ok;do{bool g=true;for(int a=0;a<n&&g;a++){int s=cur[S[j][p[a]]];g=s==nx[cur[E[j][a]]][qk[E[j][a]]][0]||s==nx[cur[E[j][a]]][qk[E[j][a]]][1];}if(g)ok.push_back(p);}while(next_permutation(p.begin(),p.end()));
    if(ok.empty()){tal["no pairing"]++;return;}for(int a=0;a<n;a++)to[E[j][a]]=S[j][ok[0][a]];if(ok.size()==2&&n==3){array<int,6> f;for(int a=0;a<3;a++)f[a]=E[j][a],f[3+a]=S[j][ok[1][a]];fr.push_back(f);}}
  vector<int> lab(840);auto count=[&]{fill(lab.begin(),lab.end(),-1);int k=0;for(int a=0;a<840;a++)if(lab[a]<0){int b=a;while(lab[b]<0)lab[b]=k,b=to[b];k++;}return k;};int k=count(),best=k;
  if(fr.size())for(int s=0;s<60*(int)fr.size()&&k>1&&s<4000;s++){auto&f=fr[rng()%fr.size()];array<int,3> o;for(int a=0;a<3;a++)o[a]=to[f[a]],to[f[a]]=f[3+a];int k2=count();if(k2<=k){k=k2;for(int a=0;a<3;a++)f[3+a]=o[a];best=min(best,k);}else for(int a=0;a<3;a++)to[f[a]]=o[a];}
  int slow=0;for(int c:chg)slow+=!qk[c];char b[99];sprintf(b,"%d slow changed, rounds %s",slow,k%2?"ODD":"even");tal[b]++;sprintf(b,"fewest rounds %3d",best);tal[b]++;
  if(k%2||best==1){static int n=0;if(n++<3||best==1){printf("line %d %s rounds %d:",LINE,k%2?"ODD":"",k);for(int c:chg)printf(" %s%c",nm(cur[c]).c_str(),"sq"[qk[c]]);puts("");}}
  if(k==1){int a=0;for(int c=0;c<840;c++)if(nm(cur[c])=="1234567")a=c;string t;int c=a;do{int d=to[c];int b=cur[d]==nx[cur[c]][qk[c]][1];t+="PBpb"[2*qk[c]+b];c=d;}while(c!=a);printf("*** ONE ROUND line %d\n%s\n%s\n",LINE,nm(cur[a]).c_str(),t.c_str());fflush(stdout);}}
static void rec(int q){nodes++;if((nodes&1023)==0&&now()-T0>SEC)return;int j=-1,bestn=1<<30;for(int c:chg){for(int x:{sj[cur[c]],ej[cur[c]][qk[c]],0})(void)x;}
  static vector<int> touched;j=-1;for(int i=0;i<840;i++)if(bal[i]){j=i;break;}(void)bestn;
  if(j<0){if(q==Q)finish();return;}if((int)chg.size()>=MX)return;
  // every six that is still unchanged and whose change touches joint j in the right direction
  int want=bal[j]>0?-1:1;static thread_local vector<int> dummy;vector<int> cand;for(int c:endsAt[j])if(!in[c])cand.push_back(c);for(int c:startsAt[j])if(!in[c]&&find(cand.begin(),cand.end(),c)==cand.end())cand.push_back(c);
  for(int c:cand){int r0=cur[c];for(int m=0;m<3;m++)for(int d=0;d<2;d++){int r=mem[c][m];if(r==r0&&!d)continue;if(q+d>Q)continue;int de=(ej[r][d]==j)-(ej[r0][0]==j)-(sj[r]==j)+(sj[r0]==j);if(de*want<=0)continue;
      bal[ej[r0][0]]--;bal[sj[r0]]++;bal[ej[r][d]]++;bal[sj[r]]--;cur[c]=r;qk[c]=d;in[c]=true;chg.push_back(c);
      int un=0;for(int e:chg){(void)e;}for(int i=0;i<840;i++)un+=abs(bal[i]);if(un<=4*(MX-(int)chg.size()))rec(q+d);
      chg.pop_back();in[c]=false;qk[c]=0;cur[c]=r0;bal[ej[r][d]]--;bal[sj[r]]++;bal[ej[r0][0]]++;bal[sj[r0]]--;}}}
int main(int ac,char**av){LINE=atoi(av[2]);Q=atoi(av[3]);MX=atoi(av[4]);SEC=atof(av[5]);rng.seed(atoi(av[6]));R r;iota(r.begin(),r.end(),0);do if(even_(r)){ix[r]=rows.size();rows.push_back(r);}while(next_permutation(r.begin(),r.end()));
  map<R,int> six,J;auto joint=[&](R e){R a=go(go(e,P7),P5),b=go(go(a,P7),P5);R m=min(e,min(a,b));auto it=J.find(m);if(it==J.end())it=J.emplace(m,(int)J.size()).first;return it->second;};
  for(int i=0;i<2520;i++){R x=rows[i],m=x;R y=x;vector<R> v{x};for(int k=0;k<5;k++){y=go(y,k%2?P1:P3);v.push_back(y);}m=min(v[0],min(v[2],v[4]));auto it=six.find(m);if(it==six.end())it=six.emplace(m,(int)six.size()).first;cl[i]=it->second;
    for(int d=0;d<2;d++){R z=x;for(int k=0;k<5;k++)z=go(z,(k+d)%2?P1:P3);ej[i][d]=joint(z);nx[i][d][0]=ix[go(z,P7)];nx[i][d][1]=ix[go(z,P5)];}sj[i]=joint(go(x,P7));}
  assert(six.size()==840&&J.size()==840);{int n[840]={0};for(int i=0;i<2520;i++)mem[cl[i]][n[cl[i]]++]=i;for(int c=0;c<840;c++)assert(n[c]==3);}
  ifstream f(av[1]);string l;for(int i=0;i<=LINE;i++)getline(f,l);istringstream g(l);string w;int n=0;while(g>>w){R x;for(int i=0;i<7;i++)x[i]=w[i]-'1';cur[cl[ix.at(x)]]=ix.at(x);n++;}assert(n==840);
  for(int c=0;c<840;c++){bal[ej[cur[c]][0]]++;bal[sj[cur[c]]]--;}for(int j=0;j<840;j++)assert(!bal[j]);
  for(int c=0;c<840;c++){set<int> a,b;for(int m=0;m<3;m++){b.insert(sj[mem[c][m]]);for(int d=0;d<2;d++)a.insert(ej[mem[c][m]][d]);}for(int j:a)endsAt[j].push_back(c);for(int j:b)startsAt[j].push_back(c);}
  T0=now();vector<int> o(840);iota(o.begin(),o.end(),0);shuffle(o.begin(),o.end(),rng);int done=0;
  for(int c:o){if(now()-T0>SEC)break;int r0=cur[c];for(int m=0;m<3;m++){int r=mem[c][m];bal[ej[r0][0]]--;bal[sj[r0]]++;bal[ej[r][1]]++;bal[sj[r]]--;cur[c]=r;qk[c]=1;in[c]=true;chg.push_back(c);rec(1);chg.pop_back();in[c]=false;qk[c]=0;cur[c]=r0;bal[ej[r][1]]--;bal[sj[r]]++;bal[ej[r0][0]]++;bal[sj[r0]]--;}done++;}
  printf("line %d Q %d up to %d changes, first sixes done %d of 840, %.0f s:",LINE,Q,MX,done,now()-T0);for(auto&t:tal)printf(" | %s: %lld",t.first.c_str(),t.second);puts("");}
