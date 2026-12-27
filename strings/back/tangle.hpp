// tangle.hpp : a string figure as a diagram: only its crossings and the loops on the fingers, no shapes.
//
// A crossing has four darts 0..3, counted against the clock; 0 and 2 belong to the strand below, 1 and 3 to the strand on top.
// mate[d] is the dart at the other end of the piece of string that leaves at d.
// A loop on a finger has two ends in front of the finger, near (n) and far (f). With two loops on a finger the upper one lies outside: from near to far n1 n0 f0 f1.
// Seen from above: hands left and right, near below, far on top.
#pragma once
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <string>
#include <vector>
#include <algorithm>
#include <stdexcept>
namespace sf {
constexpr int MAXC = 64, END0 = 4*MAXC, SLOTS = 40, ND = END0+SLOTS;
enum { E = 0, N = 1, W = 2, S = 3 };                                                   // directions on the paper
inline int slot(int h, int f, int lv, int side) { return END0+h*20+(f-1)*4+lv*2+side; }  // hand 0 left 1 right, finger 1..5, level, side 0 near 1 far
struct Full : std::runtime_error { Full() : std::runtime_error("too many crossings") {} };
struct Tangle {
  int16_t mate[ND]; uint64_t used = 0; int n = 0; int8_t cnt[2][6];
  Tangle() { std::fill(mate, mate+ND, int16_t(-1)); memset(cnt, 0, sizeof cnt); }
  void link(int a, int b) { mate[a] = b; mate[b] = a; }
  static int dart(int c, int dir, bool up) { return 4*c+(up ? dir : (dir+3)&3); }      // up: the strand that runs north and south lies on top
  int fresh() { if (~used == 0 || n >= MAXC-2) throw Full(); int c = __builtin_ctzll(~used); used |= 1ull << c; n++; return c; }
  void take_out(int c) { int a = mate[4*c], b = mate[4*c+2]; link(a, b); a = mate[4*c+1]; b = mate[4*c+3]; link(a, b); used &= ~(1ull << c); n--; }   // both strands go straight on
  // a new crossing on the string that runs from the dart `cur` towards the middle; `cur` moves on behind it
  int over(int h, int &cur, bool up) { int c = fresh(), m = mate[cur], a = dart(c, h ? E : W, up), b = dart(c, h ? W : E, up); link(cur, a); link(b, m); cur = b; return c; }

