// "Full board": every square of an N by N board gets a man, no man attacks another of his own kind (nobody blocks anybody), and the box holds exactly the men that are used.
//   fullhouse N KINDS SEED COUNT [QUEENS ROOKS [MAXSUPPOSE]]    (MAXSUPPOSE: men are taken off only as long as the puzzle can be reasoned out with at most so many suppositions; without it, as long as one solution remains)   prints puzzles with one solution: N KINDS box givens solution grade steps
// A board is made by chance (queens and rooks first), then men are taken off as long as only one way of filling remains.  Grade: 1 = by single steps alone (below), 2 = now and then "suppose this man stood here" with single steps, 3 = more.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <numeric>
#include <random>
#include <string>
#include <vector>
typedef uint64_t U;static int N,S,K;static std::string kinds;static U hit[5][64],row_[8],col_[8];static std::mt19937_64 rng;
static int pop(U x){return __builtin_popcountll(x);}
struct St{U can[5];U open;int rem[5];};          // can[k]: open squares where kind k may still stand
static bool put(St&s,int k,int c){if(!(s.can[k]>>c&1)||s.rem[k]<=0)return false;s.open&=~(U(1)<<c);s.rem[k]--;for(int j=0;j<K;j++)s.can[j]&=~(U(1)<<c);s.can[k]&=~hit[k][c];if(!s.rem[k])s.can[k]=0;return true;}
// single steps: a square with one possible man; a kind with just as many places as men; a kind with N queens or rooks left for as many lines and one place in a line
// returns -1 contradiction, 0 nothing, else 1 + kind*64 + square
static int single(const St&s,int lines=1){U any=0,two=0;for(int k=0;k<K;k++){two|=any&s.can[k];any|=s.can[k];}if(s.open&~any)return -1;U one=s.open&any&~two;if(one){int c=__builtin_ctzll(one);for(int k=0;k<K;k++)if(s.can[k]>>c&1)return 1+k*64+c;}
 for(int k=0;k<K;k++){if(!s.rem[k])continue;int p=pop(s.can[k]);if(p<s.rem[k])return -1;if(p==s.rem[k])return 1+k*64+__builtin_ctzll(s.can[k]);if(lines&&(kinds[k]=='Q'||kinds[k]=='R'))for(U*L:{row_,col_}){int have=0;U sing=0;for(int i=0;i<N;i++){U x=s.can[k]&L[i];if(x){have++;if(!(x&(x-1)))sing|=x;}}if(have<s.rem[k])return -1;if(have==s.rem[k]&&sing)return 1+k*64+__builtin_ctzll(sing);}}
 return 0;}
