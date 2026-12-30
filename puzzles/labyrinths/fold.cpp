// fold.cpp : counts labyrinths (one path through all squares) and loops on an m x n board by how symmetrical they are. By Claude, an AI, 30 December 2026. CC0.
//   fold path M N LOSS THREADS r1 c1 r2 c2     paths from square (r1,c1) to (r2,c2), rows from the top, from 1; both squares are left through the square above them, as in Bosch, Fries, Puligandla, Ressler 2013.
//                                              Counts them by score = squares that agree with their mirror image left-right plus those that agree top-bottom, down to 2MN - LOSS.
//   fold best N LOSS THREADS r1 c1 r2 c2      N x N: walks through all paths down to 2NN - LOSS one by one and adds the squares that agree with their three quarter turns (at most NN - 28, see turn.cpp)
//   fold list M N LOSS THREADS r1 c1 r2 c2     prints them, one a line: the moves from the start, u d l r
//   fold loop M N 0 THREADS                    loops with both mirror symmetries, by the number of bends
// The board is folded twice, so that four squares that are mirror images lie on each other: an orbit. Orbits are added row by row from the outside in. A state says which paths cross the border of
// the part that is done, and which of these crossings are ends of the same piece. Everything is counted, nothing is drawn by chance.
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <vector>
#include <map>
#include <thread>
#include <atomic>
#include <string>
using namespace std;
typedef uint64_t u64; typedef unsigned __int128 u128;
const int MAXS = 36;                                            // crossings at most: 4 * (N/2 + 1)
struct Key { u64 a[3]; bool operator==(const Key &o) const { return a[0] == o.a[0] && a[1] == o.a[1] && a[2] == o.a[2]; } };
static u64 mix(u64 x) { x ^= x >> 31; x *= 0x9E3779B97F4A7C15ull; x ^= x >> 29; x *= 0xBF58476D1CE4E5B9ull; return x ^ x >> 32; }
static u64 hashk(const Key &k) { return mix(k.a[0] ^ mix(k.a[1] ^ mix(k.a[2] + 0x1234567))); }
struct Item { Key k; u64 n; };
struct Table { vector<Item> t; size_t used = 0; Table() : t(1024) { for (auto &x : t) x.n = 0; }
  void add(const Key &k, u64 n) { if (used * 10 > t.size() * 7) grow(); size_t i = (hashk(k) >> 8) & (t.size() - 1); while (t[i].n && !(t[i].k == k)) i = (i + 1) & (t.size() - 1);
    if (!t[i].n) { t[i].k = k; used++; } u64 s = t[i].n + n; if (s < n) { puts("overflow"); exit(1); } t[i].n = s; }
  void grow() { vector<Item> o(t.size() * 2); for (auto &x : o) x.n = 0; o.swap(t); used = 0; for (auto &x : o) if (x.n) add(x.k, x.n); } };
int M, N, H, W, LOSS, TH; bool loops; int term[4][64];          // term[layer][i*W+j]: 1 or 2 if a path ends there
// layers: 0 top left, 1 top right, 2 bottom right, 3 bottom left; neighbours in this circle are mirror images. Directions seen in the folded board: U and L outwards, D and R towards the middle
enum { U = 1, D = 2, L = 4, R = 8 };
struct State { uint8_t s[MAXS]; int extra; };                   // s: 0 no crossing, else the number of its piece. extra: loss so far (paths) or bends (loops)
static int slots() { return 4 * (W + 1); }                      // slot 4*j+k: below column j in layer k; slot 4*W+k: to the right of the last square in layer k
static Key pack(const State &x) { Key k = {{0, 0, 0}}; for (int i = 0; i < slots(); i++) k.a[i / 12] |= (u64)x.s[i] << (5 * (i % 12)); k.a[0] |= (u64)(x.extra & 15) << 60; k.a[1] |= (u64)(x.extra >> 4 & 15) << 60; return k; }
static State unpack(const Key &k) { State x; memset(&x, 0, sizeof x); for (int i = 0; i < slots(); i++) x.s[i] = k.a[i / 12] >> (5 * (i % 12)) & 31; x.extra = (int)(k.a[0] >> 60) | (int)(k.a[1] >> 60) << 4; return x; }
static int circle(int a, int b, int c, int d) { return (a != b) + (b != c) + (c != d) + (d != a); }
// what is certainly still to be lost after orbit (i, j) has been done
static int ahead(const State &x, int i, int j) {
  int sum = 0; for (int t = i * W + j + 1; t < H * W; t++) { int r = t / W, c = t % W, v[4], least = 0; for (int k = 0; k < 4; k++) if (term[k][t]) least = 4; bool known = t <= i * W + j + W;
    if (known) { for (int k = 0; k < 4; k++) { v[k] = (r > 0 && x.s[4 * c + k]) ? 1 : 0; if (t == i * W + j + 1 && c > 0 && x.s[4 * W + k]) v[k] |= 2; } int m = 2 * circle(v[0], v[1], v[2], v[3]); if (m > least) least = m; }
    sum += least; } return sum; }

