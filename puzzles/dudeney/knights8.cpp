// Strand 322 (1916), "Exchanging the knights": 5 x 8 squares, white knights on the lowest row, black on the highest; they change places,
// moving in turns, no knight ever attacking one of the other colour. Dudeney needed 64 moves.
//   knights8 WIDTH SECONDS BEAM THREADS [LIMIT]   LIMIT: only ways of at most so many moves: each side has LIMIT/2 moves, and a knight
//   needs at least one move for every two rows. With a limit and without "beam" in the output the result is complete.
//     breadth first, mirrored positions counted once, from both ends at once (the ends mirror each other);
// with more than BEAM positions in a layer only those with the smallest estimate stay (then it is a search, not a proof).
#include <algorithm>
#include <atomic>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <chrono>
#include <string>
#include <thread>
#include <vector>
typedef uint64_t u64;static int W,H=5;struct S{u64 w,b;bool operator<(const S&o)const{return w<o.w||(w==o.w&&b<o.b);}bool operator==(const S&o)const{return w==o.w&&b==o.b;}};static u64 KN[64];static int MIR[64],FLP[64];
static u64 att(u64 m){u64 r=0;while(m){r|=KN[__builtin_ctzll(m)];m&=m-1;}return r;}
static u64 per(u64 m,const int*p){u64 r=0;while(m){r|=1ull<<p[__builtin_ctzll(m)];m&=m-1;}return r;}
static S canon(S s){S t{per(s.w,MIR),per(s.b,MIR)};return t<s?t:s;}
static u64 hs(const S&s){u64 a=s.w*0x9E3779B97F4A7C15ull^(s.b+0x632BE59BD9B4E019ull)*0xD6E8FEB86659FD93ull;a^=a>>29;a*=0xBF58476D1CE4E5B9ull;return a^a>>32;}
// smallest number of single moves that brings a set of like knights onto a target set would need matching; the estimate used here: rows still to go
static int est(const S&s){int e=0;for(int y=0;y<H;y++){u64 r=((1ull<<W)-1)<<(y*W);e+=__builtin_popcountll(s.w&r)*((y+1)/2)+__builtin_popcountll(s.b&r)*((H-1-y+1)/2);}return e;}
static int ew(u64 w){int e=0;for(int y=1;y<H;y++)e+=__builtin_popcountll(w>>(y*W)&((1ull<<W)-1))*((y+1)/2);return e;}static int eb(u64 b){int e=0;for(int y=0;y<H-1;y++)e+=__builtin_popcountll(b>>(y*W)&((1ull<<W)-1))*((H-y)/2);return e;}
static bool has(const std::vector<std::vector<S>>&k,const S&s){auto&z=k[hs(s)%k.size()];return std::binary_search(z.begin(),z.end(),s);}
static std::vector<S> back(const std::vector<std::vector<std::vector<S>>>&keep,int d,S s){std::vector<S>o{s};for(int e=d-1;e>=0;e--){bool white=(e+1)%2==1,ok=false;S c=o.back();u64 own=white?c.w:c.b,occ=c.w|c.b;for(u64 m=own;m&&!ok;m&=m-1){int a=__builtin_ctzll(m);for(u64 t=KN[a]&~occ;t;t&=t-1){u64 n=(own&~(1ull<<a))|(t&-t);S p=canon(white?S{n,c.b}:S{c.w,n});if(has(keep[e],p)){o.push_back(p);ok=true;break;}}}if(!ok){printf("lost\n");exit(3);}}std::reverse(o.begin(),o.end());return o;}
static void show(const std::vector<std::vector<std::vector<S>>>&keep,int d,int e,int L){for(auto&z:keep[d])for(auto&s:z){S f=canon(S{s.b,s.w});if(!has(keep[e],f))continue;auto A=back(keep,d,s),B=back(keep,e,f);printf("CHAIN %d",L);for(auto&x:A)printf(" %llu,%llu",(unsigned long long)x.w,(unsigned long long)x.b);for(size_t i=B.size()-1;i-->0;)printf(" %llu,%llu",(unsigned long long)B[i].b,(unsigned long long)B[i].w);printf("\n");return;}}
int main(int ac,char**v){W=atoi(v[1]);double T=atof(v[2]);u64 beam=atoll(v[3]);int th=atoi(v[4]);int lim2=ac>5?atoi(v[5]):0;int N=W*H;for(int s=0;s<N;s++){int y=s/W,x=s%W;for(int dy=-2;dy<=2;dy++)for(int dx=-2;dx<=2;dx++)if(abs(dy*dx)==2){int a=y+dy,b=x+dx;if(a>=0&&a<H&&b>=0&&b<W)KN[s]|=1ull<<(a*W+b);}MIR[s]=y*W+W-1-x;FLP[s]=(H-1-y)*W+x;}
 u64 row=(1ull<<W)-1;S st{row<<(W*(H-1)),row},go{row,row<<(W*(H-1))};auto t0=std::chrono::steady_clock::now();
 // layer d: positions reached after d moves with White moving first (even d: White to move)
 const int SH=1024;std::vector<std::vector<S>>cur(SH),pre(SH),pre2(SH);st=canon(st);cur[hs(st)%SH].push_back(st);u64 all=1;bool cut=false;std::vector<std::vector<std::vector<S>>>keep{cur};int best=1<<29;
 // meeting: a position after d moves, seen from the end: turn the board upside down and change colours. The way back is a way of the same kind,
 // but Black made the last move when the number of moves is even; so a middle position after d moves with White to move matches a flipped one after d' moves.
 for(int d=1;;d++){bool white=d%2==1;int left=lim2?lim2/2-(d+1)/2:0,leftb=lim2?lim2/2-d/2:0;std::vector<std::vector<std::vector<S>>>out(th,std::vector<std::vector<S>>(SH));std::atomic<int>nx{0};auto ex=[&](int me){for(;;){int k=nx++;if(k>=SH)break;for(const S&s:cur[k]){u64 own=white?s.w:s.b,foe=white?s.b:s.w,bad=att(foe),occ=s.w|s.b;for(u64 m=own;m;m&=m-1){int a=__builtin_ctzll(m);for(u64 t=KN[a]&~occ&~bad;t;t&=t-1){u64 n=(own&~(1ull<<a))|(t&-t);if(lim2&&(white?ew(n)>left:eb(n)>leftb))continue;S q=canon(white?S{n,s.b}:S{s.w,n});out[me][hs(q)%SH].push_back(q);}}}}};
  {std::vector<std::thread>V;for(int i=0;i<th;i++)V.emplace_back(ex,i);for(auto&t:V)t.join();}
  std::vector<std::vector<S>>nw(SH);std::atomic<u64>sum{0};std::atomic<u64>hist[200];for(auto&x:hist)x=0;nx=0;auto de=[&](int){for(;;){int k=nx++;if(k>=SH)break;std::vector<S>&z=nw[k];for(auto&o:out){z.insert(z.end(),o[k].begin(),o[k].end());std::vector<S>().swap(o[k]);}std::sort(z.begin(),z.end());z.erase(std::unique(z.begin(),z.end()),z.end());if(d>=2&&pre[k].size()){std::vector<S>y;std::set_difference(z.begin(),z.end(),pre[k].begin(),pre[k].end(),std::back_inserter(y));z.swap(y);}sum+=z.size();if(sum>beam||1)for(auto&s:z)hist[est(s)]++;}};
  {std::vector<std::thread>V;for(int i=0;i<th;i++)V.emplace_back(de,i);for(auto&t:V)t.join();}
  if(!sum||(lim2&&2*d>lim2)){printf("%d x %d: no way%s, %llu positions%s\n",H,W,lim2?(" within "+std::to_string(lim2)+" moves").c_str():" at all",(unsigned long long)all,cut?" (beam)":"");return 0;}
  if(sum>beam){cut=true;u64 acc=0;int lim=0;while(lim<199&&acc+hist[lim]<=beam){acc+=hist[lim];lim++;}double sh=hist[lim]?double(beam-acc)/hist[lim]:0;u64 left=0;for(auto&z:nw){size_t w=0;for(auto&s:z){int e=est(s);if(e<lim||(e==lim&&(hs(s)>>20)%1000000<sh*1000000))z[w++]=s;}z.resize(w);left+=w;}}
  all+=sum;double el=std::chrono::duration<double>(std::chrono::steady_clock::now()-t0).count();int me=0;while(!hist[me])me++;printf("after %d moves: %llu positions%s, nearest %d, %.0f s\n",d,(unsigned long long)sum,cut?" (beam)":"",me,el);fflush(stdout);
  // done?
  S g=canon(go);{auto&z=nw[hs(g)%SH];if(std::binary_search(z.begin(),z.end(),g)){printf("%d x %d: exchanged in %d moves%s\n",H,W,d,cut?" (found with a beam, no proof)":" (fewest)");return 0;}}
  // the middle. A way of L moves read backwards and with the colours changed is again such a way when L is even (it always is: every knight's move
  // changes the colour of its square, and both sides start and end on as many light squares as dark ones, or the same ones; so each side makes an
  // even number of moves and L is a multiple of 4). So L = d + e is possible when a position of layer d is a colour-changed one of layer e.
  keep.push_back(nw);{int bestL=1<<30;for(int e=d;e>=1&&e>=d-40;e--){int L=d+e;if(L%4||(int)keep.size()<=e)continue;std::atomic<bool>hit{false};nx=0;auto mt=[&](int){for(;;){int k=nx++;if(k>=SH||hit)break;for(auto&s:keep[d][k]){S f=canon(S{s.b,s.w});int j=hs(f)%SH;if(std::binary_search(keep[e][j].begin(),keep[e][j].end(),f)){hit=true;break;}}}};std::vector<std::thread>V;for(int i=0;i<th;i++)V.emplace_back(mt,i);for(auto&t:V)t.join();if(hit)bestL=std::min(bestL,L);if(hit&&L<best&&L<=bestL){show(keep,d,e,L);}}
   if(bestL<1<<30){printf("   layers meet: %d moves%s\n",bestL,cut?" (beam: no proof)":" (complete)");fflush(stdout);if(bestL<best)best=bestL;}if(best<=2*d){printf("%d x %d: %d moves%s\n",H,W,best,cut?", found with a beam":", the fewest");return 0;}}
  pre.swap(cur);cur.swap(nw);if(el>T){printf("time over\n");return 0;}}}
