// A400927(n): times measurable from the start with n uneven one-hour candles that may be lit at both ends and blown out.
// States with m gone: every multiset of k = n-m numbers 1..2^m (units 1/2^m hour), all of them occur (states.py), so they are numbered
// directly: rank of a1 <= ... <= ak is sum C(a_i - 1 + i - 1, i), i from 1. With each state goes the set of moments at which it can be had, as bits
// in units of 1/2^m, up to m hours.
// With "any": A400926(n), times between any two moments. Every situation can be had, so the clock may start in each of them: every state gets the time 0 as well.
//     g++ -O3 -march=native -fopenmp term.cpp -o term;  term N [any]
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <vector>
#include <algorithm>
#include <omp.h>
using namespace std; typedef uint64_t u64;
int n; u64 C[5000][16];
struct Layer { int m,k; u64 cnt; size_t w; vector<u64> b; };
u64 rnk(const int*a,int k){ u64 r=0; for(int i=1;i<=k;i++) r+=C[a[i-1]-1+i-1][i]; return r; }
void unrnk(u64 r,int k,int*a,int top){ for(int i=k;i>=1;i--){ int lo=i-1,hi=top; while(lo<hi){ int c=(lo+hi+1)/2; if(C[c][i]<=r) lo=c; else hi=c-1; } a[i-1]=lo-(i-1)+1; r-=C[lo][i]; } }
int main(int c,char**v){
    n=atoi(v[1]); bool every=c>2; for(int i=0;i<5000;i++){ C[i][0]=1; for(int j=1;j<16;j++) C[i][j]= i? C[i-1][j-1]+C[i-1][j] : 0; }
    vector<Layer> L(n+1);
    for(int m=0;m<=n;m++){ int k=n-m; L[m]={m,k,C[(1<<m)+k-1][k],(size_t)((((u64)m<<m)>>6)+1),{}}; L[m].b.assign(L[m].cnt*L[m].w,0); }
    L[0].b[0]=1; if(every) for(auto&l:L) for(u64 s=0;s<l.cnt;s++) l.b[s*l.w]|=1; vector<u64> T((((u64)n<<n)>>6)+2,0);
    for(int m=0;m<n;m++){ Layer&A=L[m]; int k=A.k;
        #pragma omp parallel
        { vector<u64> mine(T.size(),0); int a[16],e[16],q[16];
          #pragma omp for schedule(dynamic,256)
          for(u64 s=0;s<A.cnt;s++){ const u64*S=&A.b[s*A.w]; bool any=false; for(size_t i=0;i<A.w;i++) any|=S[i]!=0; if(!any){ printf("state %llu of layer %d never occurs\n",(unsigned long long)s,m); exit(1); }
            unrnk(s,k,a,(1<<m)+k);                                  // in units 1/2^m; from here in half units
            int seen[32],ns=0;
            for(int i=0;i<k;i++) for(int f=1;f<=2;f++){ int d=2*a[i]/f; bool old=false; for(int j=0;j<ns;j++) old|=seen[j]==d; if(!old) seen[ns++]=d; }
            for(int z=0;z<ns;z++){ int d=seen[z];           // the next interval is d half units long; every candle takes 0, 1 or 2 flames, none may go below 0, one at least must go out
                int top[16]; for(int i=0;i<k;i++) top[i]= 2*a[i]>=2*d?2: 2*a[i]>=d?1:0;
                for(int i=0;i<k;i++) e[i]=0;
                // the moments, moved by d, in half units: written into the final set once
                for(size_t i=0;i<A.w;i++) for(u64 x=S[i];x;x&=x-1){ u64 t=(((u64)i<<6|__builtin_ctzll(x))*2+d)<<(n-m-1); mine[t>>6]|=1ull<<(t&63); }
                while(true){
                    int g=0; bool out=false, canon=true; for(int i=0;i<k;i++){ if(i&&a[i]==a[i-1]&&e[i]<e[i-1]) canon=false; int r=2*a[i]-e[i]*d; if(r) q[g++]=r; else out=true; }
                    if(out&&canon&&g){ int m2=n-g, sh=m2-m-1; Layer&B=L[m2]; sort(q,q+g); for(int i=0;i<g;i++) q[i]<<=sh;
                        u64*D=&B.b[rnk(q,g)*B.w];
                        for(size_t i=0;i<A.w;i++) for(u64 x=S[i];x;x&=x-1){ u64 t=(((u64)i<<6|__builtin_ctzll(x))*2+d)<<sh; u64 bit=1ull<<(t&63);
                            if(!(__atomic_load_n(&D[t>>6],__ATOMIC_RELAXED)&bit)) __atomic_fetch_or(&D[t>>6],bit,__ATOMIC_RELAXED); } }
                    int i=0; while(i<k&&e[i]==top[i]) e[i++]=0; if(i==k) break; e[i]++;
                } } }
          #pragma omp critical
          for(size_t i=0;i<T.size();i++) T[i]|=mine[i]; }
        vector<u64>().swap(A.b); fprintf(stderr,"layer %d done, %llu states\n",m,(unsigned long long)A.cnt);
    }
    u64 U=1ull<<n,num=0,gap=0; for(u64 t=1;t<=n*U;t++){ bool h=T[t>>6]>>(t&63)&1; num+=h; if(!h&&!gap&&t>=U) gap=t; }
    printf("%d candles, %s: %llu times, first gap after the hour %llu/%llu\n",n,every?"between any two moments":"from the start",(unsigned long long)num,(unsigned long long)gap,(unsigned long long)U);
}
