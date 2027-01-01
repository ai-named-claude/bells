// slanted M : every strand slanted for ever (turning rule 511). All starting rows, all crossing rules that can matter, on a ring of M cells: the longest repeat in rows.
// A cell: 0 empty, 1 only the strand going right, 2 only the one going left, 3 both with / on top, 4 both with \ on top. 5^M rows.
// Sorted by which strands are missing: none; some in one direction only; some in both directions.
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <vector>
using namespace std; typedef unsigned u;
int main(int n, char**v) { int m = atoi(v[1]); u N = 1; vector<u> P; for (int i = 0; i < m; i++) { P.push_back(N); N *= 5; }
  vector<u> seen(N); vector<unsigned char> kind(N), a(m), b(m); u best[3] = {0, 0, 0}; int rule[3] = {0, 0, 0}; u row[3] = {0, 0, 0};
  auto get = [&](u r, vector<unsigned char>&x) { for (int i = 0; i < m; i++) { x[i] = r % 5; r /= 5; } };
  for (u r = 0; r < N; r++) { get(r, a); int R = 0, L = 0; for (int i = 0; i < m; i++) { R += a[i] == 1 || a[i] > 2; L += a[i] > 1; } kind[r] = R == m && L == m ? 0 : R == m || L == m ? 1 : 2; }
  const int topR[5] = {1, 1, 1, 2, 0}, topL[5] = {1, 1, 1, 0, 2};
  for (int c = 0; c < 512; c++) { unsigned char cell[5][5]; for (int p = 0; p < 5; p++) for (int q = 0; q < 5; q++) { bool r = p == 1 || p > 2, l = q > 1; cell[p][q] = r && l ? (c >> (3 * topR[p] + topL[q]) & 1 ? 3 : 4) : r ? 1 : l ? 2 : 0; }
    fill(seen.begin(), seen.end(), 0u); u stamp = 0;
    for (u r0 = 0; r0 < N; r0++) if (!seen[r0]) { u from = stamp + 1, r = r0; while (!seen[r]) { seen[r] = ++stamp; get(r, a); for (int j = 0; j < m; j++) b[j] = cell[a[j]][a[(j + 1) % m]]; r = 0; for (int j = 0; j < m; j++) r += P[j] * cell[b[(j + m - 1) % m]][b[j]]; }
        if (seen[r] >= from) { u len = 2 * (stamp - seen[r] + 1); int k = kind[r]; if (len > best[k]) { best[k] = len; rule[k] = c; row[k] = r; } } } }
  printf("m %2d | no strand missing %5u (crossing %3d) | missing in one direction %5u (crossing %3d) | in both %5u\n", m, best[0], rule[0], best[1], rule[1], best[2]); }