  // the strings that finger f meets on its way to the string (g, lv, side), in this order; the first may be its own
  int way(int h, int f, int g, int lv, int side, int *out) const {
    int k = 0; bool up = g > f; if (cnt[h][f]) out[k++] = slot(h, f, 0, up);
    for (int q = up ? f+1 : f-1; ; q += up ? 1 : -1) {
      const int c = cnt[h][q];
      const int o[4][2] = {{1, up ? 0 : 1}, {0, up ? 0 : 1}, {0, up ? 1 : 0}, {1, up ? 1 : 0}};
      for (auto &x : o) { if (x[0] >= c) continue; if (q == g && x[0] == lv && x[1] == side) return k; out[k++] = slot(h, q, x[0], x[1]); }
      if (q == g) return -1;
    }
  }
  // finger f fetches the string (g, lv, side); bit i of `rel`: over the i-th string on the way
  void take(int h, int f, int g, int lv, int side, unsigned rel) {
    int w[24], k = way(h, f, g, lv, side, w); if (k < 0) throw std::runtime_error("no such string"); const bool up = g > f; const int own = cnt[h][f];
    const int go = up ? N : S, back = up ? S : N, nn = slot(h, f, own, 0), nf = slot(h, f, own, 1); int cg = up ? nf : nn, ct = up ? nn : nf, i = 0;   // cg: the side that stays with g, ct: the side towards the middle
    if (own) { bool r = rel & 1; int cur = w[0], c = over(h, cur, true); link(cg, dart(c, go, true)); cg = dart(c, back, true); c = over(h, cur, r); link(cg, dart(c, back, r)); cg = dart(c, go, r);
      int o = slot(h, f, 0, !up); c = over(h, o, true); link(ct, dart(c, back, true)); ct = dart(c, go, true); c = over(h, cur, r); link(ct, dart(c, back, r)); ct = dart(c, go, r); i = 1; }
    for (; i < k; i++) { bool r = rel >> i & 1; int cur = w[i], c = over(h, cur, r); link(cg, dart(c, back, r)); cg = dart(c, go, r); c = over(h, cur, r); link(ct, dart(c, back, r)); ct = dart(c, go, r); }
    int e = slot(h, g, lv, side), m = mate[e]; link(cg, e); link(ct, m); cnt[h][f]++;
  }
  void drop(int h, int f) { for (int lv = 0; lv < cnt[h][f]; lv++) { int a = slot(h, f, lv, 0), b = slot(h, f, lv, 1), x = mate[a], y = mate[b]; if (x == b) throw std::runtime_error("nothing left"); link(x, y); mate[a] = mate[b] = -1; } cnt[h][f] = 0; }
  // the lower loop is lifted over the upper one
  void slip(int h, int f) {
    int un = slot(h, f, 1, 0), uf = slot(h, f, 1, 1), ln = slot(h, f, 0, 0), lf = slot(h, f, 0, 1), c = un, d = uf, c1 = over(h, c, true), c2 = over(h, c, false), c3 = over(h, d, true), c4 = over(h, d, false);
    int mn = mate[ln], mf = mate[lf]; if (mn == lf) throw std::runtime_error("nothing left");
    link(mn, dart(c2, N, false)); link(dart(c2, S, false), dart(c1, S, true)); link(dart(c1, N, true), dart(c3, S, true)); link(dart(c3, N, true), dart(c4, N, false)); link(dart(c4, S, false), mf);
    int a = mate[un], b = mate[uf]; mate[un] = mate[uf] = -1; if (a == uf) link(ln, lf); else { link(ln, a); link(lf, b); } cnt[h][f] = 1;
  }

