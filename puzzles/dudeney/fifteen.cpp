// Shortest ways of the fifteen puzzle, exactly.
//   fifteen TABLES THREADS LIMIT LOCKED < positions
// A position is 16 numbers, row by row, 0 = the empty cell. From each position the shortest way back to
//   1 2 3 4 / 5 6 7 8 / 9 10 11 12 / 13 14 15 0
// is found by iterative deepening with additive pattern tables (7 + 7 + 1 counters, and the same mirrored at the diagonal).
// LIMIT: give up on a position when its shortest way is longer (0 = no limit). LOCKED: counters that may never move, "7,13" or "-".
// Output per position: length, number of shortest ways, one of them (as the counters move from the standard position to the given one).
#include <atomic>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <mutex>
#include <sstream>
#include <string>
#include <thread>
#include <vector>
#include <iostream>
#include <algorithm>
typedef uint32_t u32;typedef uint64_t u64;typedef uint8_t u8;
static const std::vector<int> G1={1,2,5,6,9,10,13},G2={3,4,7,8,11,12,15};static int NB[16][4],ND[16];
static u32 flood(int s,u32 fr){u32 r=1u<<s;for(;;){u32 n=r|((r<<4)|(r>>4)|((r&0x7777)<<1)|((r&0xEEEE)>>1));n&=fr;if(n==r)return r;r=n;}}
static std::vector<u8> build(const std::vector<int>&g){int k=g.size();std::vector<u8>T(1ull<<(4*k),255);std::vector<u64>seen(1ull<<(4*k+4-6),0);
 u32 s=0,occ=0;for(int i=0;i<k;i++)s|=(g[i]-1)<<(4*i),occ|=1u<<(g[i]-1);auto canon=[&](u32 p,int b){u32 o=0;for(int i=0;i<k;i++)o|=1u<<(p>>(4*i)&15);u32 r=flood(b,0xFFFF&~o);return p|(u32)__builtin_ctz(r)<<(4*k);};
 std::vector<u32>cur{canon(s,15)},nx;seen[cur[0]>>6]|=1ull<<(cur[0]&63);int d=0;u64 tot=0;while(cur.size()){nx.clear();for(u32 x:cur){tot++;u32 p=x&((1u<<(4*k))-1);int b=x>>(4*k);if(T[p]==255)T[p]=d;u32 o=0;for(int i=0;i<k;i++)o|=1u<<(p>>(4*i)&15);u32 r=flood(b,0xFFFF&~o);
   for(int i=0;i<k;i++){int c=p>>(4*i)&15;for(int j=0;j<ND[c];j++){int e=NB[c][j];if(r>>e&1){u32 q=(p&~(15u<<(4*i)))|(u32)e<<(4*i);u32 y=canon(q,c);if(!(seen[y>>6]>>(y&63)&1)){seen[y>>6]|=1ull<<(y&63);nx.push_back(y);}}}}}cur.swap(nx);d++;}
 fprintf(stderr,"table of %d counters: %llu states, deepest %d\n",k,(unsigned long long)tot,d-1);return T;}
