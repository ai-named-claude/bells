// unfair THREADS M1 M2 ... Mi : exact numbers of k (modulo L = lcm of all M) for each place of A, where A = (k-1) mod M1, then A = (A + k) mod M2, and so on up to Mi.
// With M = n-i+1 .. n this is the place of the i-th child out among n when a rhyme has k words. Other lists are for testing.
// Given k modulo D (what the M have in common), the residues k mod M are independent and uniform in their classes. So a distribution is known by its sums over classes.
// Counts are found modulo three primes below 2^61, and put together outside (exact.py).
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <numeric>
#include <thread>
#include <mutex>
typedef unsigned long long u; using std::vector;
const u P[3] = {2305843009213693951ULL, 2305843009213693921ULL, 2305843009213693907ULL};
int main(int c, char **v) {
  int T = atoi(v[1]); vector<int> m; for (int i = 2; i < c; i++) m.push_back(atoi(v[i]));
  int I = m.size(), n = m[I - 1], big = 0; u D = 1; for (int x : m) big = std::max(big, x);
  for (int i = 0; i < I; i++) for (int j = 0; j < i; j++) D = std::lcm(D, (u)std::gcd(m[i], m[j]));
  vector<int> d; for (int x : m) d.push_back(std::gcd((u)x, D));
  vector<u> tot[3]; for (auto &t : tot) t.assign(n, 0); std::mutex M; vector<std::thread> th;
  for (int t = 0; t < T; t++) th.emplace_back([&, t] {
    vector<u> me[3], X(big), Y(big), S(big); for (auto &q : me) q.assign(n, 0);
    for (u R = t; R < D; R += T) for (int z = 0; z < 3; z++) { u p = P[z];
      for (int x = 0; x < m[0]; x++) X[x] = (x + 1) % d[0] == (int)(R % d[0]);
      for (int i = 1; i < I; i++) { int e = d[i];
        for (int j = 0; j < e; j++) S[j] = 0;
        for (int x = 0, j = 0; x < m[i - 1]; x++) { S[j] += X[x]; if (S[j] >= p) S[j] -= p; if (++j == e) j = 0; }
        int j = (e - R % e) % e; for (int x = 0; x < m[i]; x++) { Y[x] = S[j]; if (++j == e) j = 0; } X.swap(Y); }
      for (int x = 0; x < n; x++) { u q = me[z][x] + X[x]; me[z][x] = q >= p ? q - p : q; } }
    std::lock_guard<std::mutex> g(M); for (int z = 0; z < 3; z++) for (int x = 0; x < n; x++) tot[z][x] = (tot[z][x] + me[z][x]) % P[z]; });
  for (auto &t : th) t.join();
  printf("D %llu\n", D); for (int x = 0; x < n; x++) printf("%llu %llu %llu\n", tot[0][x], tot[1][x], tot[2][x]);
}
