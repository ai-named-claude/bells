// full M THREADS [ONLY THIS TURNING RULE] : both strands in every cell, upright or crossing. A cell: 0 upright, 1 crossing with / on top, 2 crossing with \ on top. 3^M rows, 16 turning rules, 512 crossing rules.
// For each turning rule the longest repeat in rows over all crossing rules and starting rows; then the longest of all.
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <thread>
#include <vector>
using namespace std; typedef unsigned u;
int main(int n, char**v) { int m = atoi(v[1]), T = atoi(v[2]), only = n > 3 ? atoi(v[3]) : -1; u N = 1; vector<u> P; for (int i = 0; i < m; i++) { P.push_back(N); N *= 3; }
  u best[16] = {}; int rule[16] = {}; u row[16] = {};
  auto work = [&](int t) { vector<u> seen(N); int a[40], b[40];
    for (int g = t; g < 16; g += T) if (only < 0 || g == only) for (int c = 0; c < 512; c++) { int cell[3][3]; const int top[3] = {1, 2, 0};   // as in the paper: 2 on top, 1 no crossing, 0 below, seen from the strand that comes up from that cell
        for (int p = 0; p < 3; p++) for (int q = 0; q < 3; q++) cell[p][q] = !(g >> (2 * (p > 0) + (q > 0)) & 1) ? 0 : (c >> (3 * top[p] + (q == 0 ? 1 : 2 - top[q])) & 1) ? 1 : 2;
        fill(seen.begin(), seen.end(), 0u); u stamp = 0;
        for (u r0 = 0; r0 < N; r0++) if (!seen[r0]) { u from = stamp + 1, r = r0; while (!seen[r]) { seen[r] = ++stamp; u x = r; for (int j = 0; j < m; j++) { a[j] = x % 3; x /= 3; } for (int j = 0; j < m; j++) b[j] = cell[a[j]][a[j + 1 == m ? 0 : j + 1]]; r = 0; for (int j = 0; j < m; j++) r += P[j] * cell[b[j ? j - 1 : m - 1]][b[j]]; }
            if (seen[r] >= from) { u len = 2 * (stamp - seen[r] + 1); if (len > best[g]) { best[g] = len; rule[g] = c; row[g] = r; } } } } };
  vector<thread> th; for (int t = 0; t < T; t++) th.emplace_back(work, t); for (auto&x : th) x.join();
  int w = max_element(best, best + 16) - best; printf("m %2d longest %u (turning g=%d, crossing %d, row", m, best[w], w, rule[w]); u x = row[w]; for (int j = 0; j < m; j++) { printf(" %d", x % 3); x /= 3; } printf(") | by turning rule g:"); for (int g = 0; g < 16; g++) printf(" %u", best[g]); puts(""); }
