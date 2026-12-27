// near : which sixes may stay out of a long touch, as far as both laws go (halls modulo 2, bells modulo 8)? Reads from near.in: 840 lines "h1 h2 w1..w7" (numbers of the two halls, weights), then needs "name h-bits(70 chars) w1..w7 most".
// For every need: the number of sets of 1..most sixes (none of them the first six) with this sum, up to 6. Complete: sets of 6 are looked for as three and three.
#include <cstdio>
#include <vector>
#include <algorithm>
#include <random>
#include <string>
#include <cstring>
using namespace std;typedef unsigned long long u64;
static const u64 LOW=(1ull<<21)-1,TOP=0111111100ull;                                  // key: 43 bits of a sum modulo 2 (random labels of the halls), 7 x 3 bits of sums modulo 8
static u64 M3=0;static inline u64 add(u64 a,u64 b){u64 x=a&LOW,y=b&LOW;u64 H=04444444ull;u64 s=((x&~H)+(y&~H))^((x^y)&H);return ((a^b)&~LOW)|(s&LOW);}
static inline u64 neg(u64 a){u64 r=a&~LOW;for(int i=0;i<7;i++){u64 q=(a>>(3*i))&7;r|=((8-q)&7)<<(3*i);}return r;}
int main(){mt19937_64 g(3);u64 lab[70];for(auto&l:lab)l=g()<<21;vector<u64>X;for(int i=0;i<840;i++){int a,b,w[7];scanf("%d %d",&a,&b);u64 k=lab[a]^lab[b];for(int j=0;j<7;j++){scanf("%d",w+j);k|=(u64)((w[j]+8)&7)<<(3*j);}X.push_back(k);}
 int n=X.size();vector<u64>P;P.reserve(n*n/2);for(int i=1;i<n;i++)for(int j=1;j<i;j++)P.push_back(add(X[i],X[j]));sort(P.begin(),P.end());vector<u64>T;T.reserve(98000000);for(int i=1;i<n;i++)for(int j=1;j<i;j++){u64 p=add(X[i],X[j]);for(int k=1;k<j;k++)T.push_back(add(p,X[k]));}sort(T.begin(),T.end());fprintf(stderr,"%zu pairs %zu triples\n",P.size(),T.size());
 vector<u64>Y(X.begin()+1,X.end());sort(Y.begin(),Y.end());auto cnt=[&](const vector<u64>&V,u64 k){auto r=equal_range(V.begin(),V.end(),k);return (long long)(r.second-r.first);};vector<u64>U=T;U.erase(unique(U.begin(),U.end()),U.end());vector<u64>Q=P;Q.erase(unique(Q.begin(),Q.end()),Q.end());
 char name[64],bits[100];while(scanf("%s %s",name,bits)==2){u64 k=0;for(int i=0;i<70;i++)if(bits[i]=='1')k^=lab[i];int w;for(int j=0;j<7;j++){scanf("%d",&w);k|=(u64)((w%8+8)&7)<<(3*j);}
  // sets of 4, 5, 6: a pair or a triple whose sum fits to another pair or triple; the sixes themselves are looked up, sets with a six twice are thrown away, and each set is counted once
  vector<vector<int>>sets;auto pairs_of=[&](const vector<u64>&keys,vector<pair<u64,vector<int>>>&out){for(int i=1;i<n;i++)for(int j=1;j<i;j++){u64 p=add(X[i],X[j]);if(binary_search(keys.begin(),keys.end(),p))out.push_back({p,{j,i}});}};
  auto triples_of=[&](const vector<u64>&keys,vector<pair<u64,vector<int>>>&out){vector<bool>f(1<<26,false);for(u64 q:keys)f[(q*0x9E3779B97F4A7C15ull)>>38]=true;for(int i=1;i<n;i++)for(int j=1;j<i;j++){u64 p=add(X[i],X[j]);for(int k=1;k<j;k++){u64 q=add(p,X[k]);if(f[(q*0x9E3779B97F4A7C15ull)>>38]&&binary_search(keys.begin(),keys.end(),q))out.push_back({q,{k,j,i}});}}};
  printf("%s",name);for(int l=1;l<=6;l++){sets.clear();if(l==1){for(int i=1;i<n;i++)if(X[i]==k)sets.push_back({i});}
   else{const vector<u64>&A=l<6?Q:U,&B=l<5?Q:U;vector<pair<u64,vector<int>>>a,b;
    if(l==2){vector<u64>K={k};pairs_of(K,a);for(auto&z:a)sets.push_back(z.second);}
    else if(l==3){vector<u64>K={k};if(binary_search(U.begin(),U.end(),k))triples_of(K,a);for(auto&z:a)sets.push_back(z.second);}
    else{vector<u64>ka,kb;for(u64 q:A){u64 r=add(k,neg(q));if(binary_search(B.begin(),B.end(),r)){ka.push_back(q);kb.push_back(r);}}sort(kb.begin(),kb.end());if(!ka.empty()){if(l<6)pairs_of(ka,a);else triples_of(ka,a);if(l==4)pairs_of(kb,b);else triples_of(kb,b);sort(b.begin(),b.end());
      for(auto&z:a){u64 r=add(k,neg(z.first));auto it=lower_bound(b.begin(),b.end(),make_pair(r,vector<int>()));for(;it!=b.end()&&it->first==r;++it){vector<int>s=z.second;s.insert(s.end(),it->second.begin(),it->second.end());sort(s.begin(),s.end());if(unique(s.begin(),s.end())==s.end())sets.push_back(s);if(sets.size()>4000000){sort(sets.begin(),sets.end());sets.erase(unique(sets.begin(),sets.end()),sets.end());}}}}}}
   sort(sets.begin(),sets.end());sets.erase(unique(sets.begin(),sets.end()),sets.end());printf(" %d:%zu",l,sets.size());
   if(!sets.empty()){string fn=string("sets/")+name+"."+to_string(l);FILE*f=fopen(fn.c_str(),"w");for(auto&s:sets){for(int x:s)fprintf(f,"%d ",x);fputs("\n",f);}fclose(f);}}
  puts("");fflush(stdout);}}
