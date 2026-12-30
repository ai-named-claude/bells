// turn.cpp : labyrinths on an n x n board counted by quarter turns: a square scores if it and the three squares to which it is turned all agree. The board is folded into a quarter like a cone.
//   turn N LOSS THREADS r1 c1 r2 c2     (as fold path; score n*n - loss)     with LIST=1 in the environment: prints them, the moves from the start
//                 By Claude, an AI, 30 December 2026. CC0.
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <vector>
#include <thread>
#include <atomic>
using namespace std;
typedef uint64_t u64; const int MAXS = 60, WORDS = 5;           // crossings: 4 per column, 4 to the right of the last square, 4 per row over the fold
struct Key { u64 a[WORDS]; bool operator==(const Key &o) const { return !memcmp(a, o.a, sizeof a); } };
static u64 mix(u64 x) { x ^= x >> 31; x *= 0x9E3779B97F4A7C15ull; x ^= x >> 29; x *= 0xBF58476D1CE4E5B9ull; return x ^ x >> 32; }
static u64 hashk(const Key &k) { u64 h = 77; for (u64 x : k.a) h = mix(h ^ x) + 0x1234567; return h; }
struct Item { Key k; u64 n; };
struct Table { vector<Item> t; size_t used = 0; Table() : t(256) { for (auto &x : t) x.n = 0; }
  void add(const Key &k, u64 n) { if (used * 10 > t.size() * 7) { vector<Item> o(t.size() * 2); for (auto &x : o) x.n = 0; o.swap(t); used = 0; for (auto &x : o) if (x.n) add(x.k, x.n); } size_t i = (hashk(k) >> 8) & (t.size() - 1); while (t[i].n && !(t[i].k == k)) i = (i + 1) & (t.size() - 1); if (!t[i].n) { t[i].k = k; used++; } t[i].n += n; } };
enum { U = 1, D = 2, L = 4, R = 8 }; int N, W, LOSS, TH, term[4][64];
struct State { uint8_t s[MAXS]; int extra; };                   // slot 4j+k below column j; 4W+k right of the last square; 4(W+1+i)+k over the fold, from the end of row i in layer k to the foot of column i in layer k+1
static int slots() { return 4 * (2 * W + 1); }
static Key pack(const State &x) { Key k; memset(&k, 0, sizeof k); for (int i = 0; i < slots(); i++) k.a[i / 12] |= (u64)x.s[i] << (5 * (i % 12)); k.a[0] |= (u64)(x.extra / 4) << 60; k.a[1] |= (u64)(x.extra / 4 >> 4) << 60; return k; }
static State unpack(const Key &k) { State x; memset(&x, 0, sizeof x); for (int i = 0; i < slots(); i++) x.s[i] = k.a[i / 12] >> (5 * (i % 12)) & 31; x.extra = 4 * ((int)(k.a[0] >> 60) | (int)(k.a[1] >> 60) << 4); return x; }
static int known(const State &x, int i, int j, int k, bool left) { int v = 0; if (i > 0 && x.s[4 * j + k]) v |= U; if (left && j > 0 && x.s[4 * W + k]) v |= L; if (i == W - 1 && j < W - 1 && x.s[4 * (W + 1 + j) + (k + 3) % 4]) v |= D; return v; }
static int ahead(const State &x, int i, int j) { int sum = 0, t0 = i * W + j; for (int t = t0 + 1; t < W * W; t++) { int r = t / W, c = t % W; bool bad = term[0][t] || term[1][t] || term[2][t] || term[3][t], next = t == t0 + 1;
    if (!bad && t <= t0 + W) { int v[4]; for (int k = 0; k < 4; k++) { v[k] = known(x, r, c, k, next); if (r == W - 1 && !(c < W - 1 && c <= i)) v[k] &= ~D; } for (int k = 1; k < 4; k++) bad |= v[k] != v[0]; } sum += 4 * bad; } return sum; }