template <class F> static void expand(const State &x, int i, int j, F emit) {
  int t = i * W + j; bool last = t == H * W - 1; int opt[4][2], no[4]; const int S = slots();
  for (int k = 0; k < 4; k++) { bool u = i > 0 && x.s[4 * j + k], l = j > 0 && x.s[4 * W + k]; no[k] = 0; int in = (u ? U : 0) | (l ? L : 0);
    if (term[k][t]) { int out = k == 2 || k == 3 ? D : U; if (out == D) { if (in) return; opt[k][no[k]++] = D; } else { if (in != U) return; opt[k][no[k]++] = U; } }     // left through the square above: towards the middle in the lower half
    else if (u && l) opt[k][no[k]++] = in; else if (in) { opt[k][no[k]++] = in | D; opt[k][no[k]++] = in | R; } else opt[k][no[k]++] = D | R; }
  int c[4], tile[4];
  for (c[0] = 0; c[0] < no[0]; c[0]++) for (c[1] = 0; c[1] < no[1]; c[1]++) for (c[2] = 0; c[2] < no[2]; c[2]++) for (c[3] = 0; c[3] < no[3]; c[3]++) {
    for (int k = 0; k < 4; k++) tile[k] = opt[k][c[k]];
    if (j == W - 1 && (!(tile[0] & R) != !(tile[1] & R) || !(tile[2] & R) != !(tile[3] & R))) continue;                             // over the middle line both sides must agree
    if (i == H - 1 && (!(tile[0] & D) != !(tile[3] & D) || !(tile[1] & D) != !(tile[2] & D))) continue;
    int q[4]; for (int k = 0; k < 4; k++) q[k] = tile[k] | term[k][t] << 4; State y = x; int lost = 2 * circle(q[0], q[1], q[2], q[3]);
    if (loops) { if (lost) continue; int st = tile[0] == (U | D) || tile[0] == (L | R); y.extra += 1 - st; } else { y.extra += lost; if (y.extra > LOSS) continue; }
    int up[40]; for (int a = 0; a < 40; a++) up[a] = a; auto find = [&](int a) { while (up[a] != a) a = up[a]; return a; }; int rings = 0; auto join = [&](int a, int b) { a = find(a); b = find(b); if (a == b) rings++; else up[a] = b; };
    for (int k = 0; k < 4; k++) { if (tile[k] & U) join(32 + k, x.s[4 * j + k]); if (tile[k] & L) join(32 + k, x.s[4 * W + k]); }
    if (j == W - 1) { if (tile[0] & R) join(32, 33); if (tile[2] & R) join(34, 35); }
    if (i == H - 1) { if (tile[0] & D) join(32, 35); if (tile[1] & D) join(33, 34); }
    if (last) { if (!loops) { if (!rings) emit(y, true, tile); continue; }                                                                // the only piece without a ring runs from end to end; with a ring there is another piece
      if (rings != 1) continue; bool one = true; int r0 = find(32); for (int k = 1; k < 4; k++) one &= find(32 + k) == r0; if (one) emit(y, true, tile); continue; }
    if (rings) continue;
    for (int k = 0; k < 4; k++) { y.s[4 * j + k] = (tile[k] & D) && i < H - 1 ? 32 + k : 0; y.s[4 * W + k] = (tile[k] & R) && j < W - 1 ? 32 + k : 0; }
    int name[40]; memset(name, 0, sizeof name); int nn = 0; for (int a = 0; a < S; a++) if (y.s[a]) { int r = find(y.s[a]); if (!name[r]) { name[r] = ++nn; if (nn > 31) { puts("too many pieces"); exit(1); } } y.s[a] = name[r]; }
    bool closed = false; for (int k = 0; k < 4; k++) if (!name[find(32 + k)]) closed = true; if (closed) continue;                 // a piece without crossings before the end
    if (!loops && y.extra + ahead(y, i, j) > LOSS) continue;
    emit(y, false, tile);
  }
}
// ---- one by one: the tables of all steps are kept, and only states from which an end can be reached are entered
struct Set { vector<Key> t; vector<char> f; void make(size_t n) { size_t z = 1024; while (z < n * 2) z *= 2; t.resize(z); f.assign(z, 0); } bool has(const Key &k) const { size_t i = (hashk(k) >> 8) & (t.size() - 1); while (f[i]) { if (t[i] == k) return true; i = (i + 1) & (t.size() - 1); } return false; }
  void put(const Key &k) { size_t i = (hashk(k) >> 8) & (t.size() - 1); while (f[i]) i = (i + 1) & (t.size() - 1); f[i] = 1; t[i] = k; } };
