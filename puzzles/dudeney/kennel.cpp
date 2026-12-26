// Dudeney 344, The Kennel Puzzle: 20 dogs in 5 x 5 kennels, the lowest row empty; to be brought into a knight's string.
//   kennel THREADS CAP BOUND < strings      each line: 25 numbers, 0 = empty
// From each string back to 1..20 in order. Search in layers (g moves made), keeping only positions with g + h <= BOUND, where h is
// never too large (additive tables of 6 + 6 + 6 + 2 dogs, also mirrored left to right). A layer never drops a position unless it has
// more than CAP (then the ones with the smallest h stay, and the output says "beam": no proof). Complete and nothing found = proof.
#include <algorithm>
#include <atomic>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <iostream>
#include <sstream>
#include <string>
#include <thread>
#include <vector>
typedef unsigned __int128 K;typedef uint8_t u8;typedef uint32_t u32;typedef uint64_t u64;
static int NB[25][4],ND[25];static const std::vector<std::vector<int>>G={{1,2,3,6,7,8},{11,12,13,16,17,18},{4,5,9,10,14,15},{19,20}};static std::vector<std::vector<u8>>T;static int grp[21],mul[21],MIR[25],mt[21];
static std::vector<u8> build(const std::vector<int>&g){int k=g.size();u32 n=1;for(int i=0;i<k;i++)n*=25;std::vector<u8>t(n,255);std::vector<u32>c,d;u32 s=0,m=1;for(int i=0;i<k;i++){s+=(g[i]-1)*m;m*=25;}c.push_back(s);t[s]=0;for(int l=1;c.size();l++){d.clear();for(u32 x:c){int p[6];u32 y=x,o=0;for(int i=0;i<k;i++){p[i]=y%25;y/=25;o|=1u<<p[i];}m=1;for(int i=0;i<k;i++){for(int j=0;j<ND[p[i]];j++){int e=NB[p[i]][j];if(o>>e&1)continue;u32 z=x-p[i]*m+e*m;if(t[z]==255){t[z]=l;d.push_back(z);}}m*=25;}}c.swap(d);}return t;}
static inline int H(const u8*c){u32 a[4]={0,0,0,0},b[4]={0,0,0,0};for(int i=0;i<25;i++){int t=c[i];if(!t)continue;a[grp[t]]+=mul[t]*i;int u=mt[t];b[grp[u]]+=mul[u]*MIR[i];}int x=0,y=0;for(int i=0;i<4;i++)x+=T[i][a[i]],y+=T[i][b[i]];return x>y?x:y;}
static inline K pack(const u8*c){K k=0;for(int i=24;i>=0;i--)k=k<<5|c[i];return k;}static inline void unpack(K k,u8*c){for(int i=0;i<25;i++){c[i]=(u8)(k&31);k>>=5;}}
static inline u64 hs(K k){u64 a=(u64)k,b=(u64)(k>>64);a^=b*0x9E3779B97F4A7C15ull;a^=a>>32;a*=0xD6E8FEB86659FD93ull;a^=a>>32;return a;}
struct E{K k;};static const int SH=256;
int main(int ac,char**av){(void)ac;int th=atoi(av[1]);u64 cap=atoll(av[2]);int B=atoi(av[3]);for(int i=0;i<25;i++){int y=i/5,x=i%5;ND[i]=0;if(y)NB[i][ND[i]++]=i-5;if(y<4)NB[i][ND[i]++]=i+5;if(x)NB[i][ND[i]++]=i-1;if(x<4)NB[i][ND[i]++]=i+1;MIR[i]=y*5+4-x;}
 for(int t=1;t<=20;t++)mt[t]=MIR[t-1]+1;for(size_t g=0;g<G.size();g++){int m=1;for(int t:G[g]){grp[t]=g;mul[t]=m;m*=25;}}T.resize(G.size());{std::vector<std::thread>v;for(size_t g=0;g<G.size();g++)v.emplace_back([g]{T[g]=build(G[g]);});for(auto&t:v)t.join();}
 std::string line;while(std::getline(std::cin,line)){std::stringstream ss(line);u8 c0[25];int v,n=0;while(ss>>v&&n<25)c0[n++]=v;if(n!=25)continue;u8 fin[25];for(int i=0;i<25;i++)fin[i]=i<20?i+1:0;K goal=pack(fin);int h0=H(c0);
  if((B-h0)%2){printf("parity");return 2;}if(h0>B){printf("h %d > %d: impossible |%s\n",h0,B,line.c_str());fflush(stdout);continue;}
  std::vector<std::vector<std::vector<K>>>L;L.push_back(std::vector<std::vector<K>>(SH));L[0][hs(pack(c0))%SH].push_back(pack(c0));bool beam=false,found=false;u64 most=0,all=1;int g=0;
  for(;g<B&&!found;g++){std::vector<std::vector<std::vector<K>>>out(th,std::vector<std::vector<K>>(SH));std::vector<std::vector<std::vector<u8>>>outh(th,std::vector<std::vector<u8>>(SH));std::atomic<int>nx{0};auto exp=[&](int me){for(;;){int s=nx++;if(s>=SH)break;for(K k:L[g][s]){u8 c[25];unpack(k,c);for(int b=0;b<25;b++)if(!c[b])for(int j=0;j<ND[b];j++){int e=NB[b][j];if(!c[e])continue;c[b]=c[e];c[e]=0;int h=H(c);if(g+1+h<=B){K q=pack(c);int w=hs(q)%SH;out[me][w].push_back(q);outh[me][w].push_back(h);}c[e]=c[b];c[b]=0;}}}};
   std::vector<std::thread>V;for(int i=0;i<th;i++)V.emplace_back(exp,i);for(auto&t:V)t.join();V.clear();L.push_back(std::vector<std::vector<K>>(SH));auto&N=L.back();std::vector<std::vector<u8>>Nh(SH);std::atomic<u64>sum{0};std::atomic<u64>hist[128];for(auto&x:hist)x=0;nx=0;
   auto ded=[&](int){for(;;){int s=nx++;if(s>=SH)break;std::vector<K>all;size_t tot=0;for(auto&o:out)tot+=o[s].size();size_t sz=16;while(sz<tot*2+(g?L[g-1][s].size()*2:0))sz*=2;std::vector<K>tab(sz,~(K)0);auto put=[&](K q)->bool{size_t p=(hs(q)>>8)&(sz-1);while(tab[p]!=~(K)0){if(tab[p]==q)return false;p=(p+1)&(sz-1);}tab[p]=q;return true;};if(g)for(K q:L[g-1][s])put(q);for(size_t i=0;i<out.size();i++){auto&o=out[i][s];auto&oh=outh[i][s];for(size_t j=0;j<o.size();j++)if(put(o[j])){N[s].push_back(o[j]);Nh[s].push_back(oh[j]);hist[oh[j]]++;}std::vector<K>().swap(o);std::vector<u8>().swap(oh);}sum+=N[s].size();}};
   for(int i=0;i<th;i++)V.emplace_back(ded,i);for(auto&t:V)t.join();u64 n1=sum;most=std::max(most,n1);all+=n1;for(K q:N[hs(goal)%SH])if(q==goal)found=true;if(!n1){g++;break;}
   if(n1>cap&&!found){beam=true;u64 acc=0;int lim=0;while(lim<127&&acc+hist[lim]<=cap){acc+=hist[lim];lim++;}/* all with h<lim stay, of h==lim a share */double share=hist[lim]?double(cap-acc)/hist[lim]:0;for(int s=0;s<SH;s++){size_t w=0;for(size_t j=0;j<N[s].size();j++)if(Nh[s][j]<lim||(Nh[s][j]==lim&&(hs(N[s][j])>>20)%1000000<share*1000000))N[s][w++]=N[s][j];N[s].resize(w);}}}
  printf("%s %s, largest layer %llu, positions %llu |",found?("found "+std::to_string(g)).c_str():("nothing within "+std::to_string(B)).c_str(),beam?"beam":"complete",(unsigned long long)most,(unsigned long long)all);for(int i=0;i<25;i++)printf(" %d",c0[i]);printf(" |");
  if(found){K q=goal;for(int l=g;l>0;l--){u8 c[25];unpack(q,c);bool ok=false;for(int b=0;b<25&&!ok;b++)if(!c[b])for(int j=0;j<ND[b]&&!ok;j++){int e=NB[b][j];if(!c[e])continue;int d=c[e];c[b]=d;c[e]=0;K r=pack(c);auto&S=L[l-1][hs(r)%SH];if(std::find(S.begin(),S.end(),r)!=S.end()){printf(" %d-%d",d,b+1);q=r;ok=true;}else{c[e]=d;c[b]=0;}}if(!ok){printf(" ?");break;}}}
  printf("\n");fflush(stdout);}}
