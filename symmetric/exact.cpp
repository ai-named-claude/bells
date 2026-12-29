// exact SECONDS < folded graph (fold.py) : complete search for a palindromic extent (a path through all points of the folded graph between two turning changes) with a SAT solver. Prints FOUND and the word, or NONE (proved by the solver).
// One variable for each change between two classes and for each turning change. Each class has exactly two; exactly two turning changes. If the solver's answer falls into pieces, each piece gets a clause that it must be left.
#include <bits/stdc++.h>
#include <cassert>
#include <cadical/cadical.hpp>
using namespace std; struct Ed{int w,q,b;};
struct Stop:CaDiCaL::Terminator{ chrono::steady_clock::time_point t; bool terminate()override{return chrono::steady_clock::now()>t;} };
int main(int argc,char**argv){
  double sec=atof(argv[1]); int N,g,n,np,refl; cin>>N>>g>>n>>np>>refl; vector<vector<int>> mu(g,vector<int>(g)); for(auto&r:mu)for(int&x:r)cin>>x; vector<int> ord_(g),ex(g); for(int&x:ord_)cin>>x; for(int&x:ex)cin>>x; string ch; cin>>ch;
  vector<vector<Ed>> T(N,vector<Ed>(np)); for(auto&r:T)for(auto&e:r)cin>>e.w>>e.q>>e.b; if(!cin||!refl){fprintf(stderr,"bad input\n");return 1;}
  vector<vector<int>> id(N,vector<int>(np,0)); int m=0; vector<int> half; for(int v=0;v<N;v++)for(int p=0;p<np;p++){ if(id[v][p])continue; auto e=T[v][p]; if(e.w==v){ if(e.b>=n){id[v][p]=++m;half.push_back(m);} else id[v][p]=0; } else id[v][p]=id[e.w][e.q]=++m; }
  CaDiCaL::Solver S; Stop st; st.t=chrono::steady_clock::now()+chrono::milliseconds((long)(sec*1000)); S.connect_terminator(&st);
  auto cl=[&](vector<int> c){for(int x:c)S.add(x);S.add(0);};
  for(int v=0;v<N;v++){ vector<int> x; for(int p=0;p<np;p++)if(id[v][p])x.push_back(id[v][p]); int k=x.size(); if(k<2){puts("NONE (a class with fewer than two changes)");return 0;} // exactly two
    for(int i=0;i<k;i++){ vector<int> c; for(int j=0;j<k;j++)if(j!=i)c.push_back(x[j]); cl(c);} for(int a=0;a<k;a++)for(int b=a+1;b<k;b++)for(int c=b+1;c<k;c++)cl({-x[a],-x[b],-x[c]}); }
  { int h=half.size(); if(h<2){puts("NONE (no two turning changes)");return 0;} // exactly two of half: counter
    vector<array<int,3>> s(h); int nv=m; for(int i=0;i<h;i++)for(int j=0;j<3;j++)s[i][j]=++nv; for(int i=0;i<h;i++){ for(int j=0;j<3;j++){ if(i)cl({-s[i-1][j],s[i][j]}); if(j==0)cl({-half[i],s[i][0]}); else if(i)cl({-half[i],-s[i-1][j-1],s[i][j]}); vector<int> c={-s[i][j]}; if(i)c.push_back(s[i-1][j]); if(j==0){c.push_back(half[i]);cl(c);} else { auto d=c; d.push_back(half[i]); cl(d); if(i){c.push_back(s[i-1][j-1]);cl(c);} else cl({-s[i][j]}); } } } cl({s[h-1][1]}); cl({-s[h-1][2]}); }
  fprintf(stderr,"%d classes, %d changes between or in them, %zu turning\n",N,m,half.size()); int round=0; long cuts=0,badv=0;
  while(true){ int r=S.solve(); if(r==20){printf("NONE (proved, %d rounds, %ld cuts, %ld whole paths with the wrong end)\n",round,cuts,badv);return 0;} if(r!=10){printf("NOT DECIDED in %.0f s, %d rounds, %ld cuts\n",sec,round,cuts);return 0;} round++;
    vector<char> on(m+1); for(int i=1;i<=m;i++)on[i]=S.val(i)>0; vector<int> comp(N,-1); int nc=0; for(int v=0;v<N;v++)if(comp[v]<0){ vector<int> q={v}; comp[v]=nc; for(size_t i=0;i<q.size();i++)for(int p=0;p<np;p++){int x=id[q[i]][p],w=T[q[i]][p].w; if(x&&on[x]&&comp[w]<0){comp[w]=nc;q.push_back(w);}} nc++; }
    if(nc>1){ for(int c=0;c<nc;c++){ bool path=false; vector<int> out,hv; for(int v=0;v<N;v++)if(comp[v]==c)for(int p=0;p<np;p++){ int x=id[v][p]; if(!x)continue; if(T[v][p].w==v){ if(on[x])path=true; hv.push_back(x);} else if(comp[T[v][p].w]!=c)out.push_back(x); } if(!path)out.insert(out.end(),hv.begin(),hv.end()); cl(out); cuts++; } continue; }
    // one piece: walk it from one turning change to the other
    int v0=-1,ps=-1; for(int v=0;v<N&&v0<0;v++)for(int p=0;p<np;p++)if(T[v][p].w==v&&id[v][p]&&on[id[v][p]]){v0=v;ps=p;break;}
    int v=v0,in=ps,L=0; vector<int> E,V={v0}; int pe=-1; while(true){ int p=0; for(p=0;p<np;p++)if(p!=in&&id[v][p]&&on[id[v][p]])break; assert(p<np); if(T[v][p].w==v){pe=p;break;} E.push_back(p); L=mu[L][T[v][p].b]; in=T[v][p].q; v=T[v][p].w; V.push_back(v); } assert((int)V.size()==N);
    int iL=0; for(int b=0;b<g;b++)if(mu[L][b]==0)iL=b; int a=mu[mu[L][T[v][pe].b]][iL],c=T[v0][ps].b; if(ord_[mu[a][c]]!=n){ badv++; vector<int> k; for(int i=1;i<=m;i++)if(on[i])k.push_back(-i); cl(k); continue; }
    string w; int l=0,i=0,d=1,k=N-1; for(int s=0;s<5040;s++){ int p=d>0?(i<k?E[i]:pe):(i>0?T[V[i-1]][E[i-1]].q:ps); w+=ch[p]; assert(!ex[l]); l=mu[l][T[V[i]][p].b]; if(d>0){if(i<k)i++;else d=-1;} else {if(i>0)i--;else d=1;} }
    printf("%s\n",w.c_str()); fprintf(stderr,"FOUND after %d rounds, %ld cuts, %ld wrong ends\n",round,cuts,badv); return 0; }
}