  /* ---- one hand reaches over to the other ---- */
  // the ends against the clock: right hand from near to far, then the left hand from far to near
  static int ring(int i) { static const int R[4] = {2, 0, 1, 3}, L[4] = {3, 1, 0, 2}; return i < 20 ? END0+20+i/4*4+R[i%4] : END0+(4-(i-20)/4)*4+L[i%4]; }
  static int rank(int e) { static int T[SLOTS]; static bool ok = [] { for (int i = 0; i < SLOTS; i++) T[ring(i)-END0] = i; return true; }(); (void)ok; return T[e-END0]; }
  int after(int i) const { do i = (i+1)%SLOTS; while (mate[ring(i)] < 0); return ring(i); }
  int turn(int d) const { int m = mate[d]; return m < END0 ? (m & ~3)|((m+3)&3) : after(rank(m)); }                         // the next piece of string along the space to the left of d
  void space(int d, std::vector<int> &out) const { int x = d; do { out.push_back(x); x = turn(x); } while (x != d); }          // all pieces around it
  // finger f of hand h goes over everything (or under everything) to the piece of string that begins at the dart d, arrives from the space to the left of it and comes back with it
  void cross(int h, int f, int d, bool up) {
    const int own = cnt[h][f]; if (own > 1 || (own && !up)) throw std::runtime_error("no way"); if (d < 0 || d >= ND || mate[d] < 0) throw std::runtime_error("no such string");
    std::vector<int> face(ND, -1); int nf = 0; for (int x = 0; x < ND; x++) if (mate[x] >= 0 && face[x] < 0 && (x >= END0 || used >> (x >> 2) & 1)) { std::vector<int> o; space(x, o); for (int y : o) face[y] = nf; nf++; }
    const int n0 = slot(h, f, 0, 0), f0 = slot(h, f, 0, 1), A = own ? face[h ? f0 : n0] : face[after(rank(slot(h, f, 0, 0)))], B = face[d];
    std::vector<int> from(nf, -2), q{A}; from[A] = -1; for (size_t i = 0; i < q.size() && from[B] == -2; i++) for (int x = 0; x < ND; x++) if (face[x] == q[i] && x != d && x != mate[d] && from[face[mate[x]]] == -2) { from[face[mate[x]]] = x; q.push_back(face[mate[x]]); }
    if (from[B] == -2) throw std::runtime_error("no way"); std::vector<int> path; for (int y = B; from[y] >= 0; y = face[from[y]]) path.push_back(from[y]); std::reverse(path.begin(), path.end());
    int l = slot(h, f, own, !h), r = slot(h, f, own, h), ml = -1, mr = -1;                                                  // left and right as the finger sees it on its way
    // through a piece from x (on the right) to its mate (on the left)
    auto put = [&](int x, bool U, int &a, int *b) { int m = mate[x], c = fresh(), rt = 4*c+(U ? 0 : 3), fw = 4*c+(U ? 1 : 0), lt = 4*c+(U ? 2 : 1), bk = 4*c+(U ? 3 : 2); link(x, rt); link(a, bk); a = fw; if (!b) { link(lt, m); return lt; } int e = fresh(), rt2 = 4*e+(U ? 0 : 3), fw2 = 4*e+(U ? 1 : 0), lt2 = 4*e+(U ? 2 : 1), bk2 = 4*e+(U ? 3 : 2); link(lt, rt2); link(lt2, m); link(*b, bk2); *b = fw2; return lt2; };
    std::vector<std::pair<int, int>> moved; if (own) { const int le = h ? n0 : f0, re = h ? f0 : n0, m1 = mate[le], m2 = mate[re]; if (m1 == re) throw std::runtime_error("nothing left"); 
      ml = put(le, true, l, nullptr); (void)m1; moved.push_back({le, ml});                                                    // the left strand comes from outside over the own string: that one runs from the finger, on its right, to the left
      mr = m2; { int c = fresh(); link(mr, 4*c); link(4*c+2, re); link(r, 4*c+3); r = 4*c+1; moved.push_back({re, 4*c}); } }
    for (int x : path) { for (auto &w : moved) if (x == w.first) x = w.second; put(x, up, r, &l); }
    int t = d; for (auto &w : moved) if (t == w.first) t = w.second; int m = mate[t]; link(r, t); link(l, m); cnt[h][f]++;
  }
  // half a turn of the upper loop of a finger: its two strings cross; up: the near string of the finger lies on top
  void twist(int h, int f, bool up) { const int v = cnt[h][f]-1; if (v) throw std::runtime_error("only a single loop"); const int nn = slot(h, f, 0, 0), nf = slot(h, f, 0, 1), a = mate[nn], b = mate[nf]; if (a == nf) return; int c = fresh(), k = h ? (up ? 1 : 0) : (up ? 1 : 0);
    if (h) { link(nn, 4*c+k); link(nf, 4*c+k+1); link(4*c+k+2, b); link(4*c+((k+3)&3), a); }                                  // right: near finger, far finger, far away, near away, against the clock
    else { link(nn, 4*c+k); link(4*c+k+1, a); link(4*c+k+2, b); link(nf, 4*c+((k+3)&3)); } }                                   // left: near finger, near away, far away, far finger
  // the lower loop comes off, the upper one stays (the other hand has taken it over)
  void lower(int h, int f) { if (cnt[h][f] != 2) throw std::runtime_error("needs two loops"); int a = slot(h, f, 0, 0), b = slot(h, f, 0, 1), c = slot(h, f, 1, 0), d = slot(h, f, 1, 1), x = mate[a], y = mate[b]; if (x == b) throw std::runtime_error("nothing left"); link(x, y); x = mate[c]; y = mate[d]; mate[c] = mate[d] = -1; if (x == d) link(a, b); else { link(a, x); link(b, y); } cnt[h][f] = 1; }
  // the loop held by one finger of each hand, or by two (first position); cross: the two strings between the hands cross once, 1: the one from the left near end lies on top, 2: the other
  static Tangle hold(int f, int g = 0, int cross = 0) { Tangle t; for (int h = 0; h < 2; h++) { t.cnt[h][f] = 1; if (g) t.cnt[h][g] = 1; } auto s = [](int h, int f, int side) { return slot(h, f, 0, side); };
    if (cross && g) { int c = t.fresh(), e[4] = {s(0, g, 1), s(0, f, 0), s(1, f, 0), s(1, g, 1)}; for (int i = 0; i < 4; i++) t.link(e[(i+(cross == 2 ? 3 : 0))&3], 4*c+i); for (int h = 0; h < 2; h++) t.link(s(h, f, 1), s(h, g, 0)); return t; }
    t.link(s(0, f, 0), s(1, f, 0)); if (!g) { t.link(s(0, f, 1), s(1, f, 1)); return t; } t.link(s(0, g, 1), s(1, g, 1)); for (int h = 0; h < 2; h++) t.link(s(h, f, 1), s(h, g, 0)); return t; }

