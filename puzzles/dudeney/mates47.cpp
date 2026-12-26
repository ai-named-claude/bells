// More than 47 mates in one?  The record for one move without promoted men is 47 (H. Pollmaecher and five others, 1859; Dudeney asked in 1917 whether 36 can be beaten).
// Annealing over whole positions: eight white officers of the game box (bishops on two colours), up to eight white pawns, the black king and up to six black men.
//   mates47 SEED SECONDS [FEN]     prints every new best position; with FEN it starts there.   Only the count is right for sure; whether a game can reach the position is for a second look.
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <random>
#include <string>
#include <vector>
typedef char Bd[64];static bool wh(char c){return c>='A'&&c<='Z';}static bool bl(char c){return c>='a'&&c<='z';}
static std::vector<int>KN[64],KG[64],RAY[64][8];static const int QD[8][2]={{0,1},{1,0},{0,-1},{-1,0},{1,1},{1,-1},{-1,1},{-1,-1}};
static bool att(const char*b,int s,bool w){char N=w?'N':'n',B=w?'B':'b',R=w?'R':'r',Q=w?'Q':'q',K=w?'K':'k',P=w?'P':'p';for(int t:KN[s])if(b[t]==N)return true;for(int t:KG[s])if(b[t]==K)return true;int r=s/8+(w?-1:1),f=s%8;if(r>=0&&r<8){if(f&&b[r*8+f-1]==P)return true;if(f<7&&b[r*8+f+1]==P)return true;}
 for(int k=0;k<8;k++)for(int t:RAY[s][k]){char c=b[t];if(c=='.')continue;if(c==Q||c==(k<4?R:B))return true;break;}return false;}
struct M{int f,t;char p;};
template<class F>static void gen(const char*b,bool w,F&&g){for(int s=0;s<64;s++){char c=b[s];if(c=='.'||wh(c)!=w)continue;char u=c&~32;auto own=[&](int t){return b[t]!='.'&&wh(b[t])==w;};if(u=='N'){for(int t:KN[s])if(!own(t))if(g(M{s,t,0}))return;}else if(u=='K'){for(int t:KG[s])if(!own(t))if(g(M{s,t,0}))return;}
  else if(u=='P'){int d=w?8:-8,r=s/8,f=s%8,t=s+d;if(t<0||t>63)continue;auto add=[&](int x){if(x/8==(w?7:0)){for(char q:{'Q','R','B','N'})if(g(M{s,x,(char)(w?q:q|32)}))return true;return false;}return (bool)g(M{s,x,0});};if(b[t]=='.'){if(add(t))return;if(r==(w?1:6)&&b[t+d]=='.')if(g(M{s,t+d,0}))return;}for(int e:{-1,1})if(f+e>=0&&f+e<8&&b[t+e]!='.'&&!own(t+e))if(add(t+e))return;}
  else for(int k=(u=='B'?4:0);k<(u=='R'?4:8);k++)for(int t:RAY[s][k]){if(own(t))break;if(g(M{s,t,0}))return;if(b[t]!='.')break;}}}
static int count(const char*b){int k=-1,K=-1;for(int i=0;i<64;i++){if(b[i]=='k')k=i;if(b[i]=='K')K=i;}if(att(b,k,true))return -1;int n=0;gen(b,true,[&](M m){if(b[m.t]=='k')return false;Bd q;memcpy(q,b,64);q[m.t]=m.p?m.p:q[m.f];q[m.f]='.';int kk=q[m.t]=='K'?m.t:K;if(att(q,kk,false))return false;if(!att(q,k,true))return false;
  bool esc=false;gen(q,false,[&](M e){Bd z;memcpy(z,q,64);z[e.t]=e.p?e.p:z[e.f];z[e.f]='.';int x=e.f==k?e.t:k;if(!att(z,x,true)){esc=true;return true;}return false;});if(!esc)n++;return false;});return n;}
