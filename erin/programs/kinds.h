// From mix.cpp: normal form, exchanges, reversal, canonical key of weak-solution sets. Call setup() after build().
// Keeps S n gS' for two sets of the pool, lists all other completions, adds the new ones. OUT gets the sets that were not in FILES.
#include "erin.h"
#include <mutex>
#include <thread>
#include <atomic>
typedef vector<short> St;                         // state chosen in each clump
static short mulg[NS][NS]; static unsigned long long Z[NS]; static int rev_[NS];
static vector<array<int,8>> EX; static vector<vector<int>> exAt(NS);   // exchanges: A states 0-3, B states 4-7 (same clumps pairwise)
static bool local_ok(const vector<char>&in,const int*w,int n){ for(int i=0;i<n;i++){int s=w[i]; for(int tr:{tOut[s],tIn[s]}){auto&t=TT[tr]; if(in[t[0]]+in[t[1]]+in[t[2]]!=in[t[3]]+in[t[4]]+in[t[5]])return false; for(int k=0;k<3;k++){int x=t[k];if(in[x]&&!in[suc[x][0]]&&!in[suc[x][1]])return false;x=t[3+k];if(in[x]&&!in[prd[x][0]]&&!in[prd[x][1]])return false;}}} return true; }
static void flipex(vector<char>&in,const array<int,8>&e,int from){ for(int i=0;i<4;i++){in[e[from+i]]=0;in[e[4-from+i]]=1;} }
static vector<int> freeex(vector<char>&in,vector<char>*mask){ vector<int> F; set<int> seen; for(int s=0;s<NS;s++)if(in[s])for(int x:exAt[s])if(seen.insert(x).second){auto&e=EX[x]; int fr=-1; if(in[e[0]]&&in[e[1]]&&in[e[2]]&&in[e[3]])fr=0; if(in[e[4]]&&in[e[5]]&&in[e[6]]&&in[e[7]])fr=4; if(fr<0)continue; flipex(in,e,fr); bool ok=local_ok(in,e.data(),8); flipex(in,e,4-fr); if(ok){F.push_back(fr?x+100000:x); if(mask)for(int i=0;i<8;i++)(*mask)[cl[e[i]]]=1;}} return F; }
static void normal(vector<char>&in){ for(int x:freeex(in,0))if(x>=100000)flipex(in,EX[x-100000],4); }
static St pack(const vector<char>&in){St r(NC);for(int s=0;s<NS;s++)if(in[s])r[cl[s]]=s;return r;}
static vector<char> unpack(const St&s){vector<char> v(NS,0);for(int x:s)v[x]=1;return v;}
static St dual(const St&s){St r(NC);for(int x:s){int y=rev_[x];r[cl[y]]=y;}return r;}
static unsigned long long canon1(const St&s){unsigned long long b=~0ull;for(int g=0;g<NS;g++){unsigned long long h=0;for(int x:s)h+=Z[mulg[g][x]];b=min(b,h);}return b;}
static unsigned long long canon(const St&s){ // s in normal form; the dual has to be normalised again
  auto d=unpack(dual(s)); normal(d); return min(canon1(s),canon1(pack(d))); }
static mutex mu; static vector<St> pool; static set<unsigned long long> keys; static vector<int> odds; static FILE*out; static map<string,int> kinds; static atomic<long> tries{0},cutoff{0},sols{0};
static string info(const St&s,bool&odd){ Sol r; auto in=unpack(s); if(!solve_arcs(in,r))return "BAD"; vector<int> uf(NS); for(int i=0;i<NS;i++)uf[i]=i; auto fnd=[&](int x){while(uf[x]!=x)x=uf[x]=uf[uf[x]];return x;}; for(int i=0;i<NS;i++)if(in[i])uf[fnd(i)]=fnd(r.to[i]); for(auto&q:r.Q){uf[fnd(q[0])]=fnd(q[1]);uf[fnd(q[1])]=fnd(q[2]);} int k=0;for(int i=0;i<NS;i++)k+=in[i]&&fnd(i)==i; int sym=0; for(int g=0;g<NS;g++){bool e=true;for(int x:s)if(!in[mulg[g][x]]){e=false;break;}sym+=e;} odd=r.loops0&1; char b[120]; sprintf(b,"%s loops0 %d Q %zu comp %d sym %d ex %zu",odd?"ODD ":"even",r.loops0,r.Q.size(),k,sym,freeex(in,0).size()); return b; }
static bool add(const St&s,bool file,string how){ auto k=canon(s); { lock_guard<mutex> g(mu); if(!keys.insert(k).second)return false; pool.push_back(s); } bool odd; string i=info(s,odd); lock_guard<mutex> g(mu); if(odd)odds.push_back(pool.size()-1); if(!file){ if(pool.size()<400||odd||pool.size()%200==0)printf("new %zu: %s   %s\n",pool.size(),i.c_str(),how.c_str()); for(int x:s)fprintf(out,"%s ",nm[x].c_str()); fprintf(out,"\n"); fflush(out); fflush(stdout);} kinds[i.substr(0,4)+i.substr(i.find(" Q"))]++; return true; }
struct Clock:CaDiCaL::Terminator{chrono::steady_clock::time_point t0;double lim;double el(){return chrono::duration<double>(chrono::steady_clock::now()-t0).count();}bool terminate()override{return el()>lim;}};
static void setup(){ mt19937_64 r0(12345); for(auto&z:Z)z=r0();
  for(int g=0;g<NS;g++)for(int s=0;s<NS;s++){string r;for(char ch:nm[s])r+=nm[g][ch-'1'];mulg[g][s]=id.at(r);}
  for(int s=0;s<NS;s++){ string x=nm[s]; for(int f:{3,1,3,1,3}){for(int i=0;i<7;){if(i+1==f){i++;continue;}swap(x[i],x[i+1]);i+=2;}} for(char&ch:x)ch=ch=='1'?'2':ch=='2'?'1':ch; rev_[s]=id.at(x);} // read backwards, bells 1 and 2 exchanged
  { const char*A[4]={"1234567","1236745","2314756","2316574"},*B[4]={"2314567","2316745","1234756","1236574"}; set<set<int>> seen; for(int g=0;g<NS;g++){array<int,8> e;for(int i=0;i<4;i++){e[i]=mulg[g][id.at(A[i])];e[4+i]=mulg[g][id.at(B[i])];} if(seen.insert(set<int>(e.begin(),e.begin()+4)).second){for(int i=0;i<8;i++)exAt[e[i]].push_back(EX.size());EX.push_back(e);}} }
}