  /* ---- making it simpler ---- */
  bool easy() {                                                                         // Reidemeister 1 and 2, as long as there is something to do
    bool any = false;
    for (bool more = true; more;) { more = false;
      for (uint64_t u = used; u; u &= u-1) { int c = __builtin_ctzll(u); if (!(used >> c & 1)) continue;
        for (int i = 0; i < 4; i++) { int d = 4*c+i, e = mate[d]; if (e >= END0) continue; int b = e >> 2, j = e & 3;
          if (b == c) { if (j == ((i+1)&3) || j == ((i+3)&3)) { take_out(c); more = any = true; break; } continue; }
          if ((i&1) == (j&1) && mate[4*b+((j+1)&3)] == 4*c+((i+3)&3)) { take_out(c); take_out(b); more = any = true; break; } } } }
    return any;
  }
  // Reidemeister 3 at the triangle that begins with dart d; false if there is none or it is locked
  bool third(int d) {
    int a = d >> 2, i = d & 3, e = mate[d]; if (e >= END0) return false; int b = e >> 2, j = e & 3; if (b == a) return false;
    int e2 = mate[4*b+((j+1)&3)]; if (e2 >= END0) return false; int c = e2 >> 2, k = e2 & 3; if (c == a || c == b) return false;
    int e3 = mate[4*c+((k+1)&3)]; if (e3 != 4*a+((i+3)&3)) return false; int l = (i+3)&3;
    bool X = (i&1) == (j&1), Y = ((j+1)&1) == (k&1), Z = ((k+1)&1) == (l&1); if (!X && !Y && !Z) return false;
    auto D = [](int c, int k) { return 4*c+(k&3); };
    const int s[3][4] = {{D(a, i), D(b, j), D(a, i+2), D(b, j+2)}, {D(b, j+1), D(c, k), D(b, j+3), D(c, k+2)}, {D(c, k+1), D(a, l), D(c, k+3), D(a, l+2)}};
    int from[6], to[6], m[6]; for (int q = 0; q < 3; q++) { from[2*q] = s[q][2]; to[2*q] = s[q][1]; from[2*q+1] = s[q][3]; to[2*q+1] = s[q][0]; }
    for (int q = 0; q < 6; q++) { m[q] = mate[from[q]]; for (int r = 0; r < 6; r++) if (m[q] == from[r]) { m[q] = to[r]; break; } }
    for (int q = 0; q < 6; q++) link(to[q], m[q]); for (int q = 0; q < 3; q++) link(s[q][2], s[q][3]); return true;
  }
  void simplify(int deep = 1) {
    easy(); if (!deep) return;
    for (bool more = true; more && n > 2;) { more = false; std::vector<Tangle> L; 
      for (uint64_t u = used; u && !more; u &= u-1) { int c = __builtin_ctzll(u); for (int i = 0; i < 4; i++) { Tangle t = *this; if (!t.third(4*c+i)) continue; if (t.easy()) { *this = t; more = true; break; } if (deep > 1) L.push_back(t); } }
      if (more || deep < 2) continue;
      for (auto &q : L) { for (uint64_t u = q.used; u && !more; u &= u-1) { int c = __builtin_ctzll(u); for (int i = 0; i < 4; i++) { Tangle t = q; if (!t.third(4*c+i)) continue; if (t.easy()) { *this = t; more = true; break; } } } if (more) break; } }
  }

