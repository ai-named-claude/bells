// The same number from the definition: every choice of six permutations, b2 = c fixed. ./brute D  (D <= 4)
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <numeric>
#include <vector>
using namespace std;
int main(int, char **s) {
  int d = atoi(s[1]); vector<vector<int>> S; vector<int> p(d); iota(p.begin(), p.end(), 0); do S.push_back(p); while (next_permutation(p.begin(), p.end()));
  int n = S.size(); auto id = [&](const vector<int> &q) { return int(lower_bound(S.begin(), S.end(), q) - S.begin()); };
  vector<int> M(n * n), I(n), K(n);                  // product (first a, then b), inverse, number of cycles
  for (int a = 0; a < n; a++) { vector<int> q(d); for (int i = 0; i < d; i++) q[S[a][i]] = i; I[a] = id(q);
    vector<char> seen(d); for (int i = 0; i < d; i++) if (!seen[i]) { K[a]++; for (int j = i; !seen[j]; j = S[a][j]) seen[j] = 1; }
    for (int b = 0; b < n; b++) { for (int i = 0; i < d; i++) q[i] = S[b][S[a][i]]; M[a * n + b] = id(q); } }
  auto m = [&](int a, int b) { return M[a * n + b]; };
  vector<int> c(d); for (int i = 0; i < d; i++) c[i] = (i + 1) % d; int C = id(c); long good = 0;
  #pragma omp parallel for reduction(+ : good)
  for (int a1 = 0; a1 < n; a1++) for (int a2 = 0; a2 < n; a2++) for (int a3 = 0; a3 < n; a3++) for (int a4 = 0; a4 < n; a4++) {
    if (K[m(m(a1, a2), m(a3, a4))] != 1) continue;
    for (int b1 = 0; b1 < n; b1++) for (int b3 = 0; b3 < n; b3++) {
      if (K[m(I[b1], b3)] != 1) continue;            // z+ -> y+ -> z- -> y- -> z+
      // faces, each walked from a pole: z- x+ y+ z-, z- y+ x- z-, z- x- y- z-, z- y- x+ z-
      int f = K[a1] + K[a2] + K[a3] + K[a4] + K[m(a1, I[b1])] + K[m(m(b1, a2), I[C])] + K[m(m(C, a3), I[b3])] + K[m(b3, a4)];
      good += 8 * d - f == 2 * d - 2;                // a sphere: V - E + F = 6d - 12d + f = 2
    }
  }
  printf("d %d: %ld\n", d, good);
}
