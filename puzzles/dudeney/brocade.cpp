// Dudeney 174, "The Squares of Brocade": an 8 x 8 and a 6 x 6 chequered square, each cut along the lines into two pieces; the four pieces form a 10 x 10 chequered square.
// Complete: every pair of positions for the two pieces of each square. A source cell goes with piece 1 or with piece 2, so it has at most two target cells.
// Targets = points, source cells = edges between their two targets: the squares fit exactly if every point gets one edge. Each connected part has as many edges as points,
// so it is a ring with trees and can be done in at most two ways.
//   brocade M N K TURN MATCH     M x M and N x N into K x K; TURN 1: pieces may be turned upside down, 2: also by quarter turns; MATCH 1: the chequers must match
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <set>
#include <string>
#include <vector>
typedef unsigned __int128 W;static int K;
struct T{std::vector<int>to;W m;};
static std::vector<T> all(int n,int turn,bool match){std::vector<T>r;for(int g=0;g<4;g++){if((g==2&&turn<1)||((g&1)&&turn<2))continue;
 for(int dx=-n+1;dx<K;dx++)for(int dy=-n+1;dy<K;dy++){T t;t.to.assign(n*n,-1);t.m=0;bool ok=true;for(int y=0;y<n&&ok;y++)for(int x=0;x<n;x++){int a=x,b=y;for(int i=0;i<g;i++){int z=n-1-b;b=a;a=z;}a+=dx;b+=dy;if(match&&((a+b+x+y)&1)){ok=false;break;}if(a>=0&&b>=0&&a<K&&b<K){t.to[y*n+x]=b*K+a;t.m|=(W)1<<(b*K+a);}}if(ok)r.push_back(t);}}return r;}
