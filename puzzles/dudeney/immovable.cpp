// Dudeney 352, "Immovable Pawns": from the opening position to kings and all sixteen pawns at home, everything else taken. He: seventeen moves of each side, "the fewest possible".
// No pawn can have moved, so bishops never leave c1 f1 c8 f8, king, queen and rooks stay on their own rank, and only knights cross.
// Two halves: X = White's knights against Black's back rank, Y = Black's knights against White's back rank. They touch only where a knight takes a knight,
// where knights stand in the way, and through the order of moves and checks. Table d: fewest moves (of both colours) that finish one half
// if a knight may be taken away for nothing at any time (it is taken by a knight whose move counts in the other half). So d(X) + d(Y) never overestimates.
//   immovable LIMIT      LIMIT plies; layered complete search of all legal games within the limit
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <thread>
#include <unordered_map>
#include <unordered_set>
#include <vector>
// one half: home rank squares 0..7 (file), 8 = gone. knights: squares 0..47: ranks counted from the attacked back rank: rank 0 (back rank) = 0..7, then ranks 2..5 (four free ranks) = 8..39, rank 7 (knights' own back rank) = 40..47; 48 = gone
struct Hf{int k,q,r1,r2,b,n1,n2;};
static int sq(int f,int r){if(f<0||f>7||r<0||r>7||r==1||r==6)return -1;return r==0?f:r==7?40+f:8+(r-2)*8+f;}
static int F(int s){return s<8?s:s>=40?s-40:(s-8)%8;}static int R(int s){return s<8?0:s>=40?7:(s-8)/8+2;}
static std::vector<int>kn[49];
static inline size_t ix(const Hf&h){int a=std::min(h.r1,h.r2),b=std::max(h.r1,h.r2),c=std::min(h.n1,h.n2),d=std::max(h.n1,h.n2);return((((((size_t)h.k*9+h.q)*9+a)*9+b)*4+h.b)*49+c)*49+d;}
static const size_t SZ=(size_t)8*9*9*9*4*49*49;
static bool ok(const Hf&h){int o[8]={0};auto p=[&](int f){return f>7||!o[f]++;};return p(h.k)&&p(h.q)&&p(h.r1)&&p(h.r2)&&(!(h.b&1)||p(2))&&(!(h.b&2)||p(5))&&(h.n1==48||h.n1!=h.n2)&&(h.n1>7||p(h.n1))&&(h.n2>7||p(h.n2));}
template<class G>static void moves(const Hf&h,G&&g){ // every single move of the half, without looking at checks
 for(int i=0;i<2;i++){int n=i?h.n2:h.n1,o=i?h.n1:h.n2;if(n==48)continue;for(int t:kn[n]){if(t==o)continue;Hf z=h;(i?z.n2:z.n1)=t;if(t<8){if(t==h.k)continue;if(t==h.q)z.q=8;else if(t==h.r1)z.r1=8;else if(t==h.r2)z.r2=8;else if(t==2&&(h.b&1))z.b&=~1;else if(t==5&&(h.b&2))z.b&=~2;}g(z);}}
 int o[8];for(int&x:o)x=0;o[h.k]=1;if(h.q<8)o[h.q]=1;if(h.r1<8)o[h.r1]=1;if(h.r2<8)o[h.r2]=1;if(h.b&1)o[2]=1;if(h.b&2)o[5]=1;if(h.n1<8)o[h.n1]=2;if(h.n2<8)o[h.n2]=2;
 auto go=[&](int f,int reach,auto put){for(int d:{-1,1})for(int t=f+d,i=0;t>=0&&t<8&&i<reach;t+=d,i++){if(o[t]==1)break;Hf z=h;put(z,t);if(o[t]==2){if(h.n1==t)z.n1=48;else z.n2=48;}g(z);if(o[t]==2)break;}};
 go(h.k,1,[](Hf&z,int t){z.k=t;});if(h.q<8)go(h.q,8,[](Hf&z,int t){z.q=t;});if(h.r1<8)go(h.r1,8,[](Hf&z,int t){z.r1=t;});if(h.r2<8)go(h.r2,8,[](Hf&z,int t){z.r2=t;});
 if(h.k==4)for(int i=0;i<2;i++){int r=i?h.r2:h.r1;if(r==7&&!o[5]&&!o[6]){Hf z=h;z.k=6;(i?z.r2:z.r1)=5;g(z);}if(r==0&&!o[1]&&!o[2]&&!o[3]){Hf z=h;z.k=2;(i?z.r2:z.r1)=3;g(z);}}}
