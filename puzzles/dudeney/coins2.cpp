// Dudeney 210, his notes on several schemes (ten coins in five rows of four) on one board.
//   coins2 pack W H K AREA cross|points THREADS   K schemes whose lines do not touch (cross) or whose 40, 50, 60 squares are different (points); only schemes with hull area <= AREA/2
//   coins2 inside W H THREADS                     one scheme inside a space closed in by the lines of another, no line touching; complete
#include <algorithm>
#include <array>
#include <atomic>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <mutex>
#include <numeric>
#include <string>
#include <thread>
#include <vector>
struct Ln{int a,b,c,dx,dy;};struct P{int x,y;bool operator<(const P&o)const{return x!=o.x?x<o.x:y<o.y;}bool operator==(const P&o)const{return x==o.x&&y==o.y;}};
struct S{std::array<P,10>p;std::array<std::array<P,4>,5>l;int area;int x0,x1,y0,y1;}; // l: the four points of each line in order
static long cr(P a,P b,P c){return (long)(b.x-a.x)*(c.y-a.y)-(long)(b.y-a.y)*(c.x-a.x);}
static int hull2(std::array<P,10>p){std::sort(p.begin(),p.end());std::vector<P>h(24);int k=0;for(int i=0;i<10;i++){while(k>1&&cr(h[k-2],h[k-1],p[i])<=0)k--;h[k++]=p[i];}for(int i=8,t=k+1;i>=0;i--){while(k>=t&&cr(h[k-2],h[k-1],p[i])<=0)k--;h[k++]=p[i];}long a=0;for(int i=0;i+1<k;i++)a+=(long)h[i].x*h[i+1].y-(long)h[i+1].x*h[i].y;return (int)labs(a);}
template<class F>static void each(int W,int H,int TH,F&&f){ // all schemes on the board: f(thread, scheme)
 std::vector<Ln>L;for(int dx=0;dx<W;dx++)for(int dy=-H+1;dy<H;dy++){if(std::gcd(dx,abs(dy))!=1||(dx==0&&dy!=1))continue;for(int x=0;x<W;x++)for(int y=0;y<H;y++){int px=x-dx,py=y-dy;if(px>=0&&px<W&&py>=0&&py<H)continue;int k=0;for(int p=x,q=y;p>=0&&p<W&&q>=0&&q<H;p+=dx,q+=dy)k++;if(k>=4)L.push_back({dy,-dx,dy*x-dx*y,dx,dy});}}
 int n=L.size();std::vector<int16_t>X((size_t)n*n,-1);std::vector<std::vector<int>>nb(n);for(int i=0;i<n;i++)for(int j=0;j<n;j++){long d=(long)L[i].a*L[j].b-(long)L[j].a*L[i].b;if(!d)continue;long x=(long)L[i].c*L[j].b-(long)L[j].c*L[i].b,y=(long)L[i].a*L[j].c-(long)L[j].a*L[i].c;if(x%d||y%d)continue;x/=d;y/=d;if(x<0||x>=W||y<0||y>=H)continue;X[(size_t)i*n+j]=x*H+y;if(j>i)nb[i].push_back(j);}
 std::atomic<int>nx{0};std::vector<std::thread>V;for(int t=0;t<TH;t++)V.emplace_back([&,t]{for(;;){int a=nx++;if(a>=n)break;auto&A=nb[a];for(size_t ib=0;ib<A.size();ib++){int b=A[ib],ab=X[(size_t)a*n+b];std::vector<int>B;for(size_t k=ib+1;k<A.size();k++){int c=A[k];int bc=X[(size_t)b*n+c];if(bc>=0&&bc!=ab)B.push_back(c);}
   for(size_t ic=0;ic<B.size();ic++){int c=B[ic],ac=X[(size_t)a*n+c],bc=X[(size_t)b*n+c];std::vector<int>C;for(size_t k=ic+1;k<B.size();k++){int d=B[k];int cd=X[(size_t)c*n+d];if(cd>=0&&cd!=ac&&cd!=bc)C.push_back(d);}
    for(size_t id=0;id<C.size();id++)for(size_t ie=id+1;ie<C.size();ie++){int d=C[id],e=C[ie];if(X[(size_t)d*n+e]<0)continue;int l[5]={a,b,c,d,e};S s;int k=0;for(int i=0;i<5;i++){int m=0;for(int j=0;j<5;j++)if(i!=j){int q=X[(size_t)l[i]*n+l[j]];P z{q/H,q%H};s.l[i][m++]=z;if(i<j)s.p[k++]=z;}std::sort(s.l[i].begin(),s.l[i].end());}
     std::sort(s.p.begin(),s.p.end());if(std::adjacent_find(s.p.begin(),s.p.end())!=s.p.end())continue;s.x0=s.y0=99;s.x1=s.y1=0;for(P q:s.p){s.x0=std::min(s.x0,q.x);s.x1=std::max(s.x1,q.x);s.y0=std::min(s.y0,q.y);s.y1=std::max(s.y1,q.y);}f(t,s);}}}}});for(auto&x:V)x.join();}
