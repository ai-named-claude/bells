// bracket.hpp : the Kauffman bracket of a figure held by its fingers, as one number: a value modulo 2^61-1 at one place A for every way in which the ends can be joined without crossing, each times a random number of this way, added up; made free of twists by the writhe. Python's bracket.py does the same with the values apart.
// It takes much longer than the key of tangle.hpp and sees more: mirror images, for example. Different numbers prove two figures different.
#pragma once
#include "recipe.hpp"
#include <array>
#include <unordered_map>
namespace sf {
constexpr uint64_t M61 = (1ull << 61)-1;
inline uint64_t mul61(uint64_t a, uint64_t b) { unsigned __int128 x = (unsigned __int128)a*b; uint64_t r = uint64_t(x & M61)+uint64_t(x >> 61); return r >= M61 ? r-M61 : r; }
inline uint64_t add61(uint64_t a, uint64_t b) { uint64_t r = a+b; return r >= M61 ? r-M61 : r; }
inline uint64_t pow61(uint64_t a, uint64_t e) { uint64_t r = 1; while (e) { if (e & 1) r = mul61(r, a); a = mul61(a, a); e >>= 1; } return r; }
struct Way { std::array<uint8_t, 56> p; uint64_t v; };
// a table of ways, used again and again
struct Ways { std::vector<Way> w; std::vector<int32_t> h; int m = 0; Ways() : h(256, -1) {}
  void clear(int points) { w.clear(); std::fill(h.begin(), h.end(), -1); m = points; }
  static uint64_t hash(const uint8_t *p, int m) { uint64_t x = 14695981039346656037ull; for (int i = 0; i < m; i += 8) { uint64_t y; memcpy(&y, p+i, 8); x = mix(x, y); } return x; }
  void add(const Way &a) { if (2*w.size() > h.size()) { h.assign(4*h.size(), -1); for (size_t i = 0; i < w.size(); i++) { size_t k = hash(w[i].p.data(), m) & (h.size()-1); while (h[k] >= 0) k = (k+1) & (h.size()-1); h[k] = i; } }
    size_t k = hash(a.p.data(), m) & (h.size()-1); while (h[k] >= 0) { Way &b = w[h[k]]; if (!memcmp(b.p.data(), a.p.data(), m)) { b.v = add61(b.v, a.v); return; } k = (k+1) & (h.size()-1); } h[k] = w.size(); w.push_back(a); } };
// named: the ends carry the fingers' names, otherwise only their order counts
inline uint64_t bracket(const Tangle &t, bool named = true) {
  static const uint64_t A = 1234567890123456789ull % M61, B = pow61(A, M61-2), LOOP = M61-add61(mul61(A, A), mul61(B, B));
  static thread_local Ways S, T; std::vector<int> pts; std::vector<int> place(ND, -1); S.clear(0); Way z; z.p.fill(0); z.v = 1;
  for (int e = END0; e < ND; e++) if (t.mate[e] > e) { int a = pts.size(); pts.push_back(e); pts.push_back(t.mate[e]); z.p[a] = a+1; z.p[a+1] = a; } S.m = pts.size(); S.add(z);
  uint64_t todo = t.used; for (size_t i = 0; i < pts.size(); i++) place[pts[i]] = i;
  while (todo) {
    int best = -1, bc = 99; for (uint64_t u = todo; u; u &= u-1) { int c = __builtin_ctzll(u), s = 0; for (int i = 0; i < 4; i++) { int m = t.mate[4*c+i]; s += m < END0 && (place[m] >= 0 || m >> 2 == c) ? -1 : 1; } if (s < bc) { bc = s; best = c; } }
    const int c = best, m = pts.size(); todo &= ~(1ull << c); int link[4]; std::vector<int> np; std::vector<int> old(m+4, -1);              // link: old point, or -1 new, or -2-j the dart j of the same crossing
    if (m > 50) throw Full();
    for (int i = 0; i < 4; i++) { int q = t.mate[4*c+i]; link[i] = q >= END0 ? -1 : q >> 2 == c ? -2-(q & 3) : place[q] >= 0 ? place[q] : -1; }
    std::vector<char> gone(m+4, 0); for (int i = 0; i < 4; i++) if (link[i] != -1) { gone[m+i] = 1; if (link[i] >= 0) gone[link[i]] = 1; }
    for (int i = 0; i < m+4; i++) if (!gone[i]) { old[i] = np.size(); int q = i < m ? pts[i] : t.mate[4*c+i-m] >= END0 ? int(t.mate[4*c+i-m]) : 4*c+i-m; np.push_back(q); }
    T.clear(np.size());
    for (auto &s : S.w) for (int k = 0; k < 2; k++) { uint8_t p[60]; memcpy(p, s.p.data(), m); uint64_t v = mul61(s.v, k ? B : A);
      // A: the regions that the upper strand sweeps when it turns against the clock become one
      if (!k) { p[m] = m+1; p[m+1] = m; p[m+2] = m+3; p[m+3] = m+2; } else { p[m+1] = m+2; p[m+2] = m+1; p[m+3] = m; p[m] = m+3; }
      for (int i = 0; i < 4; i++) { int q; if (link[i] >= 0) q = link[i]; else if (link[i] <= -2 && -2-link[i] > i) q = m-2-link[i]; else continue; int a = p[m+i], b = p[q]; if (a == q) v = mul61(v, LOOP); else { p[a] = b; p[b] = a; } }
      Way w; w.p.fill(0); w.v = v; for (int i = 0; i < m+4; i++) if (old[i] >= 0) w.p[old[i]] = old[p[i]]; T.add(w); }
    for (int x : pts) place[x] = -1; pts = np; for (size_t i = 0; i < pts.size(); i++) place[pts[i]] = i; std::swap(S, T);
  }
  // the writhe of the whole string, closed round the fingers
  int s0 = END0; while (s0 < ND && t.mate[s0] < 0) s0++; int d = s0, ov[MAXC], un[MAXC], wr = 0, guard = 0; do { int m = t.mate[d]; if (m >= END0) d = END0+((m-END0)^1); else { (m & 1 ? ov : un)[m >> 2] = m & 3; d = (m & ~3)|((m+2)&3); } } while (d != s0 && ++guard < 1000);
  for (uint64_t u = t.used; u; u &= u-1) { int c = __builtin_ctzll(u); wr += (ov[c] == 1) == (un[c] == 0) ? -1 : 1; }
  const uint64_t f = M61-mul61(mul61(A, A), A), g = M61-mul61(mul61(B, B), B); uint64_t tw = pow61(wr > 0 ? g : f, std::abs(wr)), r = 0;
  std::vector<int> nm(pts.size()); { std::vector<int> q(pts); std::sort(q.begin(), q.end()); for (size_t i = 0; i < pts.size(); i++) nm[i] = named ? pts[i] : int(std::lower_bound(q.begin(), q.end(), pts[i])-q.begin()); }
  std::vector<int> inv(pts.size()); std::vector<int> ord(pts.size()); for (size_t i = 0; i < pts.size(); i++) ord[i] = i; std::sort(ord.begin(), ord.end(), [&](int a, int b) { return nm[a] < nm[b]; });
  for (auto &s : S.w) { if (!s.v) continue; uint64_t h = 99; for (int i : ord) h = mix(h, nm[i]*1000+nm[s.p[i]]); r = add61(r, mul61(s.v, h % M61)); }
  return mul61(r, tw);
}
// the diagram of a line of gauss.js or trace.py
inline Tangle fromLine(const std::string &s) {
  std::istringstream in(s); Tangle t; std::unordered_map<int, int> id, seen; std::vector<std::array<int, 2>> g;                  // arrives at a dart, leaves at a dart
  for (std::string x; in >> x;) { if (x[0] == 'e') { int a = atoi(x.c_str()+1), b = atoi(x.c_str()+x.find('>')+1), i = std::min(a, b)-END0; if (i < 0 || i+1 >= SLOTS || t.mate[a] == 0) throw std::runtime_error("a loop too many"); t.mate[a] = 0; g.push_back({a, b}); t.cnt[i/20][i%20/4+1]++; continue; }
    int k = atoi(x.c_str()+1); seen[k] |= x[0] == 'u' ? 1 : 2; if (!id.count(k)) { if (id.size() >= size_t(MAXC-2)) throw Full(); int c = t.fresh(); id[k] = c; } int c = 4*id[k]; if (x[0] == 'u') g.push_back({c, c+2}); else if (x.back() == '-') g.push_back({c+1, c+3}); else g.push_back({c+3, c+1}); }
  for (auto &[k, w] : seen) if (w != 3) throw std::runtime_error("a crossing without its second pass"); for (size_t i = 0; i < g.size(); i++) t.link(g[i][1], g[(i+1)%g.size()][0]); return t;
}
}