vector<Set> good; bool print;
static int turned(int t) { return (t & 1) << 3 | (t & 8) >> 2 | (t & 2) << 1 | (t & 4) >> 2; }
struct Out { u64 h[1024] = {}; string text; };
static void finish(const State &y, int (*q)[64], Out &o) { // q[k][t]: folded tiles
  static thread_local int T[40][40]; auto real = [](int t, int k) { if (k == 2 || k == 3) t = (t & 12) | (t & 1) << 1 | (t & 2) >> 1; if (k == 1 || k == 2) t = (t & 3) | (t & 4) << 1 | (t & 8) >> 1; return t; };
  for (int k = 0; k < 4; k++) for (int t = 0; t < H * W; t++) { int i = t / W, j = t % W; T[k == 2 || k == 3 ? M - 1 - i : i][k == 1 || k == 2 ? N - 1 - j : j] = real(q[k][t], k) | term[k][t] << 4; }
  if (print) { int r = 0, c = 0; for (int i = 0; i < M; i++) for (int j = 0; j < N; j++) if (T[i][j] >> 4 == 1) { r = i; c = j; } int from = -1; const int DR[4] = {-1, 1, 0, 0}, DC[4] = {0, 0, -1, 1}, OP[4] = {1, 0, 3, 2};
    for (int n = 1; n < M * N; n++) { int d = 0; while (!(T[r][c] >> d & 1) || d == from) d++; o.text += "udlr"[d]; r += DR[d]; c += DC[d]; from = OP[d]; } o.text += '\n'; }
  int s = 2 * M * N - y.extra; if (!print) for (int i = 0; i < H; i++) for (int j = 0; j < W; j++) { int a = T[i][j], b = T[j][N - 1 - i], e = T[N - 1 - i][N - 1 - j], f = T[N - 1 - j][i]; if (a < 16 && b == turned(a) && e == turned(b) && f == turned(e)) s += 4; } o.h[s]++; }
