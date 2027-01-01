// single_path M : both strands in every cell. Turning rule: cross if exactly ONE of the two cells below crosses (g = 6 in full.cpp), all rows.
// Which cells cross is then Rule 90. Every crossing has exactly one crossing below it, so what it remembers (/ or \, kept or exchanged by the crossing rule) comes along one single path.
// For every cycle of Rule 90 (L rows) the paths, followed back through the L rows, permute the crossings (those that matter). A loop of k crossings repeats after k*L rows, or 2*k*L if it is exchanged an odd number of times.
// Prints the longest repeat and how it comes about.
#include <cstdio>
#include <cstdlib>
#include <numeric>
#include <vector>
using namespace std; typedef unsigned long long u; typedef unsigned w;
int main(int n, char**v) { int m = atoi(v[1]); w N = 1u << m, full = N - 1; vector<unsigned char> seen((N + 7) / 8); auto get = [&](w x) { return seen[x >> 3] >> (x & 7) & 1; };
  auto step = [&](w x) { return ((x << 1 | x >> (m - 1)) ^ (x >> 1 | (x & 1) << (m - 1))) & full; };
  // in a cycle? for odd m: an even number of crossings; in general: repeat the step often enough: take the image under 2^k steps with 2^k >= m
  u best = 0, L0 = 0, K = 0; w row = 0; int sg = 0; u cycles = 0;
  for (w s = 0; s < N; s++) { if (get(s)) continue; w x = s; for (int i = 0; i < 2 * m; i++) x = step(x); if (get(x)) { seen[s >> 3] |= 1 << (s & 7); continue; }
    vector<w> C; w y = x; do { C.push_back(y); seen[y >> 3] |= 1 << (y & 7); y = step(y); } while (y != x); seen[s >> 3] |= 1 << (s & 7); cycles++; u L = 2 * C.size();
    // follow every crossing of row x back through one whole cycle
    vector<int> to(m, -1), a(m, 0), b(m, 0); for (int j = 0; j < m; j++) if (x >> j & 1) { int p = j, na = 0, nb = 0; for (size_t i = C.size(); i--;) { w r = C[i], h = (r ^ (r >> 1 | (r & 1) << (m - 1))) & full; // h: the row between, cell j of it lies over j and j+1
            int l = (p + m - 1) % m; if (h >> l & 1) { p = l; na++; } else nb++;      // left one below: l, right one below: p
            if (!(h >> p & 1)) { puts("no crossing below"); return 1; }
            if (r >> p & 1) na++; else { p = (p + 1) % m; nb++; } if (!(r >> p & 1)) { puts("no crossing below"); return 1; } }
          to[j] = p; a[j] = na & 1; b[j] = nb & 1; }
    for (int sign = 0; sign < 4; sign++) { u k = 1; for (int j = 0; j < m; j++) if (x >> j & 1) { int p = j, len = 0, s2 = 0; do { s2 ^= (sign & 1 ? a[p] : 0) ^ (sign >> 1 ? b[p] : 0); p = to[p]; len++; } while (p != j && len <= m); if (p != j) continue; k = lcm(k, (u)len * (s2 ? 2 : 1)); }
      if (k * L > best) { best = k * L; L0 = L; K = k; row = x; sg = sign; } } }
  printf("m %2d longest %8llu = %llu rows of Rule 90 times %llu (exchanged along left %d right %d), %llu cycles, row ", m, best, L0, K, sg & 1, sg >> 1, cycles); for (int j = 0; j < m; j++) putchar('0' + (row >> j & 1)); puts(""); }
