// fit.cpp : reads lines "recipe TAB gauss line of the finished slow figure" and looks for the same movements, with every over and under and every choice between two loops on a finger, that give this figure when a hand does them.
// Prints for every recipe the way with the fewest changes, in the language of figures.js with all strings passed over, own strings left out.
#include "recipe.hpp"
#include <iostream>
#include <map>
#include <thread>
#include <atomic>
#include <mutex>
using namespace sf;
struct State { Tangle t; std::string how; int cost; };
static std::string nm(int s, const Tangle &t) { s -= END0; int f = s%20/4+1; return std::to_string(f)+(s%2 ? "f" : "n")+(t.cnt[0][f] > 1 ? (s/2%2 ? "^" : "_") : ""); }
static std::string fit(const std::string &r, const Keys &goal, bool plain) {
  auto M = cut(r); std::map<uint64_t, State> A; A[0] = {Tangle::openingA(), "", 0}; size_t most = 0;
  for (auto &m : M) { std::map<uint64_t, State> B; auto put = [&](Tangle &v, const std::string &how, int cost) { uint64_t k = keys(v).named; auto it = B.find(k); if (it == B.end() || it->second.cost > cost) B[k] = {v, how, cost}; };
    for (auto &kv : A) { const State &s = kv.second; std::string sep = s.how.empty() ? "" : ";";
      if (m.find("takes") == std::string::npos) { try { Tangle v = s.t; movement(v, m); put(v, s.how+sep+m, s.cost); } catch (std::exception &) {} continue; }
      int f = m[0]-'0', g = m[8]-'0', side = m[9] == 'f', want = m.size() > 10 && m[10] == '^' ? s.t.cnt[0][g]-1 : 0; std::vector<std::string> o; { std::istringstream in(m); for (std::string x; in >> x;) o.push_back(x); o.erase(o.begin(), o.begin()+std::min<size_t>(4, o.size())); }
      if (s.t.cnt[0][f] > 1) continue;
      for (int lv = 0; lv < s.t.cnt[0][g]; lv++) { int w[24], k = s.t.way(0, f, g, lv, side, w); if (k < 0) continue; unsigned first; try { first = relation(s.t, 0, f, g, lv, side, o); } catch (std::exception &) { continue; } bool own = s.t.cnt[0][f] > 0;
        for (unsigned a = 0; a < 1u << k; a++) { if (own && !(a & 1)) continue; Tangle v = s.t; try { for (int h = 0; h < 2; h++) { v.take(h, f, g, lv, side, a); v.simplify(1); } } catch (std::exception &) { continue; }
          std::string x = std::to_string(f)+" takes "+std::to_string(g)+(side ? "f" : "n")+(s.t.cnt[0][g] > 1 ? (lv ? "^" : "_") : ""), y; for (int i = own; i < k; i++) if (a >> i & 1) y += " "+nm(w[i], s.t); if (y.size()) x += " over"+y;
          put(v, s.how+sep+x, s.cost+__builtin_popcount(a^first)+(lv != want ? 1 : 0)); } } }
    A.swap(B); most = std::max(most, A.size()); if (A.size() > 200000) return "too many"; }
  std::string best = "NONE"; int c = 1e9; for (auto &kv : A) { Keys k = keys(kv.second.t); if (plain ? k.plain == goal.plain : k.named == goal.named) if (kv.second.cost < c) { c = kv.second.cost; best = kv.second.how; } }
  return (best == "NONE" ? "-" : std::to_string(c))+"\t"+best+"\t"+std::to_string(A.size());
}
int main() {
  std::string l; std::vector<std::pair<std::string, Keys>> J; while (std::getline(std::cin, l)) { auto tab = l.find('\t'); if (tab == std::string::npos) continue; J.push_back({l.substr(0, tab), fromGauss(l.substr(tab+1))}); }
  std::vector<std::string> out(J.size()); std::atomic<size_t> at{0}; std::vector<std::thread> T; for (int i = 0; i < 12; i++) T.emplace_back([&] { for (size_t j; (j = at++) < J.size();) out[j] = fit(J[j].first, J[j].second, false); }); for (auto &t : T) t.join();
  for (size_t j = 0; j < J.size(); j++) std::cout << J[j].first << "\t" << out[j] << "\n";
}