static std::vector<u8>T1,T2;static int MIR[16],man[16][16];static int slot1[16],slot2[16];static bool locked[16];
struct S{int c[16];int pos;u32 a,b,am,bm;int m,mm;std::vector<int>path;u64 nodes=0,sols=0;std::vector<int>first;
 // a, b: positions of the counters of the two groups; am, bm: the same in the position mirrored at the diagonal, counters renamed
 int h()const{int x=T1[a]+T2[b]+m,y=T1[am]+T2[bm]+mm;return x>y?x:y;}
 void put(int t,int from,int to){if(slot1[t]>=0)a^=(u32)(from^to)<<(4*slot1[t]);else if(slot2[t]>=0)b^=(u32)(from^to)<<(4*slot2[t]);else m=man[t][to];int t2=MIR[t-1]+1,f2=MIR[from],o2=MIR[to];if(slot1[t2]>=0)am^=(u32)(f2^o2)<<(4*slot1[t2]);else if(slot2[t2]>=0)bm^=(u32)(f2^o2)<<(4*slot2[t2]);else mm=man[t2][o2];}
 void load(const int*q){a=b=am=bm=0;m=mm=0;for(int i=0;i<16;i++){c[i]=q[i];if(!q[i])pos=i;}for(int i=0;i<16;i++)if(c[i]){int t=c[i];if(slot1[t]>=0)a|=(u32)i<<(4*slot1[t]);else if(slot2[t]>=0)b|=(u32)i<<(4*slot2[t]);else m=man[t][i];int t2=MIR[t-1]+1,i2=MIR[i];if(slot1[t2]>=0)am|=(u32)i2<<(4*slot1[t2]);else if(slot2[t2]>=0)bm|=(u32)i2<<(4*slot2[t2]);else mm=man[t2][i2];}}
 bool goal()const{for(int i=0;i<15;i++)if(c[i]!=i+1)return false;return true;}
 void dfs(int g,int bound,int last){nodes++;if(g==bound){if(goal()){if(!sols)first=path;sols++;}return;}for(int j=0;j<ND[pos];j++){int e=NB[pos][j];if(e==last)continue;int t=c[e];if(locked[t])continue;int p0=pos;S sv;u32 A=a,B=b,C=am,D=bm;int M=m,MM=mm;put(t,e,p0);if(g+1+h()<=bound){c[p0]=t;c[e]=0;pos=e;path.push_back(t);dfs(g+1,bound,p0);path.pop_back();c[e]=t;c[p0]=0;pos=p0;}a=A;b=B;am=C;bm=D;m=M;mm=MM;}}
};
int main(int ac,char**av){(void)ac;std::string file=av[1];int th=atoi(av[2]),limit=atoi(av[3]);std::string lo=av[4];if(lo!="-"){std::stringstream ss(lo);std::string w;while(std::getline(ss,w,','))locked[atoi(w.c_str())]=true;}
 for(int i=0;i<16;i++){int y=i/4,x=i%4;ND[i]=0;if(y)NB[i][ND[i]++]=i-4;if(y<3)NB[i][ND[i]++]=i+4;if(x)NB[i][ND[i]++]=i-1;if(x<3)NB[i][ND[i]++]=i+1;MIR[i]=x*4+y;slot1[i]=slot2[i]=-1;}
 for(int t=1;t<16;t++)for(int i=0;i<16;i++)man[t][i]=abs((t-1)/4-i/4)+abs((t-1)%4-i%4);for(size_t i=0;i<G1.size();i++)slot1[G1[i]]=i;for(size_t i=0;i<G2.size();i++)slot2[G2[i]]=i;
 FILE*f=fopen(file.c_str(),"rb");if(f){T1.resize(1u<<28);T2.resize(1u<<28);if(fread(T1.data(),1,T1.size(),f)!=T1.size()||fread(T2.data(),1,T2.size(),f)!=T2.size())return 3;fclose(f);}else{std::thread x([]{T1=build(G1);}),y([]{T2=build(G2);});x.join();y.join();f=fopen(file.c_str(),"wb");if(!f||fwrite(T1.data(),1,T1.size(),f)!=T1.size()||fwrite(T2.data(),1,T2.size(),f)!=T2.size())return 4;fclose(f);}
 std::vector<std::vector<int>>P;std::string line;while(std::getline(std::cin,line)){std::stringstream ss(line);std::vector<int>q;int v;while(ss>>v)q.push_back(v);if(q.empty())continue;auto z=q;std::sort(z.begin(),z.end());for(int i=0;i<16;i++)if((int)z.size()!=16||z[i]!=i){fprintf(stderr,"bad line %s\n",line.c_str());return 5;}P.push_back(q);}
 std::atomic<size_t>next{0};std::mutex mu;std::atomic<int>odd{0},over{0};std::vector<std::thread>V;for(int k=0;k<th;k++)V.emplace_back([&]{for(;;){size_t i=next++;if(i>=P.size())return;const auto&q=P[i];int inv=0,bl=0;for(int x=0;x<16;x++){if(!q[x])bl=x;for(int y=x+1;y<16;y++)if(q[x]&&q[y]&&q[x]>q[y])inv++;}
   if((inv+bl/4+1)%2){odd++;continue;}S s;s.load(q.data());int bound=s.h();u64 nodes=0;for(;;bound+=2){if(limit&&bound>limit){over++;break;}s.dfs(0,bound,-1);if(s.sols){nodes=s.nodes;std::lock_guard<std::mutex>l(mu);printf("%d %llu |",bound,(unsigned long long)s.sols);for(int v:q)printf(" %d",v);printf(" |");for(size_t j=s.first.size();j--;)printf(" %d",s.first[j]);printf(" | nodes %llu\n",(unsigned long long)nodes);fflush(stdout);break;}}}});
 for(auto&t:V)t.join();fprintf(stderr,"%zu positions, %d not reachable, %d longer than the limit\n",P.size(),(int)odd,(int)over);}
