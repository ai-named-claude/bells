// recipe.hpp : movements in the language of figures.js ("1 takes 5f_ over 2n 2f", "slip 1", "drop 2"), done by both hands on a Tangle.
#pragma once
#include "tangle.hpp"
#include <sstream>
namespace sf {
inline unsigned relation(const Tangle &t, int h, int f, int g, int lv, int side, const std::vector<std::string> &over) {
  int w[24], k = t.way(h, f, g, lv, side, w); if (k < 0) throw std::runtime_error("no such string"); unsigned r = 0;
  for (int i = 0; i < k; i++) { int s = w[i]-END0-20*h, q = s/4+1, l = s/2%2, sd = s%2; bool own = q == f, o = own; for (auto &x : over) if (x[0]-'0' == q && x[1] == (sd ? 'f' : 'n') && (x.size() < 3 || x[2] == (l ? '^' : '_'))) o = true; if (own) for (auto &x : over) if (x == "under-own") o = false; if (o) r |= 1u << i; }
  return r;
}
inline void movement(Tangle &t, const std::string &line, int deep = 1) {
  std::istringstream in(line); std::vector<std::string> w; for (std::string x; in >> x;) w.push_back(x);
  if (w[0] == "hold") { t = Tangle::hold(w[1][0]-'0', w.size() > 2 ? w[2][0]-'0' : 0, w.size() > 3 ? w[3][0]-'0' : 0); return; }                 // "hold 1 5": the loop on thumbs and little fingers; "hold 1 5 1" or "hold 1 5 2": with the two long strings crossed
  if (w[0] == "cross") { t.cross(w[1][0] == 'R', w[1][1]-'0', stoi(w[2]), w[3] == "over"); t.simplify(deep); return; }     // "cross R2 256 over": see Tangle::cross
  const int only = w[0][0] == 'L' ? 0 : w[0][0] == 'R' ? 1 : -1; if (only >= 0) w[0] = w[0].substr(1);   // "L2 takes 5n": one hand alone
  for (int h = 0; h < 2; h++) { if (only >= 0 && h != only) continue;
    if (w[0] == "drop") t.drop(h, w[1][0]-'0'); else if (w[0] == "lower") t.lower(h, w[1][0]-'0'); else if (w[0] == "twist") t.twist(h, w[1][0]-'0', w[2] == "near"); else if (w[0] == "slip") { if (t.cnt[h][w[1][0]-'0'] != 2) throw std::runtime_error("slip needs two loops"); t.slip(h, w[1][0]-'0'); }
    else { int f = w[0][0]-'0', g = w[2][0]-'0', side = w[2][1] == 'f', lv = w[2].size() > 2 && w[2][2] == '^' ? t.cnt[h][g]-1 : 0; if (t.cnt[h][f] > 1) throw std::runtime_error("a third loop"); std::vector<std::string> o(w.begin()+std::min<size_t>(4, w.size()), w.end()); t.take(h, f, g, lv, side, relation(t, h, f, g, lv, side, o)); }
    t.simplify(deep); }
}
inline std::vector<std::string> cut(const std::string &s, char c = ';') { std::vector<std::string> r; std::string x; std::istringstream in(s); while (std::getline(in, x, c)) r.push_back(x); return r; }
inline Keys fromGauss(const std::string &s) { std::istringstream in(s); std::vector<Pass> g; int nc = 0; for (std::string x; in >> x;) { if (x[0] == 'e') { int a = atoi(x.c_str()+1), b = atoi(x.c_str()+x.find('>')+1); g.push_back({2, a, b}); } else { int id = atoi(x.c_str()+1); nc = std::max(nc, id+1); g.push_back({x[0] == 'o', id, x.back() == '+' ? 1 : -1}); } }
  // begin right after the lowest near end is reached from outside, that is: the walk starts at the lowest end
  int L = g.size(), best = 1<<30, at = -1; for (int i = 0; i < L; i++) if (g[i].kind == 2) best = std::min(best, std::min(g[i].id, g[i].sign)); for (int i = 0; i < L; i++) if (g[i].kind == 2 && (g[i].id == best || g[i].sign == best)) at = i;
  std::vector<Pass> r; if (g[at].sign == best) for (int i = 1; i <= L; i++) r.push_back(g[(at+i)%L]); else for (int i = 1; i <= L; i++) { Pass q = g[((at-i)%L+L)%L]; if (q.kind == 2) std::swap(q.id, q.sign); r.push_back(q); }
  return colours(r, nc); }
}