static std::vector<uint8_t>table(const std::vector<uint8_t>*less,int TH){ // less: the table with one vanishing knight fewer allowed (none: no knight may vanish)
 std::vector<uint8_t>d(SZ,255);auto all=[&](auto&&f){std::vector<std::thread>t;for(int i=0;i<TH;i++)t.emplace_back([&,i]{for(int w=i;w<72;w+=TH)for(int a=0;a<9;a++)for(int b=a;b<9;b++)for(int c=0;c<4;c++)for(int m=0;m<49;m++)for(int n=m;n<49;n++){Hf h{w/9,w%9,a,b,c,m,n};if(ok(h))f(h);}});for(auto&x:t)x.join();};
 Hf g{4,8,8,8,0,48,48};d[ix(g)]=0;for(int it=0;it<60;it++){bool ch=false;all([&](const Hf&h){uint8_t&v=d[ix(h)];int best=v;moves(h,[&](const Hf&z){int x=d[ix(z)];if(x+1<best)best=x+1;});if(less)for(int i=0;i<2;i++){Hf z=h;if((i?z.n2:z.n1)==48)continue;(i?z.n2:z.n1)=48;int x=(*less)[ix(z)];if(x<best)best=x;}if(best<v){__atomic_store_n(&v,(uint8_t)best,__ATOMIC_RELAXED);ch=true;}});if(!ch){break;}}return d;}

typedef uint64_t u64;
static u64 pk(const Hf&h){int a=std::min(h.r1,h.r2),b=std::max(h.r1,h.r2),c=std::min(h.n1,h.n2),d=std::max(h.n1,h.n2);return (u64)h.k|h.q<<3|a<<7|b<<11|h.b<<15|c<<17|d<<23;}
static Hf un(u64 p){return Hf{(int)(p&7),(int)(p>>3&15),(int)(p>>7&15),(int)(p>>11&15),(int)(p>>15&3),(int)(p>>17&63),(int)(p>>23&63)};}
static int conj(int s){return sq(F(s),7-R(s));}
static bool chk(const Hf&A){for(int n:{A.n1,A.n2})if(n<48)for(int t:kn[n])if(t==A.k)return true;return false;}
// all legal moves of the side whose home rank is in A (with the enemy's knights) and whose own knights are in B (with the enemy's home rank)
template<class G>static void full(const Hf&A,const Hf&B,G&&g){
 int o[8]={0};o[A.k]=1;if(A.q<8)o[A.q]=1;if(A.r1<8)o[A.r1]=1;if(A.r2<8)o[A.r2]=1;if(A.b&1)o[2]=1;if(A.b&2)o[5]=1;for(int n:{B.n1,B.n2})if(n>=40&&n<48)o[n-40]=1;for(int n:{A.n1,A.n2})if(n<8)o[n]=2;
 for(int i=0;i<2;i++){int n=i?B.n2:B.n1,other=i?B.n1:B.n2;if(n==48)continue;for(int t:kn[n]){if(t==other||(t>=40&&o[t-40]==1))continue;Hf z=B,y=A;(i?z.n2:z.n1)=t;
   if(t<8){if(t==B.k)continue;if(t==B.q)z.q=8;else if(t==B.r1)z.r1=8;else if(t==B.r2)z.r2=8;else if(t==2&&(B.b&1))z.b&=~1;else if(t==5&&(B.b&2))z.b&=~2;}
   int e=conj(t);if(A.n1==e)y.n1=48;else if(A.n2==e)y.n2=48;if(!chk(y))g(y,z);}}
 auto go=[&](int f,int reach,auto put){for(int d:{-1,1})for(int t=f+d,i=0;t>=0&&t<8&&i<reach;t+=d,i++){if(o[t]==1)break;Hf z=A;put(z,t);if(o[t]==2){if(A.n1==t)z.n1=48;else z.n2=48;}if(!chk(z))g(z,B);if(o[t]==2)break;}};
 go(A.k,1,[](Hf&z,int t){z.k=t;});if(A.q<8)go(A.q,8,[](Hf&z,int t){z.q=t;});if(A.r1<8)go(A.r1,8,[](Hf&z,int t){z.r1=t;});if(A.r2<8)go(A.r2,8,[](Hf&z,int t){z.r2=t;});
 if(A.k==4)for(int i=0;i<2;i++){int r=i?A.r2:A.r1;Hf z=A;if(r==7&&!o[5]&&!o[6]){z.k=6;(i?z.r2:z.r1)=5;if(!chk(z))g(z,B);}z=A;if(r==0&&!o[1]&&!o[2]&&!o[3]){z.k=2;(i?z.r2:z.r1)=3;if(!chk(z))g(z,B);}}} // castling: always allowed from the right squares (more than the rules give)
