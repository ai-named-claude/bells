// Dudeney's crowded chessboard with a free mixture: how many queens, rooks, bishops and knights can stand on one board, if no man attacks another of his own kind (nobody blocks anybody)?
//   splits N TOTAL    every way to split TOTAL men by kind and by colour of the square that the kinds, one by one, allow on N by N (N up to 9): qB qW rB rW bB bW nB nW, B = colour of the corner square
//   splits N          the greatest TOTAL that has such a way
// For each kind it finds, by going through everything, how many can stand on one colour if so many stand on the other.  More than a split allows is impossible, so only the listed splits are left for the solver.
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
typedef std::vector<int> V;static int n,cB,cW;static int col(int r,int c){return (r+c)&1;}
static V knights(){int L=1<<n,A=L-1,W=(n*n+1)/2+1;V no1(L),no2(L);for(int m=0;m<L;m++)no1[m]=((m<<2)|(m>>2))&A,no2[m]=((m<<1)|(m>>1))&A;int BL=0;for(int c=0;c<n;c+=2)BL|=1<<c;
 std::vector<signed char>f((size_t)L*L*W,-1),g;f[0]=0;for(int r=0;r<n;r++){g.assign(f.size(),-1);int b=r&1?A^BL:BL;for(int p1=0;p1<L;p1++)for(int p2=0;p2<L;p2++){signed char*F=&f[((size_t)p2*L+p1)*W];if(*std::max_element(F,F+W)<0)continue;int no=no1[p1]|no2[p2];for(int m=0;m<L;m++){if(m&no)continue;int x=__builtin_popcount(m&b),y=__builtin_popcount(m&~b);signed char*G=&g[((size_t)p1*L+m)*W];for(int k=0;k+x<W;k++)if(F[k]>=0)G[k+x]=std::max<int>(G[k+x],F[k]+y);}}f.swap(g);}
 V a(W,-1);for(size_t i=0;i<f.size();i++)a[i%W]=std::max<int>(a[i%W],f[i]);return a;}
static std::vector<V> lines(bool queen){std::vector<V>s(n+1,V(n+1,0));auto rec=[&](auto&&self,int r,int c,int d,int e,int a,int b)->void{if(r==n){s[a][b]=1;return;}self(self,r+1,c,d>>1,e<<1,a,b);for(int x=0;x<n;x++){int m=1<<x;if((c&m)||(queen&&((d|e)&m)))continue;self(self,r+1,c|m,(d|(queen?m:0))>>1,(e|(queen?m:0))<<1,a+!col(r,x),b+col(r,x));}};rec(rec,0,0,0,0,0,0);return s;}
static int bishops(int colour){std::vector<signed char>f(1<<(2*n-1),-1),g;f[0]=0;for(int s=0;s<2*n-1;s++){g=f;for(int m=0;m<(int)f.size();m++)if(f[m]>=0)for(int r=0;r<n;r++){int c=s-r;if(c<0||c>=n||col(r,c)!=colour)continue;int d=1<<(r-c+n-1);if(!(m&d))g[m|d]=std::max<int>(g[m|d],f[m]+1);}f.swap(g);}return *std::max_element(f.begin(),f.end());}
int main(int ac,char**av){n=atoi(av[1]);int T=ac>2?atoi(av[2]):0;cB=(n*n+1)/2;cW=n*n/2;V K=knights();auto Q=lines(true),R=lines(false);int b0=bishops(0),b1=bishops(1);
 if(!T){fprintf(stderr,"%d by %d: bishops %d and %d; knights",n,n,b0,b1);for(size_t k=0;k<K.size();k++)if(K[k]>=0)fprintf(stderr," %zu:%d",k,K[k]);fprintf(stderr,"\n");}
 auto all=[&](int T,bool print){long N=0;for(int k=0;k<(int)K.size();k++)for(int w=0;w<=K[k];w++){if(n%2==0&&w<k)continue;/* the mirror image changes the colours */for(int a=0;a<=n;a++)for(int b=0;b<=n;b++)if(Q[a][b])for(int c=0;c<=n;c++)for(int d=0;d<=n;d++)if(R[c][d]){int rest=T-k-w-a-b-c-d;for(int x=std::max(0,rest-b1);x<=std::min(b0,rest);x++){int y=rest-x;if(a+c+x+k>cB||b+d+y+w>cW)continue;N++;if(print)printf("%d %d %d %d %d %d %d %d\n",a,b,c,d,x,y,k,w);}}}return N;};
 if(T)all(T,true);else{T=n*n;while(T>0&&!all(T,false))T--;printf("%d\n",T);}}