  static Tangle openingA() {
    Tangle t; for (int h = 0; h < 2; h++) for (int f : {1, 2, 5}) t.cnt[h][f] = 1; auto s = [](int h, int f, int side) { return slot(h, f, 0, side); };
    t.link(s(0, 1, 0), s(1, 1, 0)); t.link(s(0, 5, 1), s(1, 5, 1)); int c1 = t.fresh(), c2 = t.fresh();
    // left thumb far - right index near (on top), left index near - right thumb far; darts 0..3 of c1: left up, left down, right down, right up
    t.link(s(0, 2, 0), 4*c1); t.link(s(0, 1, 1), 4*c1+1); t.link(s(1, 1, 1), 4*c1+2); t.link(s(1, 2, 0), 4*c1+3);
    // left little near - right index far (on top), left index far - right little near; darts of c2: right up, left up, left down, right down
    t.link(s(1, 5, 0), 4*c2); t.link(s(0, 5, 0), 4*c2+1); t.link(s(0, 2, 1), 4*c2+2); t.link(s(1, 2, 1), 4*c2+3); return t;
  }
};

/* ---- a number for every figure that doesn't depend on how it is drawn ----
   Every piece of string between two passages below others gets a colour; below a strand of colour b the colour a becomes t a + (1-t) b or the reverse of this. Which colours can the ends in front of the fingers have?
   That is a linear space, and it stays the same when the string is moved without opening it. Its echelon form modulo a prime is the key. */
constexpr uint64_t P = 2147483647ull, T0 = 1234567891ull;
inline uint64_t mulp(uint64_t a, uint64_t b) { return a*b%P; }
inline uint64_t powp(uint64_t a, uint64_t e) { uint64_t r = 1; while (e) { if (e & 1) r = mulp(r, a); a = mulp(a, a); e >>= 1; } return r; }
inline uint64_t mix(uint64_t h, uint64_t x) { h ^= x+0x9e3779b97f4a7c15ull+(h << 6)+(h >> 2); h *= 0xff51afd7ed558ccdull; return h ^ (h >> 33); }
struct Pass { int kind, id, sign; };                                                      // kind 0: below at crossing id, 1: above, 2: arrives at the end `id` and goes on from the end `sign`
struct Keys { uint64_t named, plain; bool whole; };                                         // named: with the fingers' names; plain: only their order; whole: one string
inline Keys colours(const std::vector<Pass> &g, int nc) {
  // g begins right after an end
  int L = 0; for (auto &p : g) L += p.kind == 2; std::vector<int> ends; for (auto &p : g) if (p.kind == 2) { ends.push_back(p.id); ends.push_back(p.sign); } std::sort(ends.begin(), ends.end());
  const int B = ends.size(); auto col = [&](int e) { return int(std::lower_bound(ends.begin(), ends.end(), e)-ends.begin()); };
  static thread_local std::vector<int> arcOver, in, out, sg; arcOver.assign(MAXC*4, -1); in.assign(MAXC*4, -1); out.assign(MAXC*4, -1); sg.assign(MAXC*4, 0);
  int I = 0; std::vector<std::pair<int, int>> same; // boundary columns are numbered 1000+
  int first = 1000+col(g.back().sign), cur = first; 
  // give names: walk; an arc that ends at an end gets the name of that end
  const int G = g.size(); std::vector<int> name; name.reserve(G); // arc after passage i-1
  { int i = 0; while (i < G) { int j = i; std::vector<int> unders; while (g[j].kind != 2) { if (g[j].kind == 0) unders.push_back(j); j++; } int last = 1000+col(g[j].id);
      if (unders.empty()) { same.push_back({cur, last}); }
      size_t u = 0; for (int q = i; q < j; q++) { if (g[q].kind == 1) arcOver[g[q].id] = cur; else { int nx = u+1 == unders.size() ? last : I++; in[g[q].id] = cur; out[g[q].id] = nx; sg[g[q].id] = g[q].sign; cur = nx; u++; } }
      cur = 1000+col(g[j].sign); i = j+1; } }
  const int C = I+B; std::vector<std::vector<uint32_t>> M; auto id = [&](int a) { return a >= 1000 ? I+a-1000 : a; };
  auto add = [&](std::vector<uint32_t> &r, int a, uint64_t x) { r[id(a)] = (r[id(a)]+x)%P; };
  for (int c = 0; c < MAXC*4; c++) if (in[c] >= 0) { std::vector<uint32_t> r(C, 0); int a = in[c], z = out[c]; if (sg[c] < 0) std::swap(a, z); add(r, z, P-1); add(r, a, T0); add(r, arcOver[c], (1+P-T0)%P); M.push_back(r); }
  for (auto &s : same) { std::vector<uint32_t> r(C, 0); add(r, s.first, 1); add(r, s.second, P-1); M.push_back(r); }
  int row = 0; const int R = M.size(); int bstart = -1;
  for (int c = 0; c < C && row < R; c++) { if (c == I) bstart = row; int p = row; while (p < R && !M[p][c]) p++; if (p == R) continue; std::swap(M[p], M[row]); uint64_t v = powp(M[row][c], P-2); if (v != 1) for (int k = c; k < C; k++) M[row][k] = mulp(M[row][k], v);
    for (int q = c < I ? row+1 : bstart; q < R; q++) if (q != row && M[q][c]) { uint64_t f = P-M[q][c]; for (int k = c; k < C; k++) if (M[row][k]) M[q][k] = (M[q][k]+f*M[row][k])%P; } row++; }
  if (bstart < 0) bstart = row;
  uint64_t h = mix(77, B); for (int i = 0, last = -1; i < B; i += 2) { int f = (ends[i]-END0)/4; h = mix(h, f == last ? 2 : 1); last = f; }   // which loops share a finger
  for (int q = bstart; q < row; q++) for (int c = I; c < C; c++) h = mix(h, M[q][c]);
  uint64_t h2 = h; for (int e : ends) h2 = mix(h2, e); return {h2, h, true};
}
inline Keys keys(const Tangle &t) {
  int s0 = END0; while (s0 < ND && t.mate[s0] < 0) s0++; std::vector<Pass> g; int d = s0, guard = 0, ov[MAXC], un[MAXC];
  // first walk: directions at the crossings; second: signs
  std::vector<int> walk; do { int m = t.mate[d]; if (m >= END0) { walk.push_back(m); d = END0+((m-END0)^1); } else { walk.push_back(m); if (m & 1) ov[m >> 2] = m & 3; else un[m >> 2] = m & 3; d = (m & ~3)|((m+2)&3); } } while (d != s0 && ++guard < 1000);
  int ends = 0; for (int m : walk) { if (m >= END0) { g.push_back({2, m, END0+((m-END0)^1)}); ends++; } else { int c = m >> 2; int s = (ov[c] == 1) == (un[c] == 0) ? -1 : 1; g.push_back({m & 1, c, s}); } }
  int all = 0; for (int e = END0; e < ND; e++) all += t.mate[e] >= 0; Keys k = colours(g, t.n); k.whole = 2*ends == all && int(walk.size()) == ends+2*t.n; return k;
}
}