static void walk(const State &x, int t, int (*q)[64], Out &o) { expand(x, t / W, t % W, [&](const State &y, bool end, const int *tile) { if (!end && !good[t + 1].has(pack(y))) return; for (int k = 0; k < 4; k++) q[k][t] = tile[k]; if (end) finish(y, q, o); else walk(y, t + 1, q, o); }); }
static void onebyone() {
  vector<vector<Key>> all(H * W); State z; memset(&z, 0, sizeof z); all[0].push_back(pack(z)); good.resize(H * W + 1);
  auto split = [&](size_t n, auto f) { atomic<size_t> next(0); vector<thread> ts; for (int h = 0; h < TH; h++) ts.emplace_back([&, h] { size_t s; while ((s = next.fetch_add(4096)) < n) f(h, s, min(n, s + 4096)); }); for (auto &x : ts) x.join(); };
  const int SH = 128; for (int t = 0; t + 1 < H * W; t++) { vector<vector<Table>> out(TH, vector<Table>(SH)); split(all[t].size(), [&](int h, size_t a, size_t b) { for (; a < b; a++) expand(unpack(all[t][a]), t / W, t % W, [&](const State &y, bool, const int *) { Key k = pack(y); out[h][hashk(k) >> 57].add(k, 1); }); });
    for (int s = 0; s < SH; s++) { Table u; for (int h = 0; h < TH; h++) { for (auto &i : out[h][s].t) if (i.n) u.add(i.k, 1); vector<Item>().swap(out[h][s].t); } for (auto &i : u.t) if (i.n) all[t + 1].push_back(i.k); } }
  for (int t = H * W - 1; t >= 0; t--) { vector<char> ok(all[t].size(), 0); split(all[t].size(), [&](int, size_t a, size_t b) { for (; a < b; a++) expand(unpack(all[t][a]), t / W, t % W, [&](const State &y, bool end, const int *) { if (end || good[t + 1].has(pack(y))) ok[a] = 1; }); });
    size_t n = 0; for (char x : ok) n += x; good[t].make(n + 1); for (size_t i = 0; i < ok.size(); i++) if (ok[i]) good[t].put(all[t][i]); vector<Key>().swap(all[t]); fprintf(stderr, "step %d: %zu good states\n", t, n); }
  // the first steps make the pieces of work
  struct Job { State x; int q[4][64]; }; vector<Job> jobs(1); memset(&jobs[0], 0, sizeof(Job)); int t = 0; for (; t < H * W - 1 && jobs.size() < 20000; t++) { vector<Job> m; for (auto &w : jobs) expand(w.x, t / W, t % W, [&](const State &y, bool, const int *tile) { if (!good[t + 1].has(pack(y))) return; Job v = w; v.x = y; for (int k = 0; k < 4; k++) v.q[k][t] = tile[k]; m.push_back(v); }); jobs.swap(m); }
  vector<Out> o(TH); atomic<size_t> next(0); vector<thread> ts; for (int h = 0; h < TH; h++) ts.emplace_back([&, h] { size_t s; while ((s = next++) < jobs.size()) walk(jobs[s].x, t, jobs[s].q, o[h]); }); for (auto &x : ts) x.join();
  for (int e = 1023; e >= 0; e--) { u64 s = 0; for (auto &x : o) s += x.h[e]; if (s && !print) printf("score %d: %llu\n", e, (unsigned long long)s); } if (print) for (auto &x : o) fputs(x.text.c_str(), stdout);
}
int main(int c, char **a) {
  string what = a[1]; loops = what == "loop"; print = what == "list"; vector<char *> v(a, a + c); if (what == "best") v.insert(v.begin() + 2, a[2]); a = v.data(); M = atoi(a[2]); N = atoi(a[3]); LOSS = atoi(a[4]); TH = atoi(a[5]); H = M / 2; W = N / 2; if (M % 2 || N % 2 || slots() > MAXS || H * W > 64) { puts("even sides, at most 16 wide"); return 1; }
  if (!loops) for (int e = 0; e < 2; e++) { int r = atoi(a[6 + 2 * e]) - 1, s = atoi(a[7 + 2 * e]) - 1; int k = r < H ? (s < W ? 0 : 1) : (s < W ? 3 : 2); term[k][(r < H ? r : M - 1 - r) * W + (s < W ? s : N - 1 - s)] = e + 1; }
  if (print || what == "best") { onebyone(); return 0; }
  const int SH = 128; vector<Table> now(SH); State z; memset(&z, 0, sizeof z); now[0].add(pack(z), 1); vector<vector<u64>> fin(TH, vector<u64>(1024, 0));
  for (int t = 0; t < H * W; t++) {
    vector<vector<Table>> out(TH); atomic<int> next(0); vector<thread> ts; int i = t / W, j = t % W;
    for (int h = 0; h < TH; h++) ts.emplace_back([&, h] { out[h].resize(SH); int s; while ((s = next++) < SH) { for (auto &it : now[s].t) if (it.n) { u64 n = it.n; expand(unpack(it.k), i, j, [&](const State &y, bool end, const int *) { if (end) { u64 &f = fin[h][y.extra]; if (f + n < f) { puts("overflow"); exit(1); } f += n; } else { Key k = pack(y); out[h][hashk(k) >> 57].add(k, n); } }); } vector<Item>().swap(now[s].t); } });
    for (auto &x : ts) x.join(); ts.clear(); vector<Table> nn(SH); next = 0;
    for (int h = 0; h < TH; h++) ts.emplace_back([&] { int s; while ((s = next++) < SH) for (int g = 0; g < TH; g++) { for (auto &it : out[g][s].t) if (it.n) nn[s].add(it.k, it.n); vector<Item>().swap(out[g][s].t); } });
    for (auto &x : ts) x.join(); now.swap(nn); size_t all = 0; for (auto &x : now) all += x.used; fprintf(stderr, "orbit %d of %d: %zu states\n", t + 1, H * W, all);
  }
  for (int e = 0; e < 1024; e++) { u64 s = 0; for (auto &f : fin) s += f[e]; if (s) printf(loops ? "bends %d: %llu\n" : "score %d: %llu\n", loops ? 4 * e : 2 * M * N - e, (unsigned long long)s); }
}