template <class F> static void expand(const State &x, int i, int j, F emit) {
  int t = i * W + j; bool last = t == W * W - 1, foot = i == W - 1, edge = j == W - 1; int opt[4][4], no[4], c[4], q[4]; const int UP[4] = {U, L, D, R};
  for (int k = 0; k < 4; k++) { int in = known(x, i, j, k, true); no[k] = 0; int fixed = U | L | (foot && !edge ? D : 0);     // these sides are decided already
    if (term[k][t]) { int o = UP[k]; if ((o & fixed) == in) opt[k][no[k]++] = o; } else for (int o = 3; o < 13; o++) if (__builtin_popcount(o) == 2 && (o & fixed) == in) opt[k][no[k]++] = o; if (!no[k]) return; }
  for (c[0] = 0; c[0] < no[0]; c[0]++) for (c[1] = 0; c[1] < no[1]; c[1]++) for (c[2] = 0; c[2] < no[2]; c[2]++) for (c[3] = 0; c[3] < no[3]; c[3]++) {
    for (int k = 0; k < 4; k++) q[k] = opt[k][c[k]]; bool ok = true; if (last) for (int k = 0; k < 4; k++) ok &= !(q[k] & R) == !(q[(k + 1) % 4] & D); if (!ok) continue;
    State y = x; bool same = true; for (int k = 0; k < 4; k++) same &= !term[k][t] && q[k] == q[0]; y.extra += same ? 0 : 4; if (y.extra > LOSS) continue;
    int up[40]; for (int a = 0; a < 40; a++) up[a] = a; auto find = [&](int a) { while (up[a] != a) a = up[a]; return a; }; int rings = 0; auto join = [&](int a, int b) { a = find(a); b = find(b); if (a == b) rings++; else up[a] = b; };
    for (int k = 0; k < 4; k++) { if (q[k] & U) join(32 + k, x.s[4 * j + k]); if (q[k] & L) join(32 + k, x.s[4 * W + k]); if (foot && !edge && q[k] & D) join(32 + k, x.s[4 * (W + 1 + j) + (k + 3) % 4]); if (last && q[k] & R) join(32 + k, 32 + (k + 1) % 4); }
    if (rings) continue; if (last) { emit(y, true, q); continue; }
    for (int k = 0; k < 4; k++) { y.s[4 * j + k] = !foot && q[k] & D ? 32 + k : 0; y.s[4 * W + k] = !edge && q[k] & R ? 32 + k : 0; if (edge) y.s[4 * (W + 1 + i) + k] = q[k] & R ? 32 + k : 0; if (foot && !edge) y.s[4 * (W + 1 + j) + (k + 3) % 4] = 0; }
    int name[40]; memset(name, 0, sizeof name); int nn = 0; for (int a = 0; a < slots(); a++) if (y.s[a]) { int r = find(y.s[a]); if (!name[r]) { name[r] = ++nn; if (nn > 31) { puts("too many pieces"); exit(1); } } y.s[a] = name[r]; }
    bool closed = false; for (int k = 0; k < 4; k++) closed |= !name[find(32 + k)]; if (closed || y.extra + ahead(y, i, j) > LOSS) continue; emit(y, false, q);
  }
}
#include <string>
#include <unordered_map>
static void list() {                                            // forwards all states, backwards the good ones, then every way through
  auto hh = [](const Key &k) { return (size_t)hashk(k); }; typedef unordered_map<Key, char, decltype(hh)> Map; vector<Map> at(W * W + 1, Map(16, hh)); State z; memset(&z, 0, sizeof z); at[0][pack(z)] = 0;
  for (int t = 0; t + 1 < W * W; t++) for (auto &x : at[t]) expand(unpack(x.first), t / W, t % W, [&](const State &y, bool, const int *) { at[t + 1].emplace(pack(y), 0); });
  for (int t = W * W - 1; t >= 0; t--) for (auto &x : at[t]) expand(unpack(x.first), t / W, t % W, [&](const State &y, bool end, const int *) { if (end || at[t + 1][pack(y)]) x.second = 1; });
  static int T[20][20]; auto rot = [](int t, int k) { while (k--) t = (t & 1) << 3 | (t & 8) >> 2 | (t & 2) << 1 | (t & 4) >> 2; return t; };
  auto walk = [&](auto &self, const State &x, int t) -> void { expand(x, t / W, t % W, [&](const State &y, bool end, const int *q) { if (!end && !at[t + 1][pack(y)]) return; int p = t / W, r = t % W; int was[4]; memcpy(was, q, sizeof was); for (int k = 0; k < 4; k++) { T[p][r] = rot(was[k], k) | term[k][t] << 4; int a = r, b = N - 1 - p; p = a; r = b; } if (!end) return self(self, y, t + 1);
      string o; int i = 0, j = 0, from = -1; const int DR[4] = {-1, 1, 0, 0}, DC[4] = {0, 0, -1, 1}, OP[4] = {1, 0, 3, 2}; for (int a = 0; a < N; a++) for (int b = 0; b < N; b++) if (T[a][b] >> 4 == 1) { i = a; j = b; } for (int n = 1; n < N * N; n++) { int d = 0; while (!(T[i][j] >> d & 1) || d == from) d++; o += "udlr"[d]; i += DR[d]; j += DC[d]; from = OP[d]; } puts(o.c_str()); }); }; walk(walk, z, 0); }
