// check11 FILE BELLS D [ROWS] : ROWS only for a test with a round block that is no extent. Reads changes (16 bits each, low byte first, bit k-1 = swap k), knows nothing of how they were made. Checks: every change is legal, all rows once, round at the end, no two swaps that differ by 1 within D changes in a row (also over the end); then strikes out blocks of rows for real.
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <random>
using namespace std;
int main(int ac, char **v) { FILE *f = fopen(v[1], "rb"); int n = atoi(v[2]), D = atoi(v[3]); long N = 1; for (int i = 2; i <= n; i++) N *= i; long all = N; if (ac > 4) N = atol(v[4]); vector<unsigned char> b(2*N+2); long got = fread(b.data(), 1, 2*N+2, f); if (got != 2*N) { printf("BAD: %ld bytes instead of %ld\n", got, 2*N); return 1; } vector<unsigned short> c(N); for (long i = 0; i < N; i++) c[i] = b[2*i] | b[2*i+1] << 8;
    vector<signed char> R((size_t)N*n); signed char r[16]; for (int k = 0; k < n; k++) r[k] = k; vector<bool> seen(all); long fact[16]; fact[0] = 1; for (int i = 1; i < 16; i++) fact[i] = fact[i-1]*i;
    for (long i = 0; i < N; i++) { memcpy(&R[i*n], r, n); long x = 0; int left = (1 << n)-1; for (int k = 0; k < n; k++) { x += __builtin_popcount(left & ((1 << r[k])-1))*fact[n-1-k]; left &= ~(1 << r[k]); } if (seen[x]) { printf("BAD: row %ld comes twice\n", i); return 1; } seen[x] = true; int m = c[i]; if (!m || m >> (n-1) || m & m << 1) { printf("BAD: change %ld is not legal\n", i); return 1; } for (int k = 0; k < n-1; k++) if (m >> k & 1) swap(r[k], r[k+1]); }
    for (int k = 0; k < n; k++) if (r[k] != k) { puts("BAD: not round at the end"); return 1; }
    long near = 1000000, at = -1; vector<long> last(n, -1000000); for (long i = 0; i < N+1000; i++) for (int k = 0; k < n-1; k++) if (c[i%N] >> k & 1) { for (int o : {k-1, k+1}) if (o >= 0 && o < n-1 && i-last[o] < near) near = i-last[o], at = i; last[k] = i; }
    printf("%ld rows, each once, round; the two nearest swaps that are too close are %ld changes apart (at change %ld)\n", N, near, at);
    // striking out: rows i+1 .. i+k away; then the bells must move by at most one place from row i to row i+k+1
    auto legal = [&](long i, int k) { const signed char *a = &R[i*n], *z = &R[((i+k+1)%N)*n]; for (int p = 0; p < n; p++) { if (a[p] == z[p]) continue; if (p+1 < n && a[p] == z[p+1] && a[p+1] == z[p]) { p++; continue; } return false; } return true; };
    for (int k = 1; k <= D; k++) { long bad = 0; for (long i = 0; i < N; i++) bad += !legal(i, k); printf("strike out %d rows: %ld of %ld places fail\n", k, bad, N); }
    puts(near >= D ? "GOOD" : "BAD: too near"); return near < D; }