static bool run(St&s,int*steps=nullptr){for(;;){int r=single(s);if(r<0)return false;if(!r)return true;r--;if(!put(s,r/64,r%64))return false;if(steps)++*steps;}}
static long nodes;static int count(St s,int lim,char*out){if(++nodes>400000)return lim;St b=s;if(!run(s))return 0;if(!s.open)return 1;int best=9,bc=-1;for(U o=s.open;o;o&=o-1){int c=__builtin_ctzll(o),n=0;for(int k=0;k<K;k++)n+=s.can[k]>>c&1;if(n<best){best=n;bc=c;}}int t=0;for(int k=0;k<K;k++)if(s.can[k]>>bc&1){St z=s;if(!put(z,k,bc))continue;t+=count(z,lim-t,out);if(t>=lim)return t;}return t;}
static St start(const std::vector<int>&box,const std::string&g){St s;s.open=S==64?~U(0):(U(1)<<S)-1;for(int k=0;k<K;k++){s.can[k]=box[k]?s.open:0;s.rem[k]=box[k];}for(int c=0;c<S;c++)if(g[c]!='.')put(s,kinds.find(g[c]),c);return s;}
// grade: how a person could do it
static int grade(St s,int&steps,int&sup){steps=sup=0;for(;;){if(!run(s,&steps))return 9;if(!s.open)return sup?2:1;bool done=false;for(U o=s.open;o&&!done;o&=o-1){int c=__builtin_ctzll(o);for(int k=0;k<K;k++)if(s.can[k]>>c&1){St z=s;if(!put(z,k,c)||!run(z)){s.can[k]&=~(U(1)<<c);sup++;done=true;break;}}}if(!done)return 3;}}
static bool fill(St&s,std::string&g,long&n){if(++n>20000)return false;U any=0;for(int k=0;k<K;k++)any|=s.can[k];if(s.open&~any)return false;if(!s.open)return true;int best=9,bc=-1;for(U o=s.open;o;o&=o-1){int c=__builtin_ctzll(o),m=0;for(int k=0;k<K;k++)m+=s.can[k]>>c&1;if(m<best){best=m;bc=c;}}int ord[5];std::iota(ord,ord+K,0);std::shuffle(ord,ord+K,rng);for(int i=0;i<K;i++){int k=ord[i];if(!(s.can[k]>>bc&1))continue;St z=s;put(z,k,bc);g[bc]=kinds[k];if(fill(z,g,n)){s=z;return true;}g[bc]='.';}return false;}
int main(int ac,char**av){N=atoi(av[1]);S=N*N;kinds=av[2];K=kinds.size();rng.seed(atoi(av[3]));int want=atoi(av[4]),mq=ac>5?atoi(av[5]):N,mr=ac>6?atoi(av[6]):N,maxsup=ac>7?atoi(av[7]):-1;
 for(int c=0;c<S;c++){row_[c/N]|=U(1)<<c;col_[c%N]|=U(1)<<c;for(int d=0;d<S;d++)if(c!=d){int y=abs(c/N-d/N),x=abs(c%N-d%N);for(int k=0;k<K;k++){char p=kinds[k];bool h=p=='Q'?(!x||!y||x==y):p=='R'?(!x||!y):p=='B'?x==y:p=='N'?x*y==2:std::max(x,y)==1;if(h)hit[k][c]|=U(1)<<d;}}}
 long tries=0;for(int made=0;made<want&&tries<3000000;tries++){std::string g(S,'.');St s;s.open=S==64?~U(0):(U(1)<<S)-1;for(int k=0;k<K;k++)s.can[k]=s.open,s.rem[k]=99;
  int q=kinds.find('Q'),r=kinds.find('R');std::vector<int>o(S);std::iota(o.begin(),o.end(),0);bool ok=true;for(auto [k,m]:{std::pair<int,int>{q,mq},{r,mr}}){int n=0;std::shuffle(o.begin(),o.end(),rng);for(int c:o)if(n<m&&(s.can[k]>>c&1)){put(s,k,c);g[c]=kinds[k];n++;}if(n<m)ok=false;s.can[k]=0;}
  if(!ok)continue;long n=0;if(!fill(s,g,n))continue;std::vector<int>box(K);for(int c=0;c<S;c++)box[kinds.find(g[c])]++;
  std::string p=g;std::shuffle(o.begin(),o.end(),rng);for(int c:o){char m=p[c];p[c]='.';if(maxsup>=0){int a,b;if(grade(start(box,p),a,b)>2||b>maxsup)p[c]=m;}else{nodes=0;if(count(start(box,p),2,nullptr)!=1)p[c]=m;}}
  int st,su,gr=grade(start(box,p),st,su);std::string b;for(int k=0;k<K;k++)b+=(k?",":"")+std::to_string(box[k]);printf("%d %s %s %s %s givens %d grade %d steps %d suppose %d\n",N,kinds.c_str(),b.c_str(),p.c_str(),g.c_str(),(int)(S-std::count(p.begin(),p.end(),'.')),gr,st,su);fflush(stdout);made++;}
 fprintf(stderr,"tries %ld\n",tries);}
