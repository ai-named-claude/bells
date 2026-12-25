// Blind search: for all pairs of patterns (front, back) on a small loop or Moebius band, is there one thread that sews every
// diagonal of the front pattern once on the front and every diagonal of the back pattern once on the back, changing sides at every hole?
//   g++ -O2 -o blind blind.cpp && ./blind n m band(0 loop, 1 Moebius) maxcells [open]
// It knows no theorem: it walks. Prints the pairs that work, as two numbers (bit x+n*y = cell x, y), and whether the thread closes.
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <array>
#include <unordered_set>
using namespace std; typedef unsigned long long u64;
int n, m, band; struct S { int u, v, su, sv; };              // a stitch joins the states: at hole u on side su -> at hole v on side sv (side = the physical side on which the NEXT stitch lies there)
// A hole is (x, y), 0 <= x < n. On the band, crossing the seam turns y into m-y and front into back. "Side" at a hole is measured in the frame of that hole.
int hole(int x, int y, int &flip) { flip = 0; if (x >= n) { x -= n; if (band) { y = m-y; flip = 1; } } return x+n*y; }
vector<S> E; unordered_set<u64> seen; int total; bool closedFound, openFound; int sh, ss;
void walk(int h, int side, u64 used, int k) {                 // side: on which side the next stitch lies, in the frame of hole h
  if (k == total) { if (h == sh && side == ss) closedFound = true; else openFound = true; return; }
  if (closedFound) return; u64 key = used*64+h*2+side; if (!seen.insert(key).second) return;
  for (size_t i = 0; i < E.size(); i++) if (!(used >> i & 1)) { const S &e = E[i]; if (e.u == h && e.su == side) walk(e.v, !e.sv, used | 1ull << i, k+1); if (e.v == h && e.sv == side) walk(e.u, !e.su, used | 1ull << i, k+1); }
}
int main(int c, char **a) {
  n = atoi(a[1]); m = atoi(a[2]); band = atoi(a[3]); int most = atoi(a[4]), N = n*m; long pairs = 0, good = 0, same = 0, open = 0;
  for (long F = 0; F < 1l << N; F++) for (long B = 0; B < 1l << N; B++) {
    int cells = __builtin_popcountl(F)+__builtin_popcountl(B); if (!cells || cells > most) continue; pairs++; E.clear();
    for (int side = 0; side < 2; side++) for (int y = 0; y < m; y++) for (int x = 0; x < n; x++) if ((side ? B : F) >> (x+n*y) & 1) for (int d = 0; d < 2; d++) { int f, g, u = hole(x, y+d, f), v = hole(x+1, y+1-d, g); E.push_back({u, v, side^f, side^g}); }
    total = E.size(); closedFound = openFound = false;
    for (int s = 0; s < 2*n*(m+1) && !closedFound; s++) { sh = s/2; ss = s%2; seen.clear(); walk(sh, ss, 0, 0); }
    if (closedFound || openFound) { good++; same += F == B; open += !closedFound; printf("%ld %ld %s\n", F, B, closedFound ? "closed" : "open"); }
  }
  fprintf(stderr, "n=%d m=%d %s: %ld pairs with up to %d cells, %ld can be sewn with one thread, %ld of them alike on both sides, %ld only with loose ends far apart\n", n, m, band ? "Moebius band" : "loop", pairs, most, good, same, open);
}
