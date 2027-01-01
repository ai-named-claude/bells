// How many weavings of three threads (A over B over C over A, alternating, on a sphere) have 6d crossings?
// ./count DMAX [LIST [KINDS]]   LIST: print all up to this degree for classes.py. KINDS: count the kinds up to this degree. A weaving is a branched covering of the octahedron of degree d; see NOTES.md.
// Crossings of the octahedron: 0 = z+, 1 = z-, 2 = x+, 3 = y+, 4 = x-, 5 = y-. The edges from z+ and the one from z- to x+ carry no permutation;
// x+ y+ x- y- x+ carry a1 a2 a3 a4, z- to y+, x-, y- carry b1, b2, b3. Permutations act from the left to the right.
#include <algorithm>
#include <array>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <set>
#include <vector>
using namespace std;
typedef array<signed char, 9> P;
int d;
P mul(const P &a, const P &b) { P c{}; for (int i = 0; i < d; i++) c[i] = b[a[i]]; return c; }
P inv(const P &a) { P c{}; for (int i = 0; i < d; i++) c[a[i]] = i; return c; }
int cyc(const P &a) { int n = 0, s = 0; for (int i = 0; i < d; i++) if (!(s >> i & 1)) { n++; for (int j = i; !(s >> j & 1); j = a[j]) s |= 1 << j; } return n; }
int rk(const P &a) { return d - cyc(a); }
int longest(const P &a) { int m = 0; for (int i = 0; i < d; i++) { int k = 0, j = i; do j = a[j], k++; while (j != i); m = max(m, k); } return m; }
// the weaving as a map: half edges 4 v + i counterclockwise, even i = the strand that lies over; the same numbers as build() in classes.py
struct Map { int n; int mate[24 * 9]; };
void build(Map &m, const P &a1, const P &a2, const P &a3, const P &a4, const P &b1, const P &b2, const P &b3, const P &one) {
  static const int around[6][4] = {{3, 4, 5, 2}, {3, 2, 5, 4}, {0, 5, 1, 3}, {2, 1, 4, 0}, {0, 3, 1, 5}, {2, 0, 4, 1}};
  m.n = 24 * d; auto place = [&](int u, int w) { for (int i = 0; i < 4; i++) if (around[u][i] == w) return i; return -1; };
  auto edge = [&](int u, int w, const P &p) { int i = place(u, w), j = place(w, u); for (int s = 0; s < d; s++) { int g = 4 * (u * d + s) + i, h = 4 * (w * d + p[s]) + j; m.mate[g] = h; m.mate[h] = g; } };
  for (int w = 2; w < 6; w++) edge(0, w, one);
  edge(2, 3, a1); edge(3, 4, a2); edge(4, 5, a3); edge(5, 2, a4); edge(1, 2, one); edge(1, 3, b1); edge(1, 4, b2); edge(1, 5, b3); }
// read the map off from a half edge, clockwise when sign is -1, and compare with what was read before: -1 smaller, 0 the same, 1 larger
int read_off(const Map &m, int start, int sign, int *ref, bool write) {
  int num[54], order[54], first[54], k = 1, at = 0; for (int i = 0; i < m.n / 4; i++) num[i] = -1;
  num[start / 4] = 0; order[0] = start / 4; first[0] = start % 4;
  for (int c = 0; c < k; c++) for (int j = 0; j < 4; j++) { int g = m.mate[4 * order[c] + ((first[c] + sign * j) & 3)], u = g / 4, e = g & 3;
    if (num[u] < 0) { num[u] = k; order[k] = u; first[k++] = (e - start) % 2 == 0 ? e : (e + sign) & 3; }
    int t = 4 * num[u] + ((sign * (e - first[num[u]])) & 3); if (write) ref[at++] = t; else if (t != ref[at]) return t < ref[at] ? -1 : 1; else at++; }
  return 0; }
