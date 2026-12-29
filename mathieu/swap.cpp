// swap SEED SECONDS SETS < tables (caters.py) : as touch.cpp, but the number of sets of calls stays the same (small sets left out); one out, one in, until there is a single block.
#include <bits/stdc++.h>
using namespace std;
int main(int c,char**a){ mt19937_64 rg(atoll(a[1])*977+5); double sec=atof(a[2]); int K=atoi(a[3]); int n,ne,ord,pl; cin>>n>>ne>>ord>>pl; vector<int> ch(n),ta(n),tb(n),ei(n),ck(n),ka(n),kb(n),size(ne); for(int i=0;i<n;i++){cin>>ch[i]>>ck[i]>>ta[i]>>ka[i]>>tb[i]>>kb[i]>>ei[i]; size[ei[i]]++;} if(!cin)return 1;
  vector<char> s(ne); vector<int> seen(n,0); int st=0;
  auto blocks=[&](int&volt){ st++; int b=0; volt=0; for(int v=0;v<n;v++){ if(seen[v]==st)continue; b++; int u=v,k=0; while(seen[u]!=st){ seen[u]=st; k+=ck[u]; u=ch[u]; seen[u]=st; if(pl^s[ei[u]]){k+=kb[u];u=tb[u];} else {k+=ka[u];u=ta[u];} } volt=k%ord; } return b; };
  vector<int> on,off; int big=*max_element(size.begin(),size.end()); for(int i=0;i<ne;i++)if(size[i]==big)off.push_back(i); shuffle(off.begin(),off.end(),rg); while((int)on.size()<K){on.push_back(off.back());off.pop_back();s[on.back()]=1;}
  int volt,b=blocks(volt),low=b; auto t0=chrono::steady_clock::now(); double T=1; long it=0; map<int,long> seenb;
  while(true){ if(!(it&255)){ double x=chrono::duration<double>(chrono::steady_clock::now()-t0).count(); if(x>sec)break; double y=fmod(x,20)/20; T=1.3*pow(0.15,y); } it++; int i=rg()%on.size(),j=rg()%off.size(); s[on[i]]=0; s[off[j]]=1; int v,nb=blocks(v); if(nb<=b||exp((b-nb)/T)>(rg()%1000003)/1000003.0){ b=nb; swap(on[i],off[j]); if(b<=3)seenb[b]++; low=min(low,b); if(b==1&&__gcd(v,ord)==1){ fprintf(stderr,"FOUND after %ld tries\n",it); for(int k=0;k<ne;k++)putchar('0'+(pl^s[k])); puts(""); return 0; } } else { s[on[i]]=1; s[off[j]]=0; } }
  fprintf(stderr,"fewest blocks %d, %ld tries;",low,it); for(auto&x:seenb)fprintf(stderr," %d blocks %ld times",x.first,x.second); fprintf(stderr,"\n"); }