static std::string fen(const char*b){std::string s;for(int r=7;r>=0;r--){int e=0;for(int f=0;f<8;f++){char c=b[r*8+f];if(c=='.')e++;else{if(e)s+=char('0'+e);e=0;s+=c;}}if(e)s+=char('0'+e);if(r)s+='/';}return s;}
int main(int ac,char**av){for(int s=0;s<64;s++){int r=s/8,f=s%8;for(int a=-2;a<3;a++)for(int c=-2;c<3;c++){int x=r+a,y=f+c;if(x<0||x>7||y<0||y>7||(!a&&!c))continue;if(abs(a*c)==2)KN[s].push_back(x*8+y);if(abs(a)<2&&abs(c)<2)KG[s].push_back(x*8+y);}for(int k=0;k<8;k++)for(int x=r+QD[k][0],y=f+QD[k][1];x>=0&&x<8&&y>=0&&y<8;x+=QD[k][0],y+=QD[k][1])RAY[s][k].push_back(x*8+y);}
 unsigned seed=atoi(av[1]);double T=atof(av[2]);std::mt19937_64 g(seed);auto t0=std::chrono::steady_clock::now();auto el=[&]{return std::chrono::duration<double>(std::chrono::steady_clock::now()-t0).count();};int best=0;Bd st;bool given=ac>3;if(given){memset(st,'.',64);int r=7,f=0;for(char c:std::string(av[3])){if(c=='/')r--,f=0;else if(c>'0'&&c<'9')f+=c-'0';else st[r*8+f++]=c;}printf("given: %d mates\n",count(st));}
 while(el()<T){Bd b;if(given&&g()%2)memcpy(b,st,64);else{memset(b,'.',64);auto put=[&](char c){for(;;){int s=g()%64;if(b[s]!='.')continue;if((c=='P'||c=='p')&&(s<8||s>55))continue;b[s]=c;return s;}};put('k');for(char c:{'K','Q','R','R','N','N','B'})put(c);int s0=0;for(int i=0;i<64;i++)if(b[i]=='B')s0=i;for(;;){int s=g()%64;if(b[s]=='.'&&(s/8+s)%2!=(s0/8+s0)%2){b[s]='B';break;}}for(int i=0;i<4;i++)put('P');}
  int cur=count(b);double run=40+g()%60,s0=el(),hot=given?1.0+.1*(g()%10):1.8;
  while(true){double x=(el()-s0)/run;if(x>=1||el()>T)break;double tp=hot*(1-x)+.12;for(int it=0;it<300;it++){Bd q;memcpy(q,b,64);int z=1+(g()%3==0);bool ok=true;while(z--&&ok){int k=g()%10;if(k<7){int a,c=g()%64;do a=g()%64;while(q[a]=='.');if(a==c)continue;std::swap(q[a],q[c]);}
      else if(k<9){int s=g()%64;int P=0,o=0;for(char c:std::string(q,64)){P+=c=='P';o+=bl(c)&&c!='k';}if(q[s]=='P'||(bl(q[s])&&q[s]!='k'))q[s]='.';else if(q[s]=='.'){if(g()%2){if(P<8)q[s]='P';}else if(o<6)q[s]="rnbqp"[g()%5];}}
      else{int a;do a=g()%64;while(q[a]=='.');int r=a/8+(int)(g()%3)-1,f=a%8+(int)(g()%3)-1;if(r<0||r>7||f<0||f>7)continue;std::swap(q[a],q[r*8+f]);}}
     int B[2]={0,0},c1[128]={0};for(int s=0;s<64;s++){char c=q[s];if(c=='B')B[(s/8+s)%2]++;if((c=='P'||c=='p')&&(s<8||s>55))ok=false;if(bl(c))c1[(int)c]++;}if(B[0]!=1||B[1]!=1||c1['q']>1||c1['r']>2||c1['b']>2||c1['n']>2)ok=false;if(!ok)continue;int v=count(q);if(v>=cur||std::exp((v-cur)/tp)>(g()%1000000)/1e6){memcpy(b,q,64);cur=v;if(v>best){best=v;if(v>=40){printf("%d %s seed %u %.0f s\n",v,fen(b).c_str(),seed,el());fflush(stdout);}}}}}}
 printf("seed %u best %d\n",seed,best);}
