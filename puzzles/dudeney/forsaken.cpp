// Dudeney 350, "The Forsaken King": all of White's men at home against the bare king on e8, mate in six.
// Which first and second moves of White force mate by the sixth move?  Complete search with memory; the memory holds, for a position and a number of moves, whether White can force mate.
//   forsaken MOVES THREADS         prints for every first move whether it wins, and for each winning first move every winning second move that answers ALL... see below
#include <atomic>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <thread>
#include <unordered_map>
#include <vector>
typedef uint64_t u64;
struct P{char b[64];int k;bool castleK,castleQ;}; // b: white men P N B R Q K or 0; k: black king. No en passant: Black has no pawns.
static inline bool on(int f,int r){return f>=0&&f<8&&r>=0&&r<8;}
static const int KN[8][2]={{1,2},{2,1},{-1,2},{-2,1},{1,-2},{2,-1},{-1,-2},{-2,-1}},KI[8][2]={{1,0},{1,1},{0,1},{-1,1},{-1,0},{-1,-1},{0,-1},{1,-1}};
// is square s attacked by White? the black king (at p.k) is transparent
static bool att(const P&p,int s){int f=s&7,r=s>>3;for(auto&d:KN)if(on(f+d[0],r+d[1])&&p.b[(r+d[1])*8+f+d[0]]=='N')return true;
 for(int i:{-1,1})if(on(f+i,r-1)&&p.b[(r-1)*8+f+i]=='P')return true;
 for(int i=0;i<8;i++){int x=f+KI[i][0],y=r+KI[i][1],n=0;while(on(x,y)){char c=p.b[y*8+x];n++;if(c){if((n==1&&c=='K')||c=='Q'||(c=='R'&&!(i&1))||(c=='B'&&(i&1)))return true;break;}x+=KI[i][0];y+=KI[i][1];}}return false;}
struct M{uint8_t a,b;char pr;uint8_t cs;};
static int gen(const P&p,M*m){int n=0;for(int s=0;s<64;s++){char c=p.b[s];if(!c)continue;int f=s&7,r=s>>3;auto add=[&](int t,char q=0,int cs=0){m[n++]={(uint8_t)s,(uint8_t)t,q,(uint8_t)cs};};
  if(c=='P'){int t=s+8;if(!p.b[t]&&t!=p.k){if(r==6)for(char q:{'Q','N','R','B'})add(t,q);else{add(t);if(r==1&&!p.b[t+8]&&t+8!=p.k)add(t+8);}}}
  else if(c=='N'){for(auto&d:KN)if(on(f+d[0],r+d[1])){int t=(r+d[1])*8+f+d[0];if(!p.b[t]&&t!=p.k)add(t);}}
  else if(c=='K'){for(auto&d:KI)if(on(f+d[0],r+d[1])){int t=(r+d[1])*8+f+d[0];int kf=p.k&7,kr=p.k>>3;if(!p.b[t]&&abs(kf-(t&7))+0<=9&&(abs(kf-(t&7))>1||abs(kr-(t>>3))>1))add(t);}
    if(s==4&&p.castleK&&p.b[7]=='R'&&!p.b[5]&&!p.b[6]&&p.k!=5&&p.k!=6&&!(p.k>>3==1&&(p.k&7)>=4))add(6,0,1);
    if(s==4&&p.castleQ&&p.b[0]=='R'&&!p.b[1]&&!p.b[2]&&!p.b[3]&&p.k>3&&!(p.k>>3==1&&(p.k&7)<=5&&(p.k&7)>=1))add(2,0,2);}
  else for(int i=0;i<8;i++){if((c=='R'&&(i&1))||(c=='B'&&!(i&1)))continue;int x=f+KI[i][0],y=r+KI[i][1];while(on(x,y)){int t=y*8+x;if(p.b[t]||t==p.k)break;add(t);x+=KI[i][0];y+=KI[i][1];}}}
 return n;}
