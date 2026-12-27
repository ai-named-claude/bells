// middle FROM TO STEP : complete search from both ends, for each number of changes: how many true touches of Stedman Triples have exactly this length (rounds may be any row of any six),
// and one of them: with the usual start (rounds the 4th row of a quick six) if there is one, then with the lowest price (bob 1, single 8). small.cpp counts the same in another way, by ringing row after row.
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <map>
#include <string>
#include <array>
#include <random>
#include <chrono>
#include <algorithm>
#include <unordered_map>
using namespace std;typedef array<char,7> Row;
static Row ch(Row r,int c){auto s=[&](int i){swap(r[i-1],r[i]);};switch(c){case 1:s(2);s(4);s(6);break;case 3:s(1);s(4);s(6);break;case 7:s(1);s(3);s(5);break;case 5:s(1);s(3);s(6);break;case 0:s(1);s(3);break;}return r;}
static int IN[2][5]={{3,1,3,1,3},{1,3,1,3,1}},CALL[3]={7,5,0};struct St{Row r;int k;};static vector<St>S;static map<pair<Row,int>,int>num;static vector<array<int,3>>nx,pv;static vector<int>six;static map<Row,int>sixno;
static Row canon(Row r){int o=(r[0]>r[1])+(r[0]>r[2])+(r[1]>r[2]);sort(r.begin(),r.begin()+3);if(o&1){swap(r[3],r[4]);swap(r[5],r[6]);}return r;}
static int add(Row r,int k){auto p=num.emplace(make_pair(r,k),(int)S.size());if(p.second)S.push_back({r,k});return p.first->second;}
struct Piece{int s,price;string c;vector<int>sx;};static vector<char>used;
static void walk(int s,int d,bool back,vector<Piece>&out){Piece p{s,0,"",{}};auto rec=[&](auto&&self,int x,int left)->void{if(!left){Piece q=p;q.s=x;out.push_back(q);return;}
  for(int c=0;c<3;c++){int y=back?pv[x][c]:nx[x][c],z=six[y];bool last=back?false:left==1;if(used[z])continue;used[z]=1;(void)last;p.c.push_back("pbs"[c]);p.sx.push_back(z);int a=c==0?0:c==1?1:8;p.price+=a;self(self,y,left-1);p.price-=a;p.c.pop_back();p.sx.pop_back();used[z]=0;}};rec(rec,s,d);}
int main(int c,char**v){Row e={1,2,3,4,5,6,7};
 add(e,1);for(size_t i=0;i<S.size();i++){St s=S[i];Row r=s.r;for(int x:IN[s.k])r=ch(r,x);array<int,3>a;for(int q=0;q<3;q++)a[q]=add(ch(r,CALL[q]),!s.k);nx.push_back(a);}int n=S.size();pv.assign(n,{-1,-1,-1});for(int i=0;i<n;i++)for(int q=0;q<3;q++)pv[nx[i][q]][q]=i;
 six.resize(n);for(int i=0;i<n;i++)six[i]=sixno.emplace(canon(S[i].r),sixno.size()).first->second;int m=sixno.size();if(n!=10080||m!=840)return 9;used.assign(m,0);
 auto at=[&](int i,int k){Row r=e;for(int x=i-1;x>=0;x--)r=ch(r,IN[k][x]);return num.at(make_pair(r,k));};
 for(int N=atoi(v[1]);N<=atoi(v[2]);N+=atoi(v[3])){long long many=0;int bu=-1,bp=1<<30;string line;
  for(int k=1;k>=0;k--)for(int i=0;i<6;i++)for(int j=0;j<6;j++){int whole=N-(5-i)-(j+1);if(whole<0||whole%6)continue;int len=whole/6+1,k2=len&1?!k:k;
    vector<Row>q;Row r=e;for(int x=i;x<5;x++){r=ch(r,IN[k][x]);q.push_back(r);}r=e;for(int x=j-1;x>=0;x--){r=ch(r,IN[k2][x]);q.push_back(r);}q.push_back(e);sort(q.begin(),q.end());if(unique(q.begin(),q.end())!=q.end())continue;
    int s=at(i,k),t=at(j,k2),f=(len+1)/2,g=len-f;if(six[s]!=six[t])return 7;if(g==0)continue;used[six[s]]=1;vector<Piece>A,B;walk(s,f,false,A);walk(t,g,true,B);used[six[s]]=0;vector<vector<int>>by(n);for(size_t x=0;x<B.size();x++)by[B[x].s].push_back(x);vector<int>mark(m,-1);
    // a piece from the front ends in the state where a piece from the back begins: that six is in both, once
    for(size_t x=0;x<A.size();x++){if(by[A[x].s].empty())continue;for(int y:A[x].sx)mark[y]=x;for(int y:by[A[x].s]){auto&b=B[y];bool ok=true;for(int z=0;z+1<g&&ok;z++)ok=mark[b.sx[z]]!=(int)x;if(!ok)continue;many++;int u=i==3&&k==1,p=A[x].price+b.price;string w=A[x].c+string(b.c.rbegin(),b.c.rend());if(u>bu||(u==bu&&(p<bp||(p==bp&&w>line.substr(line.rfind(' ')+1))))){bu=u;bp=p;line=to_string(N)+" "+to_string(k)+" "+to_string(i)+" "+w;}}}
  }
  printf("%s\n# %d has %lld\n",many?line.c_str():(to_string(N)+" none").c_str(),N,many);fflush(stdout);}}
