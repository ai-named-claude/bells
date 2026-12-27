// own check of the large numbers: is there a set of L sixes (none the six of rounds) that may stay out, by the parity of the 70 halls and the bells' sums mod 8? Complete for L<=6, which is enough from 5000 on; larger L is not tried. Same two laws as exclude.py, and the same idea as near.cpp (two sets of three).
#include <cstdio>
#include <vector>
#include <array>
#include <map>
#include <set>
#include <algorithm>
#include <random>
#include <string>
using namespace std; typedef array<int,7> R; typedef unsigned long long u;
R pn(R r,const char*fix){R q=r;for(int i=1;i<=7;){bool f=false;for(const char*c=fix;*c;c++)if(*c-'0'==i)f=true;if(f)i++;else{swap(q[i-1],q[i]);i+=2;}}return q;}
struct E{u k;int a,b,c;bool operator<(const E&o)const{return k<o.k;}};
const u W=(1ull<<28)-1,HI=0x8888888ull; // 7 nibbles mod 8 ; 36 bits xor above
u add(u x,u y){return ((x^y)&~W)|(((x&W)+(y&W))&~HI&W);} u neg(u x){return (x&~W)|((HI-(x&W))&~HI&W);}
int main(){ mt19937_64 g(20261227); vector<R> P; map<R,int> id; R r={1,2,3,4,5,6,7}; do{id[r]=P.size();P.push_back(r);}while(next_permutation(r.begin(),r.end()));
 const char*in[2][5]={{"3","1","3","1","3"},{"1","3","1","3","1"}},*cl[3]={"7","5","567"};
 vector<array<int,6>> rows(10080);vector<array<int,3>> nx(10080);vector<int> six(10080);map<set<int>,int> sn;
 for(int s=0;s<10080;s++){R x=P[s/2];rows[s][0]=s/2;for(int i=0;i<5;i++){x=pn(x,in[s&1][i]);rows[s][i+1]=id[x];}for(int j=0;j<3;j++)nx[s][j]=id[pn(x,cl[j])]*2+(1-(s&1));set<int>z(rows[s].begin(),rows[s].end());six[s]=sn.emplace(z,(int)sn.size()).first->second;}
 auto hall=[&](int row){R x=P[row];int m=0,inv=0;for(int i=0;i<4;i++){m|=1<<x[i];for(int j=i+1;j<4;j++)inv^=x[i]>x[j];}return m*2+inv;};
 auto wt=[&](int row){u w=0;for(int i=0;i<7;i++){int z=P[row][i]-1;u v=i<3?2:i<5?7:0;w|=v<<(4*z);}return w;};
 map<int,u> lab;for(int i=0;i<5040;i++)if(!lab.count(hall(i)))lab[hall(i)]=(g()|1)<<28;if(lab.size()!=70)return 1;
 vector<u> K(840);u tot=0;for(int s=0;s<10080;s++)K[six[s]]=add(lab[hall(rows[s][0])]^lab[hall(rows[s][1])],wt(rows[s][0]));for(u k:K)tot=add(tot,k);printf("all sixes together %llx\n",tot);
 // potential: level(next)=level+key(next) with halls: position = hall of the last row
 vector<u> L(10080);vector<char> se(10080,0);vector<int> q={1};se[1]=1;L[1]=add(lab[hall(rows[1][5])],0);for(size_t i=0;i<q.size();i++){int s=q[i];for(int t:nx[s]){u l=add(L[s],K[six[t]]);if(!se[t]){se[t]=1;L[t]=l;q.push_back(t);}else if(L[t]!=l){puts("law broken");return 1;}}}
 printf("both laws hold for %zu states and all calls\n",q.size()); int H=six[1];
 vector<int> O;for(int x=0;x<840;x++)if(x!=H)O.push_back(x); vector<E> T;T.reserve(98000000);int n=O.size();map<u,vector<int>> one;for(int x:O)one[K[x]].push_back(x);vector<E> D;
 for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){u p=add(K[O[i]],K[O[j]]);D.push_back({p,O[i],O[j],-1});for(int k=j+1;k<n;k++)T.push_back({add(p,K[O[k]]),O[i],O[j],O[k]});}
 sort(D.begin(),D.end());sort(T.begin(),T.end());vector<u> bm(1<<25,0);auto h=[](u k){return (k*0x9E3779B97F4A7C15ull)>>33;};for(auto&e:T)bm[h(e.k)>>6]|=1ull<<(h(e.k)&63);
 printf("%zu pairs %zu triples\n",D.size(),T.size());fflush(stdout);
 auto dis=[](vector<int> v){sort(v.begin(),v.end());return unique(v.begin(),v.end())==v.end();};
 map<pair<int,u>,string> memo; long long hits=0;
 auto look=[&](int l,u need)->string{ string&z=memo[{l,need}];if(z.size())return z; hits=0; auto say=[&](vector<int> v){string s="yes:";for(int x:v)s+=" "+to_string(x);return s;};
  auto eq=[&](vector<E>&V,u k){E e{k,0,0,0};return equal_range(V.begin(),V.end(),e);};
  if(l==0)return z=need==0?"yes: none":"no"; if(l==1)return z=one.count(need)?"yes: "+to_string(one[need][0]):"no"; if(l==2){auto p=eq(D,need);return z=p.first!=p.second?say({p.first->a,p.first->b}):"no";}
  if(l==3){auto p=eq(T,need);return z=p.first!=p.second?say({p.first->a,p.first->b,p.first->c}):"no";}
  if(l==4){for(auto&d:D)for(auto p=eq(D,add(need,neg(d.k)));p.first!=p.second;++p.first)if(dis({d.a,d.b,p.first->a,p.first->b}))return z=say({d.a,d.b,p.first->a,p.first->b});return z="no";}
  if(l==5){for(auto&d:D)for(auto p=eq(T,add(need,neg(d.k)));p.first!=p.second;++p.first)if(dis({d.a,d.b,p.first->a,p.first->b,p.first->c}))return z=say({d.a,d.b,p.first->a,p.first->b,p.first->c});return z="no";}
  if(l==6){for(auto&d:T){u k=add(need,neg(d.k));if(!(bm[h(k)>>6]>>(h(k)&63)&1))continue;for(auto p=eq(T,k);p.first!=p.second;++p.first){hits++;if(dis({d.a,d.b,d.c,p.first->a,p.first->b,p.first->c}))return z=say({d.a,d.b,d.c,p.first->a,p.first->b,p.first->c});}}return z="no";}
  return z="?";};
 vector<int> hs;for(int s=0;s<10080;s++)if(six[s]==H)hs.push_back(s);
 int bad=0;string imp;for(int N=5040;N>=5000;N--){int ways=0;string found;set<int> ls;bool q7=false;for(int a:hs)for(int b:hs){int i=0,j=0;while(rows[a][i]!=0)i++;while(rows[b][j]!=0)j++;int rest=N-(5-i)-(j+1);if(rest<0||rest%6)continue;int m=rest/6;if(m>839)continue;if(((m+1)%2==1)!=((a&1)!=(b&1)))continue;bool ok=true;for(int x=i+1;x<6;x++)for(int y=0;y<j;y++)if(rows[a][x]==rows[b][y])ok=false;if(!ok)continue;ways++;int l=839-m;ls.insert(l);
   // used whole sixes sum = (L[b]-K[H]) - L[a] ; missing = tot-K[H]-used
   u used=add(add(L[b],neg(K[H])),neg(L[a])),need=add(add(tot,neg(K[H])),neg(used)); string s=look(l,need);if(s=="?")q7=true;if(s[0]=='y'&&found.empty())found=s+"  start "+(a&1?"quick ":"slow ")+to_string(i)+" end "+(b&1?"quick ":"slow ")+to_string(j);}
   printf("%d ways %d, sixes out",N,ways);for(int l:ls)printf(" %d",l);printf(" : %s%s\n",found.empty()?"IMPOSSIBLE":found.c_str(),q7&&found.empty()?" (7 not tried)":"");fflush(stdout);if(found.empty()){bad++;imp=to_string(N)+" "+imp;}}
 printf("%d impossible: %s\n",bad,imp.c_str());}