int main(int c, char **a) {
  N = atoi(a[1]); LOSS = atoi(a[2]); TH = atoi(a[3]); W = N / 2; if (N % 2 || slots() > MAXS) { puts("even, at most 14"); return 1; }
  for (int e = 0; e < 2; e++) { int r = atoi(a[4 + 2 * e]) - 1, s = atoi(a[5 + 2 * e]) - 1; bool done = false; for (int i = 0; i < W; i++) for (int j = 0; j < W; j++) for (int k = 0, p = i, q = j; k < 4; k++) { if (p == r && q == s) { term[k][i * W + j] = e + 1; done = true; } int np = q, nq = N - 1 - p; p = np; q = nq; } if (!done) return 1; }
  if (getenv("LIST")) { list(); return 0; }
  const int SH = 128; vector<Table> now(SH); State z; memset(&z, 0, sizeof z); now[0].add(pack(z), 1); vector<vector<u64>> fin(TH, vector<u64>(1024, 0));
  for (int t = 0; t < W * W; t++) { vector<vector<Table>> out(TH); atomic<int> next(0); vector<thread> ts;
    for (int h = 0; h < TH; h++) ts.emplace_back([&, h] { out[h].resize(SH); int s; while ((s = next++) < SH) { for (auto &it : now[s].t) if (it.n) { u64 n = it.n; expand(unpack(it.k), t / W, t % W, [&](const State &y, bool end, const int *) { if (end) fin[h][y.extra] += n; else { Key k = pack(y); out[h][hashk(k) >> 57].add(k, n); } }); } vector<Item>().swap(now[s].t); } });
    for (auto &x : ts) x.join(); ts.clear(); vector<Table> nn(SH); next = 0;
    for (int h = 0; h < TH; h++) ts.emplace_back([&] { int s; while ((s = next++) < SH) for (int g = 0; g < TH; g++) { for (auto &it : out[g][s].t) if (it.n) nn[s].add(it.k, it.n); vector<Item>().swap(out[g][s].t); } });
    for (auto &x : ts) x.join(); now.swap(nn); size_t all = 0; for (auto &x : now) all += x.used; fprintf(stderr, "orbit %d of %d: %zu states\n", t + 1, W * W, all); }
  for (int e = 0; e < 1024; e++) { u64 s = 0; for (auto &f : fin) s += f[e]; if (s) printf("score %d: %llu\n", N * N - e, (unsigned long long)s); }
}
