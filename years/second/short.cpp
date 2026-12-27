// own search: every length up to LIMIT (the first argument) that a true touch of Stedman Triples can have (p,b,s; rounds any row of quick/slow six). DFS over sixes, pruned by the distance home.
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <array>
#include <map>
#include <set>
#include <algorithm>
#include <string>
using namespace std; typedef array<int,7> R;
R pn(R r,const char*fix){ // apply place notation: places in fix stay, others swap in pairs from the left
  R q=r; for(int i=1;i<=7;){ bool f=false; for(const char*c=fix;*c;c++) if(*c-'0'==i) f=true; if(f) i++; else { swap(q[i-1],q[i]); i+=2; } } return q; }
map<R,int> id; vector<R> P;
struct St{int row,kind;}; 
int main(int argc,char**argv){ int LIM=atoi(argv[1]);
  R r={1,2,3,4,5,6,7}; do{ id[r]=P.size(); P.push_back(r);}while(next_permutation(r.begin(),r.end()));
  // state = row*2+kind(1 quick)
  vector<array<int,6>> rows(10080); vector<array<int,3>> nx(10080); vector<int> six(10080); map<set<int>,int> sn; 
  for(int s=0;s<10080;s++){ R x=P[s/2]; int k=s&1; const char*q[2][5]={{"3","1","3","1","3"},{"1","3","1","3","1"}}; rows[s][0]=s/2; for(int i=0;i<5;i++){x=pn(x,q[k][i]);rows[s][i+1]=id[x];} const char*c[3]={"7","5","567"}; for(int j=0;j<3;j++) nx[s][j]=id[pn(x,c[j])]*2+(1-k); set<int> z(rows[s].begin(),rows[s].end()); if(z.size()!=6) return 1; auto it=sn.emplace(z,(int)sn.size()).first; six[s]=it->second; }
  if(sn.size()!=840) return 2; int H=six[1]; // state 0*2+1: rounds first row quick
  // distance (in sixes) from a state to a state of the home six
  vector<int> d(10080,99); vector<int> q; for(int s=0;s<10080;s++) if(six[s]==H){d[s]=0;q.push_back(s);} printf("states of the home six: %zu\n",q.size());
  vector<vector<int>> pv(10080); for(int s=0;s<10080;s++) for(int t:nx[s]) pv[t].push_back(s);
  for(size_t i=0;i<q.size();i++) for(int p:pv[q[i]]) if(d[p]>d[q[i]]+1){d[p]=d[q[i]]+1;q.push_back(p);}
  vector<int> homes; for(int s=0;s<10080;s++) if(six[s]==H) homes.push_back(s);
  map<int,long long> many; map<int,string> ex; vector<char> used(840,0); long long nodes=0; string calls;
  // a touch can also stay inside the home six: from row i on to... rounds never comes again within one six
  for(int s0:homes){ int i=0; while(rows[s0][i]!=0) i++; 
    // w = whole sixes between
    auto rec=[&](auto&&self,int s,int w)->void{ // s: a state that has just been rung to the end; w sixes rung after the first
      nodes++; for(int c=0;c<3;c++){ int t=nx[s][c]; calls.push_back("pbs"[c]);
        if(six[t]==H){ int j=0; while(rows[t][j]!=0) j++; bool ok=true; for(int a=0;a<j;a++) for(int b=i+1;b<6;b++) if(rows[t][a]==rows[s0][b]) ok=false; int n=(5-i)+6*w+j+1; if(ok&&n<=LIM){ many[n]++; if(!ex.count(n)) ex[n]=to_string(n)+" "+to_string(s0&1)+" "+to_string(i)+" "+calls; } }
        else if(!used[six[t]] && (5-i)+6*(w+1)+6*(d[t]-1)+1<=LIM){ used[six[t]]=1; self(self,t,w+1); used[six[t]]=0; }
        calls.pop_back(); } };
    rec(rec,s0,0); fprintf(stderr,"start kind %d row %d done, nodes %lld\n",s0&1,i,nodes); }
  printf("impossible up to %d:",LIM); int c=0; for(int n=1;n<=LIM;n++) if(!many.count(n)){printf(" %d",n);c++;} printf("\ncount %d nodes %lld\n",c,nodes); for(auto&m:many) printf("%d:%lld ",m.first,m.second); puts(""); FILE*f=fopen("short.ex","w"); for(auto&e:ex) fprintf(f,"%s\n",e.second.c_str()); fclose(f); }