static std::string show(const Hf&W,const Hf&B){ // W: White's home rank with Black's knights; B: Black's home rank with White's knights
 std::string s;for(int r=8;r>=1;r--){for(int f=0;f<8;f++){char c='.';if(r==7)c='p';if(r==2)c='P';if(r==1){if(W.k==f)c='K';else if(W.q==f)c='Q';else if(W.r1==f||W.r2==f)c='R';else if((f==2&&(W.b&1))||(f==5&&(W.b&2)))c='B';}if(r==8){if(B.k==f)c='k';else if(B.q==f)c='q';else if(B.r1==f||B.r2==f)c='r';else if((f==2&&(B.b&1))||(f==5&&(B.b&2)))c='b';}
   int x=sq(f,8-r),y=sq(f,r-1);if(x>=0&&(B.n1==x||B.n2==x))c='N';if(y>=0&&(W.n1==y||W.n2==y))c='n';s+=c;}s+=r>1?'/':' ';}return s;}
int main(int c,char**v){int LIM=c>1?atoi(v[1]):33,TH=c>2?atoi(v[2]):6;for(int s=0;s<48;s++)for(int a:{-2,-1,1,2})for(int b:{-2,-1,1,2})if(abs(a)!=abs(b)){int t=sq(F(s)+a,R(s)+b);if(t>=0)kn[s].push_back(t);}
 std::vector<uint8_t>d[3];d[0]=table(nullptr,TH);d[1]=table(&d[0],TH);d[2]=table(&d[1],TH);Hf s{4,3,0,7,3,41,46};printf("one half from the start: %d moves; one knight may vanish: %d; both: %d\n",d[0][ix(s)],d[1][ix(s)],d[2][ix(s)]);fflush(stdout);
 auto h=[&](const Hf&A,const Hf&B)->int{int a=(A.n1<48)+(A.n2<48),b=(B.n1<48)+(B.n2<48);size_t x=ix(A),y=ix(B);if(!a||!b)return d[0][x]+d[0][y];return std::min(d[a-1][x]+d[b][y],d[a][x]+d[b-1][y]);};
 // layers: position = White's half | Black's half << 29
 std::vector<std::vector<u64>>L{{pk(s)|pk(s)<<29}};u64 goal=pk(Hf{4,8,8,8,0,48,48});goal|=goal<<29;long total=1;printf("bound at the start %d, limit %d\n",h(s,s),LIM);
 for(int g=0;g<LIM;g++){auto&cur=L.back();const int BK=256;std::vector<std::vector<std::vector<u64>>>out(TH,std::vector<std::vector<u64>>(BK));std::vector<std::thread>t;
  for(int i=0;i<TH;i++)t.emplace_back([&,i]{auto&o=out[i];for(size_t j=i;j<cur.size();j+=TH){Hf W=un(cur[j]&((1u<<29)-1)),B=un(cur[j]>>29);auto put=[&](const Hf&w,const Hf&b){if(g+1+h(w,b)>LIM)return;u64 p=pk(w)|pk(b)<<29;o[(p*0x9E3779B97F4A7C15ull)>>56].push_back(p);};if(g%2==0)full(W,B,put);else full(B,W,[&](const Hf&b,const Hf&w){put(w,b);});
     }});for(auto&x:t)x.join();
  std::vector<std::vector<u64>>m(BK);std::vector<std::thread>u;for(int i=0;i<TH;i++)u.emplace_back([&,i]{for(int k=i;k<BK;k+=TH){auto&r=m[k];for(int j=0;j<TH;j++){r.insert(r.end(),out[j][k].begin(),out[j][k].end());std::vector<u64>().swap(out[j][k]);}std::sort(r.begin(),r.end());r.erase(std::unique(r.begin(),r.end()),r.end());}});for(auto&x:u)x.join();
  std::vector<u64>nx;for(auto&r:m){nx.insert(nx.end(),r.begin(),r.end());std::vector<u64>().swap(r);}total+=nx.size();printf("%d plies: %zu positions\n",g+1,nx.size());fflush(stdout);bool f=std::find(nx.begin(),nx.end(),goal)!=nx.end();L.push_back(std::move(nx));
  if(f){printf("REACHED in %d plies\n",g+1);u64 p=goal;std::vector<std::string>w;for(int k=g;k>=0;k--){for(u64 q:L[k]){bool hit=false;Hf W=un(q&((1u<<29)-1)),B=un(q>>29);auto put=[&](const Hf&a,const Hf&b){if((pk(a)|pk(b)<<29)==p)hit=true;};if(k%2==0)full(W,B,put);else full(B,W,[&](const Hf&b,const Hf&a){put(a,b);});if(hit){w.push_back(show(un(p&((1u<<29)-1)),un(p>>29)));p=q;break;}}}for(size_t i=w.size();i--;)puts(w[i].c_str());return 0;}
  if(L.back().empty())break;}
 printf("NOT reached within %d plies; %ld positions seen\n",LIM,total);}