struct Side { P a, b, c; bool small; };             // upper: a1, a2, b1; lower: a3, a4, b3
int main(int n, char **s) {
  int dmax = atoi(s[1]), list = n > 2 ? atoi(s[2]) : 0, kinds = n > 3 ? atoi(s[3]) : 0;
  for (d = 1; d <= dmax; d++) {
    P c{}, one{}; for (int i = 0; i < d; i++) c[i] = (i + 1) % d, one[i] = i;
    vector<P> below; { P p = one; do { if (rk(p) + rk(mul(inv(p), c)) == d - 1) below.push_back(p); } while (next_permutation(p.begin(), p.begin() + d)); }
    // four factors f1 f2 f3 f4 = c with ranks adding up to d - 1: chains 1 <= p1 <= p2 <= p3 <= c below the cycle
    vector<vector<int>> up(below.size());
    for (size_t i = 0; i < below.size(); i++) for (size_t j = 0; j < below.size(); j++) if (rk(below[i]) + rk(mul(inv(below[i]), below[j])) == rk(below[j])) up[i].push_back(j);
    vector<Side> upper, lower;
    for (size_t i = 0; i < below.size(); i++) for (int j : up[i]) for (int k : up[j]) {
      P f1 = below[i], f2 = mul(inv(f1), below[j]), f3 = mul(inv(below[j]), below[k]), f4 = mul(inv(below[k]), c);
      bool sm = max(max(longest(f1), longest(f2)), max(longest(f3), longest(f4))) <= 2;
      // upper faces: a1, a2, a1 b1^-1, b1 a2 c^-1.  c = (b1 a2 c^-1)^-1 b1 a2 = ... take c = (a1 b1^-1)^-1 (a1) (a2) (c^-1 b1 a2)^-1 : f1 f2 f3 f4
      P a1 = f2, a2 = f3, b1 = mul(f1, f2);           // b1 = (a1 b1^-1)^-1 a1 = f1 f2;  then c^-1 b1 a2 = f4^-1
      upper.push_back({a1, a2, b1, sm});
      // lower faces: a3, a4, c a3 b3^-1, b3 a4.  c = (c a3 b3^-1) (b3 a4) a4^-1 a3^-1 : f1 f2 f3 f4
      P a3 = inv(f4), a4 = inv(f3), b3 = mul(f2, f3);
      lower.push_back({a3, a4, b3, sm});
    }
    long rooted = 0, rooted6 = 0; 
    map<pair<P, P>, pair<long, long>> U, L;
    for (auto &x : upper) { auto &t = U[{mul(x.a, x.b), inv(x.c)}]; t.first++; t.second += x.small; }
    for (auto &x : lower) { auto &t = L[{mul(x.a, x.b), x.c}]; t.first++; t.second += x.small; }
    vector<pair<pair<P, P>, pair<long, long>>> UU(U.begin(), U.end()), LL(L.begin(), L.end());
    #pragma omp parallel for schedule(dynamic, 16) reduction(+ : rooted, rooted6)
    for (size_t i = 0; i < UU.size(); i++) for (auto &y : LL) if (cyc(mul(UU[i].first.second, y.first.second)) == 1 && cyc(mul(UU[i].first.first, y.first.first)) == 1)
      rooted += UU[i].second.first * y.second.first, rooted6 += UU[i].second.second * y.second.second;
    printf("d %d  crossings %d  sides %zu  different %zu %zu  rooted %ld  with triangles and hexagons only %ld\n", d, 6 * d, upper.size(), UU.size(), LL.size(), rooted, rooted6); fflush(stdout);
    // a kind is counted at the one marked edge from which it reads smallest. Control: the kinds, each as often as it has marked edges, give all again
    if (d <= kinds) { long own[2] = {0, 0}, back = 0, sym = 0;
      #pragma omp parallel for schedule(dynamic, 8) reduction(+ : own[:2], back, sym)
      for (size_t i = 0; i < upper.size(); i++) { const Side &x = upper[i]; P u = mul(x.a, x.b), v = inv(x.c); Map m; int ref[24 * 9]; for (auto &y : lower) if (cyc(mul(v, y.c)) == 1 && cyc(mul(u, mul(y.a, y.b))) == 1) {
        build(m, x.a, x.b, y.a, y.b, x.c, c, y.c, one); read_off(m, 0, 1, ref, true); int same = 0, r = 1; for (int h = 0; h < m.n && r >= 0; h += 2) { r = read_off(m, h, 1, ref, false); same += r == 0; }
        if (r < 0) continue;
        own[0]++; back += 12 * d / same; sym += same > 1; for (int h = 0; h < m.n && r >= 0; h++) for (int g : {1, -1}) if (h & 1 || g < 0) { r = read_off(m, h, g, ref, false); if (r < 0) break; }
        own[1] += r >= 0; } }
      printf("     kinds %ld (%ld with a symmetry), with mirror and inside out the same %ld; control: %ld marked edges, %s\n", own[0], sym, own[1], back, back == rooted ? "as it should be" : "WRONG"); fflush(stdout); }
    if (d <= list) for (auto &x : upper) for (auto &y : lower) if (cyc(mul(inv(x.c), y.c)) == 1 && cyc(mul(mul(x.a, x.b), mul(y.a, y.b))) == 1) {
      printf("  w %d", d); for (const P &p : {x.a, x.b, y.a, y.b, x.c, c, y.c}) { printf(" "); for (int i = 0; i < d; i++) printf("%d", p[i]); } printf("\n");
    }
  }
}