static int sg(long v){return (v>0)-(v<0);}
static bool on(P a,P b,P c){return cr(a,b,c)==0&&std::min(a.x,b.x)<=c.x&&c.x<=std::max(a.x,b.x)&&std::min(a.y,b.y)<=c.y&&c.y<=std::max(a.y,b.y);}
static bool touch(P a,P b,P c,P d){int s1=sg(cr(a,b,c)),s2=sg(cr(a,b,d)),s3=sg(cr(c,d,a)),s4=sg(cr(c,d,b));if(s1*s2<0&&s3*s4<0)return true;return on(a,b,c)||on(a,b,d)||on(c,d,a)||on(c,d,b);}
static bool meet(const S&u,const S&v){if(u.x1<v.x0||v.x1<u.x0||u.y1<v.y0||v.y1<u.y0)return false;for(auto&a:u.l)for(auto&b:v.l)if(touch(a[0],a[3],b[0],b[3]))return true;return false;}
static void draw(int W,int H,const std::vector<const S*>&v){for(int y=0;y<H;y++){printf("  ");for(int x=0;x<W;x++){char c='.';for(size_t i=0;i<v.size();i++)for(P q:v[i]->p)if(q.x==x&&q.y==y)c='A'+i;putchar(c);}puts("");}fflush(stdout);}
// the six bounded spaces of a scheme: walk round the plane graph of its ten points and fifteen steps
struct Face{std::vector<P>v;long a2;};
static std::vector<Face> faces(const S&s){std::vector<std::vector<int>>nb(10);auto id=[&](P q){return int(std::lower_bound(s.p.begin(),s.p.end(),q)-s.p.begin());};for(auto&l:s.l)for(int i=0;i<3;i++){int a=id(l[i]),b=id(l[i+1]);nb[a].push_back(b);nb[b].push_back(a);}
 for(int i=0;i<10;i++){P o=s.p[i];std::sort(nb[i].begin(),nb[i].end(),[&](int a,int b){P u=s.p[a],v=s.p[b];int hu=(u.y>o.y||(u.y==o.y&&u.x>o.x))?0:1,hv=(v.y>o.y||(v.y==o.y&&v.x>o.x))?0:1;if(hu!=hv)return hu<hv;return cr(o,u,v)>0;});}
 std::vector<Face>r;bool used[10][10]={};for(int a=0;a<10;a++)for(int b:nb[a])if(!used[a][b]){Face f;f.a2=0;int u=a,v=b;while(!used[u][v]){used[u][v]=true;f.v.push_back(s.p[u]);auto&N=nb[v];int k=std::find(N.begin(),N.end(),u)-N.begin();int w=N[(k+N.size()-1)%N.size()];u=v;v=w;}for(size_t i=0;i<f.v.size();i++){P p=f.v[i],q=f.v[(i+1)%f.v.size()];f.a2+=(long)p.x*q.y-(long)q.x*p.y;}if(f.a2>0)r.push_back(f);}return r;}
