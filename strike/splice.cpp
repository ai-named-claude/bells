// splice N [SEED] : builds the extent on N bells from the proof in README.md (N = 11, 12, 13 are practical) and checks it row by row. The check sees nothing but the changes: every row once, back to rounds, and any D changes in a row fit together.
// The rows lie in courses (same bells in each box: 3 or 4 bells in front, then m pairs). Each course is rung on its own: for each order of the front once round a Gray cycle through the 2^m orders of the pairs. A tree of splices makes one block of them.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <numeric>
#include <random>
#include <vector>
using namespace std;
typedef unsigned char B; static int n, l, m; static long courses;
struct Boxes { B f[4]; B p[8][2]; };                                       // front sorted, pairs sorted; p[1..m]
static long rankOf(const Boxes &b) { B rest[16]; int r = n; iota(rest, rest+n, 0); long x = 0; for (int j = 1; j <= m; j++) { int a = find(rest, rest+r, b.p[j][0])-rest, c = find(rest, rest+r, b.p[j][1])-rest; x = x*(r*(r-1)/2)+c*(c-1)/2+a; copy(rest+c+1, rest+r, rest+c); copy(rest+a+1, rest+r-1, rest+a); r -= 2; } return x; }
static Boxes unrank(long x) { int code[8]; for (int j = m; j >= 1; j--) { int r = n-2*(j-1), q = r*(r-1)/2; code[j] = x % q; x /= q; } Boxes b; B rest[16]; int r = n; iota(rest, rest+n, 0); for (int j = 1; j <= m; j++) { int c = 1; while (c*(c+1)/2 <= code[j]) c++; int a = code[j]-c*(c-1)/2; b.p[j][0] = rest[a]; b.p[j][1] = rest[c]; copy(rest+c+1, rest+r, rest+c); copy(rest+a+1, rest+r-1, rest+a); r -= 2; } copy(rest, rest+l, b.f); return b; }
// the exchange of type j: bell number u of box j (front for j = 0) with bell number v of box j+1
static Boxes exchange(Boxes b, int j, int u, int v) { B *x = j ? b.p[j] : b.f; swap(x[u], b.p[j+1][v]); sort(x, x+(j ? 2 : l)); sort(b.p[j+1], b.p[j+1]+2); return b; }
struct Edge { int to; signed char j, phase, state; };                      // state: which quarter (or half) of the Gray cycle: bit 0 = pair j turned round, bit 1 = pair j+1 turned round
static vector<Edge> edge; static vector<B> deg; static vector<int> root; static int find(int x) { while (root[x] != x) x = root[x] = root[root[x]]; return x; }
static vector<vector<B>> front; static vector<int> frontChange;            // the front's own round extent: order number i, and the change from i to i+1
static int phaseOf(const B *row) { for (size_t i = 0; i < front.size(); i++) { bool ok = true; for (int k = 0; k < l && ok; k++) { int less = 0; for (int q = 0; q < l; q++) less += row[q] < row[k]; ok = less == front[i][k]; } if (ok) return i; } abort(); }
static int order_[8][8];                                                    // order_[type][p]: which pair turns at bit p of the Gray code (the last one is the slowest)
static int stateAt(int type, int j, int u, int v) { return type ? (u == 0)+2*(v == 1) : 2*(v == 1); (void)j; }     // the bell stands last in its box, so the pair is turned round if it is the smaller; the other stands first: turned round if it is the larger
int main(int argc, char **argv) {
    if (argc < 2) return 1; n = atoi(argv[1]); l = n % 2 ? 3 : 4; m = (n-l)/2; int D = m >= 3 ? 1<<(m-3) : 0; if (!D || n > 13) { puts("9 to 13 bells"); return 1; } mt19937_64 rnd(argc > 2 ? atoi(argv[2]) : 1);
    courses = 1; for (int r = n; r > l; r -= 2) courses *= r*(r-1)/2; long rows = 1; for (int i = 2; i <= n; i++) rows *= i; printf("%d bells: %ld rows in %ld courses, wanted: any %d changes in a row fit together\n", n, rows, courses, D); fflush(stdout);
    { vector<B> x(l); iota(x.begin(), x.end(), 0); vector<int> w = l == 3 ? vector<int>{1, 2, 1, 2, 1, 2} : vector<int>{}; if (l == 4) for (int i = 0; i < 3; i++) for (int c : {5, 2, 5, 2, 5, 2, 5, 4}) w.push_back(c); for (int c : w) { front.push_back(x); frontChange.push_back(c); for (int i = 0; i < l-1; i++) if (c>>i & 1) swap(x[i], x[i+1]); } for (int i = 0; i < l; i++) if (x[i] != i) abort(); auto y = front; sort(y.begin(), y.end()); if (unique(y.begin(), y.end()) != y.end()) abort(); }
    for (int j = 0; j < m; j++) { int k = 0; for (int p = 1; p <= m; p++) if (p != j+1 && (p != j || j == 0)) order_[j][k++] = p; if (j) order_[j][k++] = j; order_[j][k++] = j+1; if (k != m) abort(); }
    // the tree: exchanges in random order, no course with more than four
    edge.assign(4*courses, Edge()); deg.assign(courses, 0); root.resize(courses); iota(root.begin(), root.end(), 0); long joined = 1; int most = 0;
    for (int pass = 0; joined < courses; pass++) { if (pass > 400) { puts("no tree found"); return 1; } for (long c = 0; c < courses && joined < courses; c++) { if (deg[c] >= 4) continue; int j = rnd() % m, u = rnd() % (j ? 2 : l), v = rnd() % 2; Boxes b = unrank(c); long d = rankOf(exchange(b, j, u, v)); if (deg[d] >= 4) continue; int x = find(c), y = find(d); if (x == y) continue; root[x] = y; joined++; 
        // the same exchange, seen from the other side
        Boxes e = unrank(d); B up = j ? b.p[j][u] : b.f[u], down = b.p[j+1][v]; const B *box = j ? e.p[j] : e.f; int u2 = 0; while (box[u2] != down) u2++; int v2 = e.p[j+1][0] == up ? 0 : 1;
        edge[4*c+deg[c]++] = {(int)d, (signed char)j, -1, (signed char)(stateAt(j, j, u, v)+(j ? 0 : 4*u))}; edge[4*d+deg[d]++] = {(int)c, (signed char)j, -1, (signed char)(stateAt(j, j, u2, v2)+(j ? 0 : 4*u2))}; } }
    for (B d : deg) most = max(most, (int)d);
    // each splice gets a phase, from the root outwards: at one course never the same phase twice, except for the two halves of type 0 with the same bell c
    { vector<int> queue = {0}, from(courses, -1); queue.reserve(courses); for (size_t q = 0; q < queue.size(); q++) { int c = queue[q]; Edge *e = &edge[4L*c]; vector<char> used(front.size(), 0); int given[4] = {-1, -1, -1, -1}; for (int i = 0; i < deg[c]; i++) if (e[i].phase >= 0) used[e[i].phase] = 1;
            for (int kind = 0; kind < 2; kind++) for (int i = 0; i < deg[c]; i++) if (e[i].phase < 0 && (kind == 1) == (e[i].j > 0)) { int ph = -1; if (kind == 0) { int u = e[i].state>>2; ph = given[u]; if (ph < 0) { for (size_t k = 0; k < front.size() && ph < 0; k++) if (!used[k] && front[k][l-1] == u) ph = k; given[u] = ph; } } else for (size_t k = 0; k < front.size() && ph < 0; k++) if (!used[k]) ph = k; if (ph < 0) { puts("no phase free"); return 1; } used[ph] = 1; e[i].phase = ph;
                int d = e[i].to, back = ph; if (kind == 0) { Boxes b = unrank(c), t = unrank(d); B now[4]; for (int k = 0; k < l; k++) now[k] = b.f[front[ph][k]]; for (int k = 0; k < l; k++) if (std::find(b.f, b.f+l, t.f[k]) == b.f+l) now[l-1] = t.f[k]; back = phaseOf(now); }
                int hits = 0; for (int k = 0; k < deg[d]; k++) if (edge[4L*d+k].to == c) edge[4L*d+k].phase = back, hits++; if (hits != 1) abort(); }
            for (int i = 0; i < deg[c]; i++) if (e[i].to != from[c]) from[e[i].to] = c, queue.push_back(e[i].to); } if ((long)queue.size() != courses) { puts("not a tree"); return 1; } }
    printf("%ld splices, at most %d at one course\n", joined-1, most); fflush(stdout);
    // the check: knows the changes only
    vector<uint64_t> seen(rows/64+1); B row[16]; iota(row, row+n, 0); long steps = 0; vector<int> last(D, 0); bool good = true; int near = 1<<30; long lastUse[16]; fill(lastUse, lastUse+16, -1); long firstUse[16]; fill(firstUse, firstUse+16, -1);
    auto check = [&](int c) { long r = 0; unsigned left = (1u<<n)-1; for (int i = 0; i < n; i++) { left &= ~(1u<<row[i]); r = r*(n-i)+__builtin_popcount(left & ((1u<<row[i])-1)); } if (seen[r>>6]>>(r&63) & 1) { good = false; return; } seen[r>>6] |= 1ull<<(r&63); if (!c || c & c<<1 || c>>(n-1)) good = false;
        for (int i = 0; i < n-1; i++) if (c>>i & 1) { for (int k : {i-1, i+1}) if (k >= 0 && k < n-1 && lastUse[k] >= 0) near = min<long>(near, steps-lastUse[k]); swap(row[i], row[i+1]); } for (int i = 0; i < n-1; i++) if (c>>i & 1) { lastUse[i] = steps; if (firstUse[i] < 0) firstUse[i] = steps; } steps++; };
    // the ringing: from a row to the next, along the Gray cycle of its phase, over the splices
    auto t0 = chrono::steady_clock::now(); int c = 0, ph = 0, t = 0, dir = 1; { Boxes b; for (int i = 0; i < l; i++) b.f[i] = i; for (int j = 1; j <= m; j++) b.p[j][0] = l+2*j-2, b.p[j][1] = l+2*j-1; c = rankOf(b); } int full = 1<<m; long crossed = 0;
    do { const Edge *e = &edge[4L*c]; int type = 1; const Edge *at[4] = {0, 0, 0, 0}; for (int i = 0; i < deg[c]; i++) if (e[i].phase == ph) { type = e[i].j; at[(e[i].state & 3)>>(type ? 0 : 1)] = &e[i]; } const int *ord = order_[type]; int part = type ? full/4 : full/2; bool jump = false;
        while (true) { if (dir > 0 ? t == full-1 : t == 0) break; int s = dir > 0 ? t : t-1, bit = __builtin_ctz(s+1), pair = ord[bit], change = 1<<(l+2*pair-2);                          // the pair that turns between s and s+1
            if (s % part == part/2-1) { int g = s^s>>1, which = type ? (g>>(m-2) & 1)+2*(g>>(m-1) & 1) : g>>(m-1) & 1; if (at[which]) { check(change | 1<<(type ? l+2*type-1 : l-1)); if (!good) break; crossed++; jump = true; const Edge *x = at[which]; int cameFrom = c; c = x->to; const Edge *y = 0; for (int i = 0; i < deg[c]; i++) if (edge[4L*c+i].to == cameFrom) y = &edge[4L*c+i]; ph = y->phase; int ty = y->j; const int *o = order_[ty]; int gray = 0; for (int p = 0; p < m; p++) if (row[l+2*o[p]-2] > row[l+2*o[p]-1]) gray |= 1<<p; t = 0; for (int z = gray; z; z >>= 1) t ^= z; dir = t % part == part/2 ? 1 : -1; if (dir < 0 && t % part != part/2-1) abort(); break; } }
            check(change); if (!good) break; t += dir; }
        if (!good) break; if (!jump) { int k = dir > 0 ? ph : (ph+(int)front.size()-1) % front.size(); int closing = 1; for (int i = 0; i < deg[c]; i++) if (e[i].phase == k) closing = e[i].j; check(frontChange[k] | 1<<(l+2*order_[closing][m-1]-2));                          // the change that closes the Gray cycle of phase k
             if (!good) break; ph = dir > 0 ? (ph+1) % front.size() : k; t = dir > 0 ? 0 : full-1; }
    } while (good && steps < rows);
    bool home = true; for (int i = 0; i < n; i++) home = home && row[i] == i; for (int i = 0; i < n-1; i++) for (int k : {i-1, i+1}) if (k >= 0 && k < n-1) near = min<long>(near, firstUse[k]+steps-lastUse[i]);
    printf("%ld rows, each once: %s; back to rounds: %s; two swaps with one place in common are at least %d changes apart, so any %d in a row fit; %ld splices crossed; %.0f s\n", steps, good && steps == rows ? "yes" : "NO", home ? "yes" : "NO", near, near, crossed, chrono::duration<double>(chrono::steady_clock::now()-t0).count()); return !(good && home && steps == rows && near >= D); }
