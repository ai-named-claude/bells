// swaps.cpp : like agree.cpp, but two loops on a finger may have changed places in the slow model (when the string is pulled tight, the upper loop can slide down round the outside of the lower one; on a real finger it stays where it is).
// Reads lines "recipe so far TAB gauss line"; says for every whole recipe how far the two models agree, and after which movement on which finger the loops had changed places.
#include "bracket.hpp"
#include <iostream>
#include <map>
#include <set>
using namespace sf;
// the names of the two loops of a finger are exchanged: the string stays as it is, but the new upper one, which lies inside, is drawn outside, over the other
static void exchange(Tangle &t, int h, int f) {
  for (int side = 0; side < 2; side++) { int in = slot(h, f, 0, side), out = slot(h, f, 1, side), a = t.mate[in], b = t.mate[out], c = t.fresh();      // a: where the inner string goes, b: the outer one
    // seen from the finger the strings leave side by side; the new outer slot carries a, the new inner one b; they cross once, a on top
    // against the clock round the crossing: outer slot, inner slot, then the string next to the outer one, and so on; which way round depends on the hand and the side
    bool turn = (h == 0) != (side == 0);                                                                                    // left near and right far: outer, inner, a, b
    int k[4] = {4*c+1, 4*c+2, 4*c+3, 4*c}; if (!turn) std::swap(k[1], k[3]); if (a == out) { a = -1; b = -1; } t.link(out, k[0]); t.link(in, k[1]); if (a < 0) t.link(k[2], k[3]); else { t.link(k[2], a); t.link(k[3], b); } }
}
int main() {
  std::string l; std::map<std::string, Tangle> G; std::vector<std::string> R; std::set<std::string> inner;
  while (std::getline(std::cin, l)) { auto tab = l.find('\t'); if (tab == std::string::npos) continue; std::string r = l.substr(0, tab); try { G[r] = fromLine(l.substr(tab+1)); } catch (std::exception &) { continue; } R.push_back(r); auto c = r.rfind(';'); if (c != std::string::npos) inner.insert(r.substr(0, c)); }
  std::map<std::string, int> tally; for (auto &r : R) { if (r == "-" || inner.count(r)) continue; auto M = cut(r); Tangle t = Tangle::openingA(); size_t good = 0; std::string pre, how; 
    try { for (auto &m : M) { std::string x = m; movement(t, x); pre += (pre.empty() ? "" : ";")+m; if (!G.count(pre)) break; const Keys q = keys(G[pre]); if (keys(t).named == q.named) { good++; continue; }
        bool ok = false; for (int s = 1; s < 1024 && !ok; s++) { bool can = true; for (int b = 0; b < 10; b++) if (s >> b & 1 && t.cnt[b/5][b%5+1] != 2) can = false; if (!can) continue; Tangle u = t; for (int b = 0; b < 10; b++) if (s >> b & 1) exchange(u, b/5, b%5+1); if (keys(u).named == q.named) { ok = true; how += " after "+std::to_string(good+1)+":"; for (int b = 0; b < 10; b++) if (s >> b & 1) how += std::string(" ")+(b/5 ? "R" : "L")+char('1'+b%5); } }
        if (!ok) break; good++; } } catch (std::exception &e) { how += std::string(" error ")+e.what(); }
    printf("%zu/%zu\t%s\t%s\n", good, M.size(), r.c_str(), how.c_str()); }
}