static P play(const P&p,const M&m){P q=p;char c=q.b[m.a];q.b[m.a]=0;q.b[m.b]=m.pr?m.pr:c;if(m.cs==1)q.b[7]=0,q.b[5]='R';if(m.cs==2)q.b[0]=0,q.b[3]='R';if(c=='K')q.castleK=q.castleQ=false;if(m.a==0)q.castleQ=false;if(m.a==7)q.castleK=false;return q;}
struct Key{u64 a,b,c,d;bool operator==(const Key&o)const{return a==o.a&&b==o.b&&c==o.c&&d==o.d;}};
struct H{size_t operator()(const Key&k)const{u64 h=k.a*0x9E3779B97F4A7C15ull;h=(h^(h>>29)^k.b)*0xBF58476D1CE4E5B9ull;h=(h^(h>>32)^k.c)*0x94D049BB133111EBull;h=(h^(h>>30)^k.d)*0x9E3779B97F4A7C15ull;return h^(h>>31);}};
static Key key(const P&p){Key k{0,0,0,0};u64 w[4]={0,0,0,0};for(int s=0;s<64;s++){int v=0;switch(p.b[s]){case'P':v=1;break;case'N':v=2;break;case'B':v=3;break;case'R':v=4;break;case'Q':v=5;break;case'K':v=6;}for(int i=0;i<3;i++)if(v>>i&1)w[i]|=1ull<<s;}w[3]=p.k|(u64)p.castleK<<6|(u64)p.castleQ<<7;k.a=w[0];k.b=w[1];k.c=w[2];k.d=w[3];return k;}
struct T{std::unordered_map<Key,uint8_t,H>m;}; // low nibble: mate known within n; high nibble: no mate within n
static bool white(const P&p,int n,T&t);
// Black to move, White has n moves left afterwards. True if Black is mated or every move loses.
static bool black(const P&p,int n,T&t){int f=p.k&7,r=p.k>>3,to[8],c=0;for(auto&d:KI)if(on(f+d[0],r+d[1])){int s=(r+d[1])*8+f+d[0];P q=p;q.b[s]=0;q.k=s;if(!att(q,s))to[c++]=s;}
 if(!c)return att(p,p.k);if(!n)return false;for(int i=0;i<c;i++){P q=p;q.b[to[i]]=0;q.k=to[i];if(to[i]==0)q.castleQ=false;if(to[i]==7)q.castleK=false;if(!white(q,n,t))return false;}return true;}
static bool white(const P&p,int n,T&t){Key k{};if(n>1){k=key(p);auto it=t.m.find(k);if(it!=t.m.end()){int y=it->second&15,no=it->second>>4;if(y&&y<=n)return true;if(no>=n)return false;}}
 M m[300];int c=gen(p,m);bool ok=false;if(n>1){ok=white(p,n-1,t);}
 for(int i=0;i<c&&!ok;i++)ok=black(play(p,m[i]),n-1,t);
 if(n>1){auto&v=t.m[k];if(ok){if(!(v&15)||(v&15)>n)v=(v&0xf0)|n;}else if((v>>4)<n)v=(v&15)|n<<4;}return ok;}
static std::string name(const P&p,const M&m){std::string s;char c=p.b[m.a];if(m.cs)return m.cs==1?"O-O":"O-O-O";if(c!='P')s+=c;s+=char('a'+(m.a&7));s+=char('1'+(m.a>>3));s+='-';s+=char('a'+(m.b&7));s+=char('1'+(m.b>>3));if(m.pr)s+=m.pr;return s;}
int main(int c,char**v){int N=atoi(v[1]),TH=atoi(v[2]);P s;memset(&s,0,sizeof s);const char*o="RNBQKBNR";for(int i=0;i<8;i++)s.b[i]=o[i],s.b[8+i]='P';s.k=60;s.castleK=s.castleQ=true;
 M m[300];int n=gen(s,m);std::vector<int>win(n,0);std::atomic<int>nx{0};std::vector<std::thread>th;
 // the replies of Black after each first move are tried separately, so that the threads share the work
 for(int i=0;i<TH;i++)th.emplace_back([&]{T t;for(int j;(j=nx++)<n;){win[j]=black(play(s,m[j]),N-1,t);printf("1. %s: %s (%zu positions kept)\n",name(s,m[j]).c_str(),win[j]?"MATE IN TIME":"no",t.m.size());fflush(stdout);if(t.m.size()>30000000)t.m.clear();}});
 for(auto&x:th)x.join();
 for(int j=0;j<n;j++)if(win[j]){P p=play(s,m[j]);int f=p.k&7,r=p.k>>3;std::vector<int>to;for(auto&d:KI)if(on(f+d[0],r+d[1])){int q=(r+d[1])*8+f+d[0];P z=p;z.b[q]=0;z.k=q;if(!att(z,q))to.push_back(q);}
   std::vector<std::string>out(to.size());std::vector<std::thread>u;for(size_t i=0;i<to.size();i++)u.emplace_back([&,i]{T t;P z=p;z.b[to[i]]=0;z.k=to[i];M w[300];int e=gen(z,w);for(int a=0;a<e;a++)if(black(play(z,w[a]),N-2,t))out[i]+=" "+name(z,w[a]);});for(auto&x:u)x.join();
   for(size_t i=0;i<to.size();i++)printf("1. %s K-%c%d 2.%s\n",name(s,m[j]).c_str(),'a'+(to[i]&7),(to[i]>>3)+1,out[i].c_str());}}