struct Pair{int i,j;W m;};
static std::vector<Pair> pairs(const std::vector<T>&t){std::vector<Pair>p;for(size_t i=0;i<t.size();i++)for(size_t j=i+1;j<t.size();j++){bool ok=true;for(size_t s=0;s<t[i].to.size()&&ok;s++)ok=t[i].to[s]>=0||t[j].to[s]>=0;if(ok)p.push_back({(int)i,(int)j,t[i].m|t[j].m});}return p;}
static int pieces(const std::string&s,int k){int seen[4]={0},n=0;std::vector<char>z(k*k,0);for(int q=0;q<k*k;q++)if(!z[q]){n++;seen[s[q]-'A']++;std::vector<int>st{q};z[q]=1;while(!st.empty()){int c=st.back();st.pop_back();int x=c%k,y=c/k;auto go=[&](int d){if(!z[d]&&s[d]==s[q])z[d]=1,st.push_back(d);};if(x)go(c-1);if(x<k-1)go(c+1);if(y)go(c-k);if(y<k-1)go(c+k);}}for(int i:seen)if(i!=1)return 0;return n;}
int main(int c,char**v){(void)c;int M=atoi(v[1]),N=atoi(v[2]);K=atoi(v[3]);int turn=atoi(v[4]);bool match=atoi(v[5]);auto a=all(M,turn,match),b=all(N,turn,match);auto pa=pairs(a),pb=pairs(b);
 // sort the pairs of the small square by cover, to try each cover once
 W full=0;for(int i=0;i<K*K;i++)full|=(W)1<<i;printf("positions %zu and %zu, pairs %zu and %zu\n",a.size(),b.size(),pa.size(),pb.size());fflush(stdout);
 long fit=0,exact=0,most=0,tested=0;std::map<std::string,std::array<int,4>>sol;std::set<std::string>fam;
 for(auto&p:pa)for(auto&q:pb)if((p.m|q.m)==full){fit++;const std::vector<int>*to[4]={&a[p.i].to,&a[p.j].to,&b[q.i].to,&b[q.j].to};int E=M*M+N*N;
  std::vector<int>e1(E),e2(E),own1(E),deg(K*K,0);std::vector<std::vector<int>>at(K*K);
  for(int s=0;s<E;s++){int o=s<M*M?0:2,x=s<M*M?s:s-M*M;own1[s]=o;e1[s]=(*to[o])[x];e2[s]=(*to[o+1])[x];if(e1[s]>=0)at[e1[s]].push_back(s);if(e2[s]>=0&&e2[s]!=e1[s])at[e2[s]].push_back(s);}
  // forced choices first
  std::vector<int>ch(E,-1);std::string S(K*K,'.');std::vector<int>st;bool ok=true;std::vector<int>left(K*K);for(int t=0;t<K*K;t++)left[t]=at[t].size();
  auto set=[&](auto&self,int s,int k)->bool{ // cell s goes with piece k (0/1)
   std::vector<std::pair<int,int>>todo{{s,k}};(void)self;while(!todo.empty()){auto[x,y]=todo.back();todo.pop_back();if(ch[x]>=0){if(ch[x]!=y)return false;continue;}int t=y?e2[x]:e1[x],o=y?e1[x]:e2[x];if(t<0||S[t]!='.')return false;ch[x]=y;S[t]='A'+own1[x]+y;
     for(int z:at[t])if(ch[z]<0){int k2=e1[z]==t?1:0;if((k2?e2[z]:e1[z])<0||(k2?e2[z]:e1[z])==t)return false;todo.push_back({z,k2});}
     if(o>=0&&o!=t&&S[o]=='.'){int r=0,l=-1;for(int z:at[o])if(ch[z]<0)r++,l=z;if(!r)return false;if(r==1)todo.push_back({l,e1[l]==o?0:1});}}return true;};
  for(int s=0;s<E&&ok;s++)if(ch[s]<0){if(e1[s]<0)ok=set(set,s,1);else if(e2[s]<0)ok=set(set,s,0);}
  for(int t=0;t<K*K&&ok;t++)if(S[t]=='.'){int r=0,l=-1;for(int z:at[t])if(ch[z]<0)r++,l=z;if(!r)ok=false;else if(r==1)ok=set(set,l,e1[l]==t?0:1);}
  if(!ok)continue;exact++;
  // the rest: free rings, two ways each
  auto rec=[&](auto&self,int d)->void{int s=0;while(s<E&&ch[s]>=0)s++;if(s==E){tested++;most=std::max(most,(long)d);if(pieces(S,K)!=4)return;
     std::string A(M*M,'A'),B(N*N,'A');for(int i=0;i<M*M;i++)A[i]+=ch[i];for(int i=0;i<N*N;i++)B[i]+=ch[M*M+i];auto two=[&](const std::string&w,int n){std::string x=w;int k=0;std::vector<char>z(n*n,0);for(int q=0;q<n*n;q++)if(!z[q]){k++;std::vector<int>st{q};z[q]=1;while(!st.empty()){int c=st.back();st.pop_back();int X=c%n,Y=c/n;auto go=[&](int d){if(!z[d]&&w[d]==w[q])z[d]=1,st.push_back(d);};if(X)go(c-1);if(X<n-1)go(c+1);if(Y)go(c-n);if(Y<n-1)go(c+n);}}return k==2;};if(!two(A,M)||!two(B,N))return;
     // one name for the solution: the smallest of its eight pictures, with the letters given in order of appearance
     std::string best;for(int g=0;g<8;g++){std::string r(K*K,'.');for(int y=0;y<K;y++)for(int x=0;x<K;x++){int X=x,Y=y;if(g&1)X=K-1-X;if(g&2)Y=K-1-Y;if(g&4)std::swap(X,Y);r[y*K+x]=S[Y*K+X];}char m[128]={0},nx='A';for(char&ch2:r){if(!m[(int)ch2])m[(int)ch2]=nx++;ch2=m[(int)ch2];}if(best.empty()||r<best)best=r;}
     std::array<int,4>n{0,0,0,0};for(char x:S)n[x-'A']++;if(fam.insert(best).second)sol[S]=n;return;}
   auto c0=ch;auto S0=S;for(int k=0;k<2;k++){if(set(set,s,k))self(self,d+1);ch=c0;S=S0;}};rec(rec,0);}
 printf("covers %ld, of them exact %ld, arrangements %ld (up to %ld free rings), different solutions with four pieces in one part each: %zu\n",fit,exact,tested,most,sol.size());
 int eq=0;for(auto&[S,n]:sol){bool e=false;for(int i=0;i<4;i++)for(int j=0;j<i;j++)e|=n[i]==n[j];eq+=e;}
 printf("with two pieces of equal size: %d\n",eq);int sh=0;for(auto&[S,n]:sol){bool e=false;for(int i=0;i<4;i++)for(int j=0;j<i;j++)e|=n[i]==n[j];if((e||sol.size()<=12)&&sh++<12){printf("pieces %d + %d, %d + %d\n",n[0],n[1],n[2],n[3]);for(int y=0;y<K;y++)printf("  %s\n",S.substr(y*K,K).c_str());}}}
