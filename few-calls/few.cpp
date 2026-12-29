// few LEADS MAXCALLS [MORE] < table (table.py) : the fewest calls in a true round block of at least LEADS leads (every lead at most once), complete search, more and more calls until there is one, and then for MORE calls more.
// Environment: ONLY = just this number of calls, MOST = at most so many leads, PART and PARTS = split the work after three calls.
// A block is cut after a call; every bell may be renamed, so it starts in course 0. Leads 0..L-1 of a course; calls after leads p[0], p[1], p[2] (M, W, H); after a call at q the ringing goes on at lead e[q] of another course.
// From a call at q to the next at r there are always gap[q][r] leads, 1 to L (L+1 would repeat a lead). best[j][q][z] = the most leads in j calls after a call at q, the last of them at z: a branch is left out only when even that is too short.
#include <bits/stdc++.h>
using namespace std; int N,K,L,p[3],e[3],gap[3][3]; vector<array<int,2>> T; int need,k,z,most=1<<30,part=0,parts=1; long third=0; vector<int> used; long nodes=0,found=0; vector<int> way; map<int,long> lengths; map<int,vector<int>> first; vector<array<array<int,3>,3>> best;
void go(int c,int q0,int j,int sum){ nodes++; if(sum+best[k-j][q0][z]<need)return; if(j==3&&third++%parts!=part)return; int s=e[q0];
  for(int q=0;q<3;q++){ if(j+1==k&&q!=z)continue; int n=gap[q0][q]; if(sum+n+(k-j-1)>most||sum+n+best[k-j-1][q][z]<need)continue; int m=0; for(int i=0;i<n;i++)m|=1<<((s+i)%L); if(used[c]&m)continue; used[c]|=m;
    for(int t=0;t<K;t++){ int d=T[(c*3+q)*K+t][0]; way.push_back(q*K+t); if(j+1==k){ if(d==0){ found++; lengths[sum+n]++; if(!first.count(sum+n))first[sum+n]=way; } } else if(!(used[d]>>e[q]&1)) go(d,q,j+1,sum+n); way.pop_back(); }
    used[c]&=~m; } }
int main(int a,char**v){ need=atoi(v[1]); int top=atoi(v[2]),more=a>3?atoi(v[3]):0,got=0; cin>>N>>K>>p[0]>>p[1]>>p[2]>>L; T.resize(N*3*K); for(auto&x:T)cin>>x[0]>>x[1]; if(!cin)return 1; used.assign(N,0);
  for(int q=0;q<3;q++){ e[q]=T[q*K][1]; for(int c=0;c<N;c++)for(int t=0;t<K;t++)if(T[(c*3+q)*K+t][1]!=e[q]){puts("the place after a call is not always the same");return 1;} }
  printf("leads from call to call (from M, W, H to M, W, H):"); for(int q=0;q<3;q++)for(int r=0;r<3;r++){ gap[q][r]=(p[r]-e[q]+L)%L+1; printf(" %d",gap[q][r]); } puts("");
  best.resize(top+2); for(int q=0;q<3;q++)for(int r=0;r<3;r++)best[0][q][r]=q==r?0:-(1<<20); for(int j=1;j<=top+1;j++)for(int q=0;q<3;q++)for(int r=0;r<3;r++){ best[j][q][r]=-(1<<20); for(int x=0;x<3;x++)best[j][q][r]=max(best[j][q][r],gap[q][x]+best[j-1][x][r]); }
  if(getenv("MOST"))most=atoi(getenv("MOST")); if(getenv("PARTS")){parts=atoi(getenv("PARTS")); part=atoi(getenv("PART"));} int one=getenv("ONLY")?atoi(getenv("ONLY")):0; if(one)top=one;
  for(k=one?one:1;k<=top;k++){ third=0; found=0; nodes=0; lengths.clear(); first.clear(); int far=0; for(z=0;z<3;z++){ far=max(far,best[k][z][z]); go(0,z,0,0); } printf("%d calls: %ld blocks (counted once for each place to begin), %ld steps, counting alone allows %d leads",k,found,nodes,far); for(auto&x:lengths)printf(" | %d leads = %d changes: %ld",x.first,x.first*4*(L+1),x.second); puts("");
    if(!first.empty())for(auto&x:{*first.begin()}){ printf("   %d:",x.first*4*(L+1)); for(int y:x.second)printf(" %c%s","MWH"[y/K],K==1?"":y%K?"s":"b"); puts(""); } fflush(stdout); if(found)got=1; if(got&&more--<=0)break; } }
