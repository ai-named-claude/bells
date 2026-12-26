// Full boards N by N (every square a man, no man attacks another of his own kind), counted.
//   boxes N KINDS            goes through all of them and counts them by box (how many of each kind)
//   boxes N KINDS a,b,c,..   only this box; prints the boards, turned and mirrored ones once
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <set>
#include <string>
#include <vector>
typedef uint64_t U;static int N,S,K;static std::string kinds,g;static U hit[5][64],row_[8],col_[8];static int box[5];static bool fixed_;static long total,nodes;
static std::map<std::vector<int>,long>H;static std::set<std::string>D;static int pop(U x){return __builtin_popcountll(x);}
static std::string least(const std::string&s){std::string b,t=s,u(S,'.');for(int m=0;m<2;m++){for(int r=0;r<4;r++){for(int y=0;y<N;y++)for(int x=0;x<N;x++)u[y*N+x]=t[x*N+N-1-y];t=u;if(b.empty()||t<b)b=t;}for(int y=0;y<N;y++)for(int x=0;x<N;x++)u[y*N+x]=t[y*N+N-1-x];t=u;}return b;}
struct St{U can[5];U open;int rem[5];};
static bool put(St&s,int k,int c){if(!(s.can[k]>>c&1)||s.rem[k]<=0)return false;s.open&=~(U(1)<<c);s.rem[k]--;for(int j=0;j<K;j++)s.can[j]&=~(U(1)<<c);s.can[k]&=~hit[k][c];if(!s.rem[k])s.can[k]=0;g[c]=kinds[k];return true;}
static void go(St s){nodes++;for(;;){U any=0,two=0;for(int k=0;k<K;k++){two|=any&s.can[k];any|=s.can[k];}if(s.open&~any)return;if(fixed_)for(int k=0;k<K;k++){if(!s.rem[k])continue;if(pop(s.can[k])<s.rem[k])return;if(kinds[k]=='Q'||kinds[k]=='R')for(U*L:{row_,col_}){int h=0;for(int i=0;i<N;i++)h+=(s.can[k]&L[i])!=0;if(h<s.rem[k])return;}}
  U one=s.open&any&~two;if(!one){if(fixed_)for(int k=0;k<K&&!one;k++)if(s.rem[k]&&pop(s.can[k])==s.rem[k]){int c=__builtin_ctzll(s.can[k]);if(!put(s,k,c))return;goto next;}break;}{int c=__builtin_ctzll(one);for(int k=0;k<K;k++)if(s.can[k]>>c&1){if(!put(s,k,c))return;break;}}next:;}
 if(!s.open){total++;if(fixed_)D.insert(least(g));else{std::vector<int>b(K);for(char c:g)b[kinds.find(c)]++;H[b]++;}return;}
 // branch: the open square with fewest kinds, or, if that is no better, a line that still needs its queen or rook
 int best=99,bc=-1;for(U o=s.open;o;o&=o-1){int c=__builtin_ctzll(o),m=0;for(int k=0;k<K;k++)m+=s.can[k]>>c&1;if(m<best){best=m;bc=c;}}int lk=-1;U ls=0;if(fixed_&&best>2)for(int k=0;k<K;k++)if(s.rem[k]&&(kinds[k]=='Q'||kinds[k]=='R'))for(U*L:{row_,col_}){int h=0;for(int i=0;i<N;i++)h+=(s.can[k]&L[i])!=0;if(h==s.rem[k])for(int i=0;i<N;i++){int p=pop(s.can[k]&L[i]);if(p&&p<best){best=p;lk=k;ls=s.can[k]&L[i];}}}
 if(lk>=0){for(U o=ls;o;o&=o-1){St z=s;if(put(z,lk,__builtin_ctzll(o)))go(z);}}else for(int k=0;k<K;k++)if(s.can[k]>>bc&1){St z=s;if(put(z,k,bc))go(z);}}
int main(int ac,char**av){N=atoi(av[1]);S=N*N;kinds=av[2];K=kinds.size();fixed_=ac>3;for(int k=0;k<K;k++)box[k]=S;if(fixed_){char*p=av[3];int s=0;for(int k=0;k<K;k++){box[k]=strtol(p,&p,10);s+=box[k];if(*p)p++;}if(s!=S){puts("the box does not fill the board");return 1;}}
 for(int c=0;c<S;c++){row_[c/N]|=U(1)<<c;col_[c%N]|=U(1)<<c;for(int d=0;d<S;d++)if(c!=d){int y=abs(c/N-d/N),x=abs(c%N-d%N);for(int k=0;k<K;k++){char p=kinds[k];bool h=p=='Q'?(!x||!y||x==y):p=='R'?(!x||!y):p=='B'?x==y:p=='N'?x*y==2:std::max(x,y)==1;if(h)hit[k][c]|=U(1)<<d;}}}
 St s;s.open=S==64?~U(0):(U(1)<<S)-1;for(int k=0;k<K;k++)s.can[k]=box[k]?s.open:0,s.rem[k]=box[k];g.assign(S,'.');go(s);
 if(fixed_){printf("%ld boards, %zu different, %ld nodes\n",total,D.size(),nodes);int n=0;for(auto&b:D){if(n++==4)break;for(int y=0;y<N;y++){for(int x=0;x<N;x++)printf(" %c",b[y*N+x]);puts("");}puts("");}}
 else{printf("%ld boards in %zu boxes\n",total,H.size());long few=0;for(auto&[b,n]:H)if(n<=8){few++;for(int k=0;k<K;k++)printf("%d%c ",b[k],kinds[k]);printf(": %ld\n",n);}printf("%ld boxes with at most 8 boards\n",few);}}
