// small DEPTH : every true touch of Stedman Triples with at most DEPTH calls (plain ones counted), and for each number of changes the one with the usual start if there is one, then with the
// lowest price (bob 1, single 8), then the first in the order p b s. One line each: number, kind of the first six (1 quick), which row of it is rounds (from 0), calls; at the end how many touches each number has.
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <map>
#include <string>
#include <array>
#include <algorithm>
using namespace std;typedef array<char,7> Row;
static Row ch(Row r,int c){auto s=[&](int i){swap(r[i-1],r[i]);};switch(c){case 1:s(2);s(4);s(6);break;case 3:s(1);s(4);s(6);break;case 7:s(1);s(3);s(5);break;case 5:s(1);s(3);s(6);break;case 0:s(1);s(3);break;}return r;}
static int IN[2][5]={{3,1,3,1,3},{1,3,1,3,1}},CALL[3]={7,5,0};static int D;static vector<char>used(5040,0);
static int no(const Row&r){int x=0;for(int i=0;i<7;i++){int k=0;for(int j=i+1;j<7;j++)k+=r[j]<r[i];x=x*(7-i)+k;}return x;}
struct Best{int usual,price;string line;};static map<int,Best>best;static map<int,long long>many;
int main(int c,char**v){D=atoi(v[1]);Row e={1,2,3,4,5,6,7};if(no(e)!=0)return 1;
 for(int k0=1;k0>=0;k0--)for(int i0=0;i0<6;i0++){string s;auto rec=[&](auto&&self,Row r,int k,int at,int n)->void{ // r has been rung as row number at of a six of kind k, n changes so far; rings on to the end of the six
    vector<int>mine;bool ok=true;while(at<5){r=ch(r,IN[k][at++]);n++;int x=no(r);if(x==0){many[n]++;int p=0;for(char z:s)p+=z=='b'?1:z=='s'?8:0;int u=k0==1&&i0==3;auto it=best.find(n);if(it==best.end()||u>it->second.usual||(u==it->second.usual&&p<it->second.price))best[n]={u,p,to_string(n)+" "+to_string(k0)+" "+to_string(i0)+" "+(s.empty()?"-":s)};ok=false;break;}if(used[x]){ok=false;break;}used[x]=1;mine.push_back(x);}
    if(ok&&(int)s.size()<D)for(int q=0;q<3;q++){Row z=ch(r,CALL[q]);int x=no(z);s+="pbs"[q];if(x==0){many[n+1]++;int p=0;for(char y:s)p+=y=='b'?1:y=='s'?8:0;int u=k0==1&&i0==3;auto it=best.find(n+1);if(it==best.end()||u>it->second.usual||(u==it->second.usual&&p<it->second.price))best[n+1]={u,p,to_string(n+1)+" "+to_string(k0)+" "+to_string(i0)+" "+s};}else if(!used[x]){used[x]=1;self(self,z,1-k,0,n+1);used[x]=0;}s.pop_back();}
    for(int x:mine)used[x]=0;};rec(rec,e,k0,i0,0);}
 int safe=6*(D-1);for(auto&b:best)if(b.first<=safe)puts(b.second.line.c_str());printf("# complete up to %d changes; how many touches:",safe);for(int n=1;n<=safe;n++)printf(" %d:%lld",n,many.count(n)?many[n]:0LL);puts("");}
