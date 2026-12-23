// Shared: the 2520 states, moves, clumps, triples, and the clauses of a weak solution. State numbers: lexicographic order of the even rows.
#pragma once
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <map>
#include <random>
#include <set>
#include <sstream>
#include <string>
#include <vector>
#include <cadical/cadical.hpp>
using namespace std;
static const int NS=2520,NC=840;
static string nm[NS]; static map<string,int> id; static int suc[NS][2],prd[NS][2],cl[NS],mem_[NC][3]; static vector<array<int,6>> TT; static int tOut[NS],tIn[NS];
static string plainf(const string&s){return string()+s[2]+s[0]+s[4]+s[1]+s[6]+s[3]+s[5];}
static string bobf(const string&s){return string()+s[2]+s[0]+s[4]+s[1]+s[3]+s[5]+s[6];}
static void build(){ string p="1234567"; int n=0; do{int v=0;for(int i=0;i<7;i++)for(int j=i+1;j<7;j++)v+=p[i]>p[j]; if(v%2==0){nm[n]=p;id[p]=n++;}}while(next_permutation(p.begin(),p.end()));
  map<string,int> c; vector<int> k(NC,0); for(int i=0;i<NS;i++){string q=nm[i].substr(3); if(!c.count(q)){int z=c.size();c[q]=z;} cl[i]=c[q]; mem_[cl[i]][k[cl[i]]++]=i;}
  for(int i=0;i<NS;i++){suc[i][0]=id.at(plainf(nm[i]));suc[i][1]=id.at(bobf(nm[i]));} for(int i=0;i<NS;i++)for(int f=0;f<2;f++)prd[suc[i][f]][f]=i;
  vector<char> d(NS,0); for(int i=0;i<NS;i++)if(!d[i]){int a=i,b=prd[suc[a][0]][1],e=prd[suc[b][0]][1]; d[a]=d[b]=d[e]=1; for(int x:{a,b,e})tOut[x]=TT.size(); for(int x:{a,b,e})tIn[suc[x][0]]=TT.size(); TT.push_back({a,b,e,suc[a][0],suc[b][0],suc[e][0]});} }
static vector<vector<int>> clauses(){ vector<vector<int>> L; for(int c=0;c<NC;c++){auto*x=mem_[c]; L.push_back({x[0]+1,x[1]+1,x[2]+1}); for(int i=0;i<3;i++)for(int j=0;j<i;j++)L.push_back({-x[i]-1,-x[j]-1});}
  for(auto&t:TT)for(int side=0;side<2;side++)for(int y=1;y<8;y++)for(int z=1;z<8;z++)if(__builtin_popcount(y)+__builtin_popcount(z)==4){vector<int> k;for(int i=0;i<3;i++){if(y>>i&1)k.push_back(-t[3*side+i]-1);if(z>>i&1)k.push_back(t[3*(1-side)+i]+1);}L.push_back(k);}
  for(int s=0;s<NS;s++){L.push_back({-s-1,suc[s][0]+1,suc[s][1]+1});L.push_back({-s-1,prd[s][0]+1,prd[s][1]+1});} return L; }
struct Sol{ vector<char> in; vector<int> to; vector<array<int,3>> Q; int loops0=0; }; // to: next state (complete Q-sets plain)
static int countloops(const vector<int>&to){ static thread_local vector<int> seen(NS,0); static thread_local int st=0; st++; int L=0; for(int s=0;s<NS;s++)if(to[s]>=0&&seen[s]!=st){L++;for(int x=s;seen[x]!=st;x=to[x])seen[x]=st;} return L; }
static bool solve_arcs(const vector<char>&in,Sol&r){ // the matching between S and S; false if S is not good
  r.in=in; r.to.assign(NS,-1); r.Q.clear(); for(int c=0;c<NC;c++)if(in[mem_[c][0]]+in[mem_[c][1]]+in[mem_[c][2]]!=1)return false;
  for(auto&t:TT){int me[3],e=0,k=0; for(int i=0;i<3;i++){if(in[t[i]])me[e++]=t[i];k+=in[t[3+i]];} if(e!=k)return false; if(e==3)r.Q.push_back({t[0],t[1],t[2]}); bool ok=e==0; for(int b=0;b<(1<<e)&&!ok;b++){bool g=true;for(int i=0;i<e&&g;i++){int u=suc[me[i]][b>>i&1];if(!in[u])g=false;for(int j=0;j<i&&g;j++)if(suc[me[j]][b>>j&1]==u)g=false;} if(g){ok=true;for(int i=0;i<e;i++)r.to[me[i]]=suc[me[i]][b>>i&1];}} if(!ok)return false;}
  r.loops0=countloops(r.to); return true; }
static vector<vector<char>> readsets(const char*fn){ // lines of 840 rows, or a file "row call" per line
  vector<vector<char>> R; ifstream f(fn); string l; vector<char> one(NS,0); int k=0; while(getline(f,l)){istringstream i(l); vector<string> w; string x; while(i>>x)w.push_back(x); if(w.size()==840){vector<char> v(NS,0);for(auto&y:w)v[id.at(y)]=1;R.push_back(v);} else if(w.size()==2){one[id.at(w[0])]=1;if(++k==840)R.push_back(one);} } return R; }
static int anneal(Sol&r,double secs,mt19937_64&rng,vector<int>*bestto=0){ int K=r.Q.size(); vector<int> to=r.to; int cur=countloops(to),best=cur; if(bestto)*bestto=to; if(!K)return best; vector<char> k(K,0); uniform_real_distribution<double> U(0,1); auto t0=chrono::steady_clock::now(); long it=0; double T=1.5;
  while(best>1&&!(best==2&&cur%2==0)){ if((it++&31)==0){double e=chrono::duration<double>(chrono::steady_clock::now()-t0).count();if(e>secs)break;T=1.5*pow(0.1/1.5,e/secs);} int q=rng()%K; auto turn=[&](){k[q]^=1;for(int s:r.Q[q])to[s]=suc[s][(int)k[q]];}; turn(); int x=countloops(to); if(x<=cur||U(rng)<exp((cur-x)/T)){cur=x;if(x<best){best=x;if(bestto)*bestto=to;}}else turn(); } return best; }
