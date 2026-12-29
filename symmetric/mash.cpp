// mash SEED SECONDS HOWMANY < folded graph (fold.py) : Hamiltonian paths of the folded graph by turning ends round (Simon Melen's and Alexander Holroyd's way; in graph theory Posa's), joined to extents. Prints words of 5040 changes.
#include <bits/stdc++.h>
using namespace std; typedef unsigned long long u64;
int N,g,n,np,refl; vector<vector<int>> mu; vector<int> ord_,ex; string ch; struct Ed{int w,q,b;}; vector<vector<Ed>> T; vector<int> iv;
int main(int argc,char**argv){
  u64 seed=atoll(argv[1]); double sec=atof(argv[2]); int want=atoi(argv[3]); mt19937_64 rg(seed*7919+13);
  cin>>N>>g>>n>>np>>refl; mu.assign(g,vector<int>(g)); for(auto&r:mu)for(int&x:r)cin>>x; ord_.resize(g); ex.resize(g); for(int&x:ord_)cin>>x; for(int&x:ex)cin>>x; cin>>ch;
  T.assign(N,vector<Ed>(np)); for(auto&r:T)for(auto&e:r)cin>>e.w>>e.q>>e.b; if(!cin){fprintf(stderr,"bad input\n");return 1;}
  iv.resize(g); for(int a=0;a<g;a++)for(int b=0;b<g;b++)if(mu[a][b]==0)iv[a]=b;
  auto fl=[&](int c,int e){ if(!e)return ch[c]; char x=ch[c]; return x=='1'?'7':x=='7'?'1':x=='3'?'5':x=='5'?'3':x; };
  vector<int> V,E,pos(N,-1); V.push_back(rg()%N); pos[V[0]]=0; int last=-1; u64 steps=0; int found=0; auto t0=chrono::steady_clock::now(); size_t best=1;
  auto flip=[&](int j){ // reverse V[j+1..k]; edges between them turned
    int k=V.size()-1; vector<int> lab(k-j); // labels seen from the other side
    for(int i=j+1;i<k;i++) lab[i-j-1]=T[V[i]][E[i]].q;
    reverse(V.begin()+j+1,V.end()); int m=k-j-1; for(int i=0;i<m;i++) E[j+1+i]=lab[m-1-i]; for(int i=j+1;i<=k;i++)pos[V[i]]=i; };
  auto turn=[&]{ int k=V.size()-1; vector<int> lab(k); for(int i=0;i<k;i++)lab[i]=T[V[i]][E[i]].q; reverse(V.begin(),V.end()); for(int i=0;i<k;i++)E[i]=lab[k-1-i]; for(int i=0;i<=k;i++)pos[V[i]]=i; last=-1; };
  int sect=5040; if(!count_if(ex.begin(),ex.end(),[](int x){return x;}))sect=5040/n; u64 since=0,seen=0; bool even=getenv("EVEN"); long evenest=1L<<60,dnow=1L<<60; bool four=getenv("FOUR"); double cool=getenv("COOL")?atof(getenv("COOL")):0; vector<int> V0,E0; auto now=[&]{return chrono::duration<double>(chrono::steady_clock::now()-t0).count();};
  while(found<want){
    if(!(++steps&1023)){ if(chrono::duration<double>(chrono::steady_clock::now()-t0).count()>sec)break; if(++since>4000){ // start again
        for(int v:V)pos[v]=-1; V.clear();E.clear();V.push_back(rg()%N);pos[V[0]]=0;last=-1;since=0; } }
    int k=V.size()-1,v=V[k]; int back=k?T[V[k-1]][E[k-1]].q:-1; best=max(best,V.size());
    if((int)V.size()==N){ // can it be closed?
      vector<int> Lf(N); Lf[0]=0; for(int i=0;i<k;i++)Lf[i+1]=mu[Lf[i]][T[V[i]][E[i]].b];
      auto prove=[&](const string&w){ set<string> rows; string r="1234567"; for(char x:w){ rows.insert(r); static const map<char,vector<int>> S={{'1',{1,3,5}},{'3',{0,3,5}},{'5',{0,2,5}},{'7',{0,2,4}},{'a',{0,5}},{'b',{1,4}}}; for(int i:S.at(x))swap(r[i],r[i+1]); } if(rows.size()!=5040||r!="1234567"){fprintf(stderr,"a word that is no extent: mistake in the program\n");exit(1);} };                       // every word is rung before it is printed
      auto whole=[&](const string&w){ string z; while((int)z.size()<5040)z+=w; return z; };  // w is one section; without left and right exchanged all sections are alike
      auto emit=[&](int pe,int ps){ string w; if(!refl){ int L=0; for(int r=0;r*N<sect;r++){ for(int i=0;i<N;i++){ int p=i<k?E[i]:pe; w+=fl(p,ex[L]); L=mu[L][T[V[i]][p].b]; } } }
        else { int L=0,i=0,d=1; for(int s=0;s<sect;s++){ int p=d>0?(i<k?E[i]:pe):(i>0?T[V[i-1]][E[i-1]].q:ps); w+=fl(p,ex[L]); L=mu[L][T[V[i]][p].b]; if(d>0){ if(i<k)i++; else d=-1; } else { if(i>0)i--; else d=1; } } }
        if(even){ // EVEN=1: only words that are more even than all before: how far the counts of the single changes and of the pairs are from equal
          int c1[128]={},c2[128][128]={}; for(int i=0;i<sect;i++){c1[(int)w[i]]++;c2[(int)w[i]][(int)w[(i+1)%sect]]++;} long d=0; int m=ch.size(); for(char x:ch){d+=20L*abs(c1[(int)x]-sect/m); for(char y:ch)if(x!=y)d+=abs(c2[(int)x][(int)y]-sect/m/(m-1));}
          if(cool>0){ // COOL=t: the same for three in a row, with cooling from t: a worse line is kept now and then, otherwise back to the last one
            static map<string,int> none; int c3[4][4][4]={}; auto at=[&](int i){return (int)ch.find(w[i%sect]);}; for(int i=0;i<sect;i++)c3[at(i)][at(i+1)][at(i+2)]++; d=0; int ideal=sect/m/(m-1)/(m-1); for(int x=0;x<m;x++)for(int y=0;y<m;y++)for(int z=0;z<m;z++)if(x!=y&&y!=z)d+=abs(c3[x][y][z]-ideal);
            if(four){ static int c4[4][4][4][4]; memset(c4,0,sizeof c4); for(int i=0;i<sect;i++)c4[at(i)][at(i+1)][at(i+2)][at(i+3)]++; for(int x=0;x<m;x++)for(int y=0;y<m;y++)for(int z=0;z<m;z++)for(int u=0;u<m;u++)if(x!=y&&y!=z&&z!=u)d+=max(0,max(sect/108-c4[x][y][z][u],c4[x][y][z][u]-(sect+107)/108)); }
            double T0=cool*pow(0.05,min(1.0,now()/sec)); if(d<=dnow||exp((dnow-d)/T0)>(rg()%1000000)/1e6){dnow=d;V0=V;E0=E;} else {V=V0;E=E0;for(int i=0;i<N;i++)pos[V[i]]=i;last=-1;} }
          seen++; if(d>=evenest)return; evenest=d; string z=whole(w); prove(z); printf("%s\n",z.c_str()); fflush(stdout); if(!d)found=want; return; }
        string z=whole(w); prove(z); puts(z.c_str()); fflush(stdout); found++; };
      if(!refl){ for(int p=0;p<np;p++)if(p!=back&&T[v][p].w==V[0]&&(N>2||1)){ if(k&&T[v][p].q==E[0])continue; if(ord_[mu[Lf[k]][T[v][p].b]]==n){ emit(p,-1); since=0; break; } } }
      else { for(int p=0;p<np;p++)if(T[v][p].w==v&&T[v][p].b>=n&&p!=back)for(int q=0;q<np;q++)if(T[V[0]][q].w==V[0]&&T[V[0]][q].b>=n&&q!=E[0]){
          int a=mu[mu[Lf[k]][T[v][p].b]][iv[Lf[k]]]; int c=T[V[0]][q].b; if(ord_[mu[a][c]]==n){ emit(p,q); since=0; p=np; break; } } }
      if(found>=want)break;
      k=V.size()-1; v=V[k]; back=k?T[V[k-1]][E[k-1]].q:-1;                    // the cooling may have put an older line back
    }
    // extend or turn the end round
    int c[8],m=0; bool ext=false; for(int p=0;p<np;p++){ int w=T[v][p].w; if(w!=v&&p!=back&&pos[w]<0){ if(!ext){m=0;ext=true;} c[m++]=p; } else if(!ext&&w!=v&&p!=back&&w!=(k?V[k-1]:-1)&&w!=last)c[m++]=p; }
    if(!m){ turn(); continue; } int p=c[rg()%m],w=T[v][p].w;
    if(ext){ E.push_back(p); V.push_back(w); pos[w]=V.size()-1; last=-1; }
    else { int j=pos[w]; last=V[j+1]; int nl=T[v][p].q; int oldv=v; flip(j); E[j]=nl; (void)oldv; last=w; if(!(rg()%16))turn(); }
  }
  if(even)fprintf(stderr,"looked at %llu, unevenness %ld; ",seen,evenest);
  fprintf(stderr,"%d found, %llu steps, longest path %zu of %d\n",found,steps,best,N); }
