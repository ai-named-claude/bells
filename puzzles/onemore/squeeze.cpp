// squeeze K N [SECONDS [CELLFILE]] : can more than K*N coins of diameter 1 lie in a frame N by K?  Middles: K*N+1 points in a rectangle W=N-1 by T=K-1, any two at least 1 apart.
// Lower bounds only from heights (see no-fifteen.md); the cells of height are cut finer where the best remaining loophole needs it, until none is left.  All bounds are whole numbers, rounded down.
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <unordered_map>
#include <vector>
typedef int32_t I;typedef long long L;typedef __int128 LL;
static const L D=1<<22;static const L U=1000000;      // heights in 1/D, places in 1/U
static L push(L d){if(d>=D)return -1;LL A=(LL)U*U*((LL)D*D-(LL)d*d);L s=(L)(U*std::sqrt(1-(double)d*d/((double)D*D)));while((LL)s*s*D*D>A)s--;while((LL)(s+1)*(s+1)*D*D<=A)s++;return s;}
struct Node{int par,c;};
int main(int ac,char**av){int K=atoi(av[1]),N=atoi(av[2]);double sec=ac>3?atof(av[3]):60;L T=(K-1)*D,W=(L)(N-1)*U;int P=K*N+1;bool width=getenv("POINTS");if(width){P=atoi(getenv("POINTS"));W=atoll(getenv("WIDTH"));}std::vector<L>b;
 if(ac>4){FILE*f=fopen(av[4],"r");L v;if(f){while(fscanf(f,"%lld",&v)==1)b.push_back(v);fclose(f);}}if(b.empty()){int r=8*(K-1);for(int i=0;i<=r;i++)b.push_back(T*i/r);}
 auto t0=std::chrono::steady_clock::now();auto el=[&]{return std::chrono::duration<double>(std::chrono::steady_clock::now()-t0).count();};// G[j]: a width that ANY j points at least 1 apart need (true for every frame of this height; from `width` runs).   M[j]: where the j-th point stands at least in every arrangement that fills THIS frame.
 // Read from the other end, such an arrangement is one as well, so x_k <= W - max(G, M)[P-k+1].  M must never be used for another frame.
 std::vector<L>M(P+2,0);const char*gf=getenv("GENERAL");if(gf){FILE*f=fopen(gf,"r");L v;int j=1;if(f){while(j<=P&&fscanf(f,"%lld",&v)==1)M[j++]=v;fclose(f);}}
 // R[k][c]: least x of the k-th point if it lies in cell c, in every arrangement that fills this frame; NEVER: it cannot lie there.  Parts of a cell inherit its number.
 const L NEVER=1LL<<50;std::vector<std::vector<L>>R(P+2,std::vector<L>(b.size()-1,0));for(int j=1;j<=P;j++)for(auto&v:R[j])v=M[j];
 for(int it=0;;it++){int H=b.size()-1;for(int i=0;i<=H;i++)if(b[i]+b[H-i]!=T||(i&&b[i]<=b[i-1])){puts("the cells are not symmetric");return 3;}std::vector<std::vector<I>>st(H,std::vector<I>(H));for(int a=0;a<H;a++)for(int c=0;c<H;c++){L d=std::max(b[c+1]-b[a],b[a+1]-b[c]);st[a][c]=push(d);}
  std::vector<std::vector<Node>>tr(P+1);std::vector<I>cur(H,0),nx;std::vector<Node>cn(1,{-1,-1});tr[0]=cn;size_t big=0;bool done=false;std::vector<I>xs_last;int k;
  for(k=1;k<=P;k++){const auto&back=R[P-k+1];std::vector<L>now(H,NEVER);std::vector<L>ahead(H,-1);if(k<P)for(int c=0;c<H;c++)ahead[c]=W-R[P-k][c];nx.clear();std::vector<Node>nn;std::vector<I>xx;std::unordered_map<uint64_t,std::vector<uint32_t>>seen;size_t S=cur.size()/H;L least=1LL<<40;std::vector<I>t(H);
   for(size_t p=0;p<S;p++){const I*g=&cur[p*H];for(int c=0;c<H;c++){I X=g[c];if(X>W-back[c]||X>W)continue;least=std::min<L>(least,X);now[c]=std::min<L>(now[c],X);const I*q=st[c].data();I mu=INT32_MAX;for(int d=0;d<H;d++){I v=std::max(g[d],X);if(q[d]>=0)v=std::max(v,X+q[d]);t[d]=v;mu=std::min(mu,v);}(void)mu;if(k<P){bool go=false;for(int d=0;d<H&&!go;d++)go=t[d]<=ahead[d];if(!go)continue;}
     bool r=false;for(int d=0;d<H/2;d++)if(t[d]!=t[H-1-d]){r=t[d]>t[H-1-d];break;}if(r)std::reverse(t.begin(),t.end());
     uint64_t h=14695981039346656037ull;for(I v:t)h=(h^(uint32_t)v)*1099511628211ull;h^=h>>29;auto&v=seen[h];bool old=false;for(auto i:v)if(!memcmp(&nx[(size_t)i*H],t.data(),4*H)){old=true;break;}if(!old){v.push_back(nn.size());nx.insert(nx.end(),t.begin(),t.end());nn.push_back({(int)p,r?-1-c:c});xx.push_back(X);}}}
   for(int c=0;c<H;c++)R[k][c]=std::max(R[k][c],std::min(now[c],now[H-1-c]));if(nn.empty()){done=true;break;}M[k]=std::max(M[k],least);size_t A=nn.size();std::vector<std::pair<L,uint32_t>>o(A);for(size_t i=0;i<A;i++){L s=0;for(int d=0;d<H;d++)s+=nx[i*H+d];o[i]={s,(uint32_t)i};}std::sort(o.begin(),o.end());
   std::vector<I>kp;std::vector<Node>kn;std::vector<I>kx;auto less=[&](const I*w,const I*u){int bad=0;int d=0;for(;d+16<=H&&!bad;d+=16){for(int e=0;e<16;e++)bad|=w[d+e]>u[d+e];}if(!bad)for(;d<H;d++)bad|=w[d]>u[d];return !bad;};
   // in blocks: first against those kept so far (many threads), then within the block, one after the other
   const size_t B=2048;std::vector<char>dm(B);for(size_t at=0;at<A;at+=B){size_t m=std::min(B,A-at),Q=kn.size();
    #pragma omp parallel for schedule(dynamic,16)
    for(size_t j=0;j<m;j++){const I*u=&nx[(size_t)o[at+j].second*H];char dom=0;for(size_t q=0;q<Q&&!dom;q++)dom=less(&kp[q*H],u);dm[j]=dom;}
    for(size_t j=0;j<m;j++)if(!dm[j]){uint32_t i=o[at+j].second;const I*u=&nx[(size_t)i*H];bool dom=false;for(size_t q=Q;q<kn.size()&&!dom;q++)dom=less(&kp[q*H],u);if(!dom){kp.insert(kp.end(),u,u+H);kn.push_back(nn[i]);kx.push_back(xx[i]);}}
    if(el()>sec)break;}
   cur.swap(kp);tr[k]=kn;big=std::max(big,kn.size());xs_last=kx;if(el()>sec)break;}
  if(done){printf("%d x %d: %d coins are impossible (%d rounds, %d cells, at most %zu states, stopped after %d points, %.1f s)\n",K,N,P,it+1,H,big,k-1,el());   if(ac>5){FILE*f=fopen(av[5],"w");for(L v:b)fprintf(f,"%lld\n",v);fclose(f);}return 0;}
  if(width&&el()<sec){L v=*std::min_element(xs_last.begin(),xs_last.end());printf("W %d %lld %lld %d %zu %.1f\n",P,v,W,H,big,el());return 0;}
  if(el()>sec){printf("%d x %d: %d coins: no answer in %.0f s (%d rounds, %d cells, up to %zu states)\n",K,N,P,sec,it+1,H,big);return 1;}
  // best loophole: the cells of its points, in the original orientation
  int bi=0;for(size_t i=0;i<xs_last.size();i++)if(xs_last[i]<xs_last[bi])bi=i;std::vector<int>cs(P+1);{std::vector<Node>pp(P+1);int i=bi;for(int j=P;j>=1;j--){pp[j]=tr[j][i];i=pp[j].par;}bool fl=false;for(int j=1;j<=P;j++){int c=pp[j].c;bool r=c<0;if(r)c=-1-c;cs[j]=fl?H-1-c:c;if(r)fl=!fl;}}
  std::vector<I>x(P+1,0);std::vector<int>from(P+1,0);for(int j=1;j<=P;j++)for(int i=1;i<j;i++){I v=x[i]+(st[cs[i]][cs[j]]>=0?st[cs[i]][cs[j]]:0);if(v>x[j]||(v==x[j]&&!from[j]))x[j]=v,from[j]=i;}
  // cells on the longest chain: how much does the width of the cell cost
  if(x[P]!=xs_last[bi]){printf("the way back does not fit: %d %d\n",x[P],xs_last[bi]);return 2;}std::vector<double>cost(H,0);int e=P;for(int j=P;from[j];j=from[j]){int a=cs[from[j]],c=cs[j];if(st[a][c]<0)continue;double mid=std::fabs((b[a]+b[a+1]-b[c]-b[c+1])/2.0/D);double ex=std::sqrt(std::max(0.0,1-mid*mid));double l=ex-st[a][c]/(double)U;double wa=b[a+1]-b[a],wc=b[c+1]-b[c];cost[a]+=l*wa/(wa+wc);cost[c]+=l*wc/(wa+wc);}(void)e;
  double mx=0;for(double v:cost)mx=std::max(mx,v);std::vector<char>cut(H,0);for(int i=0;i<H;i++)if(cost[i]>mx*.3){cut[i]=cut[H-1-i]=1;}if(mx<=0){printf("%d x %d: %d coins: a loophole that no cut closes; perhaps it is real: width %.6f\n",K,N,P,x[P]/(double)U);for(int j=1;j<=P;j++)printf("(%.4f,%.4f)",x[j]/(double)U,(b[cs[j]]+b[cs[j]+1])/2.0/D);puts("");return 1;}
  std::vector<L>nb;for(int i=0;i<H;i++){nb.push_back(b[i]);if(cut[i]&&b[i+1]-b[i]>1)nb.push_back(2*i+1<=H?(b[i]+b[i+1])/2:T-(b[H-1-i]+b[H-i])/2);}nb.push_back(b[H]);{std::vector<std::vector<L>>R2(P+2);for(int k=1;k<=P;k++)for(int i=0;i<H;i++){R2[k].push_back(R[k][i]);if(cut[i]&&b[i+1]-b[i]>1)R2[k].push_back(R[k][i]);}R.swap(R2);}if(getenv("V"))printf("round %d: %d cells, %zu states, width %.6f, %.1f s\n",it+1,H,big,xs_last[bi]/(double)U,el()),fflush(stdout);b.swap(nb);if(ac>5){FILE*f=fopen(av[5],"w");for(L v:b)fprintf(f,"%lld\n",v);fclose(f);}}
}
