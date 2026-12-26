// Dudeney 269, "Three Men in a Boat": in how many ways can fifteen men row on seven days in threes, no two together twice?  He: 15,567,552,000.
//   kirkman      no arguments; prints the number of weeks and how many there are of each kind (by a count that belongs to the design)
// The first day is fixed as ABC DEF GHI JKL MNO. List all days that repeat no pair of it (each as a set of 15 pairs), then count the sets of six days without a common pair:
// always go on with the smallest man that A has not met, among the days that still fit.
#include <cstdio>
#include <vector>
#include <algorithm>
#include <map>
typedef unsigned __int128 W;static int id[15][15];struct D{W m;int g[5][3];};static std::vector<D>all;static D cur;
static void make(int left,int k){if(!left){all.push_back(cur);return;}int a=__builtin_ctz(left);for(int b=a+1;b<15;b++)if(left>>b&1&&a/3!=b/3)for(int c=b+1;c<15;c++)if(left>>c&1&&c/3!=a/3&&c/3!=b/3){W o=cur.m;cur.m|=(W)1<<id[a][b]|(W)1<<id[a][c]|(W)1<<id[b][c];cur.g[k][0]=a;cur.g[k][1]=b;cur.g[k][2]=c;make(left&~(1<<a|1<<b|1<<c),k+1);cur.m=o;}}
static long n=0;static std::vector<int>st;static std::map<int,long>types; // pasch count of the week -> how many weeks
static int pasch(){ // four triples on six points: tells most of the 80 systems apart; counted from the 35 triples of the week
 std::vector<int>t{0b111,0b111<<3,0b111<<6,0b111<<9,0b111<<12};for(int s:st)for(auto&g:all[s].g)t.push_back(1<<g[0]|1<<g[1]|1<<g[2]);int c=0;for(size_t i=0;i<t.size();i++)for(size_t j=0;j<i;j++)if(__builtin_popcount(t[i]&t[j])==1)for(size_t k=0;k<j;k++)if(__builtin_popcount(t[k]&t[i])==1&&__builtin_popcount(t[k]&t[j])==1&&!(t[i]&t[j]&t[k])){int u=(t[i]^t[j]^t[k]);if(__builtin_popcount(u)==3&&std::find(t.begin(),t.end(),u)!=t.end())c++;}return c/4;}
static void go(const std::vector<int>&cand,int depth){if(depth==6){n++;types[pasch()]++;return;}W met=0;for(int s:st)met|=all[s].m;int x=3;while(met>>id[0][x]&1)x++;for(int c:cand)if(all[c].m>>id[0][x]&1){std::vector<int>nx;for(int d:cand)if(!(all[d].m&all[c].m))nx.push_back(d);st.push_back(c);go(nx,depth+1);st.pop_back();}}
int main(){int k=0;for(int i=0;i<15;i++)for(int j=i+1;j<15;j++)id[i][j]=id[j][i]=k++;cur.m=0;make(0x7fff,0);printf("days without a pair of the first day: %zu\n",all.size());fflush(stdout);
 // A's first new partner is D; the third man may be any of nine, all alike (the boats GHI JKL MNO and the men in them can be exchanged): count with G and multiply
 std::vector<int>c;for(size_t i=0;i<all.size();i++)c.push_back(i);for(int s:c)if(all[s].m>>id[0][3]&1&&all[s].m>>id[0][6]&1){std::vector<int>nx;for(int d:c)if(!(all[d].m&all[s].m))nx.push_back(d);st={s};go(nx,1);}
 n*=9;long weeks=1401400l*n/7;printf("the first day fixed: %ld ways for the other six\nweeks, the days without order: %ld (15! = 1307674368000 = %.4f times that)\nwith the days in order: %ld\n",n,weeks,1307674368000.0/weeks,weeks*5040);
 for(auto&[p,q]:types)printf("  weeks with %d Pasch figures: %ld = 15!/%.4f\n",p,1401400l*q*9/7,1307674368000.0/(1401400.0*q*9/7));
 printf("Dudeney: 15567552000 = 15!/%.4f\n",1307674368000.0/15567552000.0);}
