// heights NMAX SLACK T y1 y2 ... : arrangements that use only the given heights (closed under y -> T-y is good); for each N the least width, and at the end the best arrangement for N = NMAX
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <unordered_map>
#include <vector>
typedef std::vector<float> V;typedef int64_t L;
int main(int ac,char**av){int nmax=atoi(av[1]);std::vector<double>y;for(int i=4;i<ac;i++)y.push_back(atof(av[i]));std::sort(y.begin(),y.end());int H=y.size();const double U=1e8;std::vector<std::vector<L>>st(H,std::vector<L>(H,-1));
 for(int a=0;a<H;a++)for(int b=0;b<H;b++){double d=fabs(y[a]-y[b]);if(d<1-1e-12)st[a][b]=(L)ceil(U*sqrt(1-d*d)-1e-3);}
 struct S{std::vector<L>g;int par;int c;};std::vector<std::vector<S>>lev(1);lev[0].push_back({std::vector<L>(H,0),-1,-1});double slack=atof(av[2])*U;
 for(int k=1;k<=nmax;k++){std::vector<S>nx;std::unordered_map<uint64_t,std::vector<uint32_t>>seen;L best=1LL<<60;auto&cur=lev.back();
  for(size_t p=0;p<cur.size();p++)for(int c=0;c<H;c++)best=std::min(best,cur[p].g[c]);
  for(size_t p=0;p<cur.size();p++)for(int c=0;c<H;c++){L X=cur[p].g[c];if(X>best+slack)continue;std::vector<L>t(H);for(int d=0;d<H;d++){t[d]=std::max(cur[p].g[d],X);if(st[c][d]>=0)t[d]=std::max(t[d],X+st[c][d]);}
    uint64_t h=14695981039346656037ull;for(L v:t)h=(h^v)*1099511628211ull;h^=h>>29;auto&v=seen[h];bool old=false;for(auto i:v)if(nx[i].g==t){old=true;break;}if(!old){v.push_back(nx.size());nx.push_back({std::move(t),(int)p,c});}}
  std::vector<std::pair<L,uint32_t>>o;for(uint32_t i=0;i<nx.size();i++){L s=0;for(L v:nx[i].g)s+=v;o.push_back({s,i});}std::sort(o.begin(),o.end());std::vector<S>keep;size_t all=nx.size();
  for(auto&[s,i]:o){auto&t=nx[i].g;bool dom=false;for(auto&q:keep){int d=0;while(d<H&&q.g[d]<=t[d]+2)d++;if(d==H){dom=true;break;}}if(!dom)keep.push_back(std::move(nx[i]));}
  int R=(int)std::lround(2+0*0);(void)R;printf("%d %.7f %zu %zu\n",k,best/U,all,keep.size());fflush(stdout);lev.push_back(std::move(keep));}
 // best arrangement
 int bi=0;L b=1LL<<60;for(size_t i=0;i<lev[nmax].size();i++){L X=0;auto&s=lev[nmax][i];X=lev[nmax-1][s.par].g[s.c];if(X<b)b=X,bi=i;}std::vector<std::pair<double,double>>P;for(int k=nmax;k>=1;k--){auto&s=lev[k][bi];P.push_back({lev[k-1][s.par].g[s.c]/U,y[s.c]});bi=s.par;}std::reverse(P.begin(),P.end());printf("BEST");for(auto&[x,h]:P)printf(" (%.4f,%.4f)",x,h);puts("");}