static bool inside(const Face&f,P q){bool in=false;size_t n=f.v.size();for(size_t i=0;i<n;i++){P a=f.v[i],b=f.v[(i+1)%n];if(on(a,b,q))return false;if((a.y>q.y)!=(b.y>q.y)){long c=cr(a,b,q);if((b.y>a.y)==(c>0))in=!in;}}return in;}
int main(int c,char**v){std::string mode=v[1];int W=atoi(v[2]),H=atoi(v[3]);(void)c;
 if(mode=="pack"){int K=atoi(v[4]),AR=atoi(v[5]);bool cross=!strcmp(v[6],"cross");int TH=atoi(v[7]);std::vector<std::vector<S>>o(TH);std::atomic<long>tot{0};each(W,H,TH,[&](int t,S&s){tot++;s.area=hull2(s.p);if(s.area<=AR)o[t].push_back(s);});std::vector<S>a;for(auto&x:o)a.insert(a.end(),x.begin(),x.end());std::sort(a.begin(),a.end(),[](const S&p,const S&q){return p.p<q.p;});int n=a.size();printf("%d x %d: %ld schemes, %d with hull area up to %.1f\n",W,H,(long)tot,n,AR/2.);fflush(stdout);
  int w=(n+63)/64;std::vector<uint64_t>ok((size_t)n*w,0);{std::atomic<int>nx{0};std::vector<std::thread>V;for(int t=0;t<TH;t++)V.emplace_back([&]{for(int i;(i=nx++)<n;)for(int j=i+1;j<n;j++){bool bad;if(cross)bad=meet(a[i],a[j]);else{bad=false;size_t x=0,y=0;while(x<10&&y<10){if(a[i].p[x]==a[j].p[y]){bad=true;break;}if(a[i].p[x]<a[j].p[y])x++;else y++;}}if(!bad)ok[(size_t)i*w+j/64]|=1ull<<(j%64);}});for(auto&t:V)t.join();}
  std::mutex mu;std::atomic<int>best{0},nx{0};std::vector<std::thread>V;for(int t=0;t<TH;t++)V.emplace_back([&]{std::vector<std::vector<uint64_t>>st(K+2,std::vector<uint64_t>(w));std::vector<int>ch;auto rec=[&](auto&self,int d)->void{if(d>best){std::lock_guard<std::mutex>g(mu);if(d>best){best=d;printf("%d together:\n",d);std::vector<const S*>q;for(int x:ch)q.push_back(&a[x]);draw(W,H,q);}}if(d>=K||best>=K)return;int left=0;for(int i=0;i<w;i++)left+=__builtin_popcountll(st[d][i]);if(left<K-d)return;for(int i=0;i<w;i++)for(uint64_t m=st[d][i];m;m&=m-1){int j=i*64+__builtin_ctzll(m);for(int k=0;k<w;k++)st[d+1][k]=st[d][k]&ok[(size_t)j*w+k];ch.push_back(j);self(self,d+1);ch.pop_back();if(best>=K)return;}};
    for(int i;(i=nx++)<n;){for(int k=0;k<w;k++)st[1][k]=ok[(size_t)i*w+k];ch={i};rec(rec,1);}});for(auto&t:V)t.join();printf("most found: %d of %d wanted%s\n",(int)best,K,best>=K?"":" (complete for these schemes)");return 0;}
 // inside: the inner schemes are all those on the board without its edge
 int TH=atoi(v[4]);std::vector<S>in;std::mutex mu;each(W-2,H-2,1,[&](int,S&s){s.area=hull2(s.p);for(P&q:s.p)q.x++,q.y++;for(auto&l:s.l)for(P&q:l)q.x++,q.y++;s.x0++;s.x1++;s.y0++;s.y1++;in.push_back(s);});std::sort(in.begin(),in.end(),[](const S&a,const S&b){return a.area<b.area;});if(in.empty()){printf("%d x %d: no scheme fits inside the edge\n",W,H);return 0;}
 std::atomic<long>outer{0},big{0},found{0};each(W,H,TH,[&](int,S&s){outer++;if(s.x1-s.x0+1<W||s.y1-s.y0+1<H)return;/* smaller ones belong to smaller boards */for(auto&f:faces(s))if(f.a2>in[0].area){big++;for(auto&i:in){if(i.area>=f.a2)break;bool ok=true;for(P q:i.p)if(!inside(f,q)){ok=false;break;}if(!ok)continue;for(auto&l:i.l){for(size_t k=0;k<f.v.size()&&ok;k++)if(touch(l[0],l[3],f.v[k],f.v[(k+1)%f.v.size()]))ok=false;if(!ok)break;}if(ok){if(!found++){std::lock_guard<std::mutex>g(mu);printf("%d x %d: one inside another\n",W,H);draw(W,H,{&s,&i});}}}}});
 printf("%d x %d: %zu inner schemes, smallest hull %.1f; %ld outer, %ld spaces large enough, %ld pairs\n",W,H,in.size(),in[0].area/2.,(long)outer,(long)big,(long)found);}
