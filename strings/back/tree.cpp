/* tree.cpp : all figures that both hands can make from Opening A with a few movements, doing the same.
     tree TARGETS TAKES [fingers=1235] [switches=9] [threads=12] [cross=40] [hits=4] [after="1 takes 2n;drop 2"] [double=1: a finished figure may have two loops on a finger]
   TARGETS: lines "name TAB gauss line" (gauss.js) or "name TAB #hexkey". A figure is found when its key without the fingers' names agrees.
   A figure counts by how many times a finger takes a string; between two takes any finger may let its loops go ("drop") or lift the lower of two over the upper ("slip"). These two never disturb each other on different fingers, so their order doesn't matter.
   Over and under: a finger always passes over its own strings; on the others every choice with at most `switches` changes between over and under is tried. All states with fewer takes than TAKES are kept; those of the last take are only compared with the targets. */
#include "recipe.hpp"
#include <algorithm>
#include <atomic>
#include <chrono>
#include <fstream>
#include <iostream>
#include <mutex>
#include <thread>
#include <unordered_map>
using namespace sf;
struct Node { uint32_t parent, move, rest; };                       // move: f | g<<3 | lv<<6 | side<<7 | over<<8 ; rest: two bits for every finger, 0 leave, 1 slip, 2 drop (done after the take)
static std::vector<Node> nodes; static bool DBL = false; static std::string PRE; static std::vector<int> F{1, 2, 3, 5}; static int SW = 9, TH = 12, CR = 40, HITS = 4;
static std::string nm(int s, const Tangle &t) { s -= END0; int f = s%20/4+1; return std::to_string(f)+(s%2 ? "f" : "n")+(t.cnt[0][f] > 1 ? (s/2%2 ? "^" : "_") : ""); }
static void take(Tangle &t, uint32_t m) { for (int h = 0; h < 2; h++) { t.take(h, m&7, m>>3&7, m>>6&1, m>>7&1, m>>8); t.simplify(1); } if (t.n > CR) throw Full(); }
static void rest(Tangle &t, uint32_t r) { for (int f = 1; f < 6; f++) { int x = r >> 2*f & 3; if (!x) continue; for (int h = 0; h < 2; h++) { if (x == 1) t.slip(h, f); else t.drop(h, f); t.simplify(1); } } }
static Tangle start() { Tangle t = Tangle::openingA(); if (PRE.size()) for (auto &m : cut(PRE)) movement(t, m); return t; }
static Tangle build(uint32_t i) { if (i == 0) return start(); const Node &n = nodes[i]; Tangle t = build(n.parent); if (n.move) take(t, n.move); rest(t, n.rest); return t; }
static std::string words(const Tangle &t, uint32_t m) { int f = m&7, g = m>>3&7, lv = m>>6&1, side = m>>7&1, w[24], k = t.way(0, f, g, lv, side, w); bool own = t.cnt[0][f] > 0; std::string x = std::to_string(f)+" takes "+std::to_string(g)+(side ? "f" : "n")+(t.cnt[0][g] > 1 ? (lv ? "^" : "_") : ""), y; for (int i = own; i < k; i++) if (m >> 8 >> i & 1) y += " "+nm(w[i], t); return x+(y.empty() ? "" : " over"+y); }
static std::string sayrest(uint32_t r) { std::string s; for (int p : {1, 2}) for (int f = 1; f < 6; f++) if (int(r >> 2*f & 3) == p) s += std::string(";")+(p == 1 ? "slip " : "drop ")+std::to_string(f); return s; }
static std::string story(uint32_t i, Tangle &t) { if (i == 0) { t = start(); return PRE.empty() ? "" : ";"+PRE; } Node n = nodes[i]; std::string s = story(n.parent, t); if (n.move) { s += ";"+words(t, n.move); take(t, n.move); } s += sayrest(n.rest); rest(t, n.rest); return s; }
static std::vector<uint32_t> takes(const Tangle &t) {
  std::vector<uint32_t> r; for (int f : F) if (t.cnt[0][f] < 2) for (int g = 1; g < 6; g++) if (g != f) for (int lv = 0; lv < t.cnt[0][g]; lv++) for (int side = 0; side < 2; side++) { int w[24], k = t.way(0, f, g, lv, side, w); if (k < 0 || k > 12) continue; bool own = t.cnt[0][f] > 0;
    for (uint32_t a = 0; a < 1u << k; a++) { if (own && !(a & 1)) continue; if (__builtin_popcount(((a >> own)^(a >> own >> 1)) & ((1u << std::max(0, k-own-1))-1)) > SW) continue; r.push_back(f|g << 3|lv << 6|side << 7|a << 8); } }
  return r;
}
// every way of letting go; single: only those that end with one loop on every finger, and with `want` & (1 << number of loops of a hand)
static std::vector<uint32_t> rests(const Tangle &t, bool single, uint32_t want) {
  std::vector<uint32_t> r{0}; for (int f = 1; f < 6; f++) { int c = t.cnt[0][f]; if (!c) continue; size_t n = r.size(); std::vector<uint32_t> q; for (size_t i = 0; i < n; i++) { if (c == 1 || !single) q.push_back(r[i]); if (c == 2) q.push_back(r[i]|1u << 2*f); q.push_back(r[i]|2u << 2*f); } r.swap(q); }
  std::vector<uint32_t> o; for (uint32_t x : r) { int left = 0; for (int f = 1; f < 6; f++) if (t.cnt[0][f] && (x >> 2*f & 3) != 2) left++; if (left && (!single || want >> left & 1)) o.push_back(x); } return o;
}
struct Seen { std::mutex m; std::vector<uint64_t> h; size_t n = 0; Seen() : h(1024, 0) {}
  bool add(uint64_t k) { std::lock_guard<std::mutex> l(m); if (2*n > h.size()) { std::vector<uint64_t> o(4*h.size(), 0); o.swap(h); for (uint64_t x : o) if (x) put(x); } return put(k) ? (n++, true) : false; }
  bool put(uint64_t k) { size_t i = (k >> 12)*0x9e3779b97f4a7c15ull >> 20 & (h.size()-1); while (h[i]) { if (h[i] == k) return false; i = (i+1)&(h.size()-1); } h[i] = k; return true; } };
int main(int argc, char **argv) {
  const int TA = atoi(argv[2]); for (int i = 3; i < argc; i++) { std::string a = argv[i]; auto e = a.find('='); std::string k = a.substr(0, e), v = a.substr(e+1); if (k == "fingers") { F.clear(); for (char c : v) F.push_back(c-'0'); } else if (k == "switches") SW = stoi(v); else if (k == "threads") TH = stoi(v); else if (k == "cross") CR = stoi(v); else if (k == "hits") HITS = stoi(v); else if (k == "after") PRE = v; else if (k == "double") DBL = v == "1"; else { std::cerr << "what is " << a << "\n"; return 1; } }
  std::unordered_multimap<uint64_t, int> want; std::vector<std::string> name; std::vector<int> found; uint32_t sizes = 0; std::mutex say;
  { std::ifstream in(argv[1]); for (std::string l; std::getline(in, l);) { auto tab = l.find('\t'); if (tab == std::string::npos) continue; std::string g = l.substr(tab+1); uint64_t k; if (g[0] == '#') { k = std::stoull(g.substr(1), nullptr, 16); sizes |= 62; } else { k = fromGauss(g).plain; sizes |= 1u << std::count(g.begin(), g.end(), 'e')/2; } want.emplace(k, name.size()); name.push_back(l.substr(0, tab)); found.push_back(0); } }
  auto t0 = std::chrono::steady_clock::now(); auto sec = [&] { return std::chrono::duration<double>(std::chrono::steady_clock::now()-t0).count(); };
  std::vector<Seen> seen(1024); auto fresh = [&](uint64_t k) { return seen[k & 1023].add(k); }; std::atomic<uint64_t> made{0}, full{0}, finals{0};
  auto hit = [&](uint64_t plain, uint32_t parent, uint32_t mv, uint32_t rs, int T) { auto r = want.equal_range(plain); if (r.first == r.second) return; std::lock_guard<std::mutex> l(say); for (auto it = r.first; it != r.second; ++it) if (found[it->second]++ < HITS) { Tangle t; std::string s = story(parent, t); if (mv) { s += ";"+words(t, mv); } s += sayrest(rs); printf("%s\t%d\t%s\n", name[it->second].c_str(), T, s.empty() ? "" : s.substr(1).c_str()); fflush(stdout); } };
  auto test = [&](const Tangle &t, const Keys &k, uint32_t parent, uint32_t mv, uint32_t rs, int T) { if (!DBL) for (int f = 1; f < 6; f++) if (t.cnt[0][f] > 1) return; finals++; hit(k.plain, parent, mv, rs, T); };
  nodes.push_back({0, 0, 0}); fresh(keys(start()).named); { Tangle a = start(); for (uint32_t r : rests(a, false, 0)) { if (!r) continue; Tangle t = a; try { rest(t, r); } catch (std::runtime_error &) { continue; } Keys k = keys(t); if (fresh(k.named)) { nodes.push_back({0, 0, r}); test(t, k, 0, 0, r, 0); } } }
  size_t lo = 0;
  for (int T = 1; T <= TA; T++) { const size_t hi = nodes.size(); const bool last = T == TA; std::atomic<size_t> at{lo}; std::mutex grow; std::vector<std::thread> W; std::vector<Node> fresh_nodes;
    for (int w = 0; w < TH; w++) W.emplace_back([&] { std::vector<Node> mine; for (;;) { size_t a = at.fetch_add(8); if (a >= hi) break; for (size_t i = a; i < std::min(hi, a+8); i++) { Tangle t = build(i);
          for (uint32_t m : takes(t)) { Tangle u = t; try { take(u, m); } catch (std::runtime_error &) { full++; continue; } made++;
            if (last) { std::vector<uint64_t> loc; for (uint32_t r : rests(u, !DBL, sizes)) { Tangle v = u; try { rest(v, r); } catch (std::runtime_error &) { continue; } test(v, keys(v), i, m, r, T); } continue; }
            if (!fresh(mix(keys(u).named, 5))) continue;                 // this state was already here, with everything that follows from it
            for (uint32_t r : rests(u, false, 0)) { Tangle v = u; try { rest(v, r); } catch (std::runtime_error &) { continue; } Keys k = keys(v); if (!fresh(k.named)) continue; mine.push_back({uint32_t(i), m, r}); test(v, k, i, m, r, T); } } } }
        std::lock_guard<std::mutex> l(grow); fresh_nodes.insert(fresh_nodes.end(), mine.begin(), mine.end()); });
    for (auto &x : W) x.join(); lo = hi; nodes.insert(nodes.end(), fresh_nodes.begin(), fresh_nodes.end()); int nf = 0; for (int x : found) nf += x > 0;
    fprintf(stderr, "takes %d: %zu states kept, %lu takes tried, %lu too big, %lu finished figures compared, %d of %zu targets found, %.0f s\n", T, nodes.size(), (unsigned long)made, (unsigned long)full, (unsigned long)finals, nf, name.size(), sec()); }
  for (size_t i = 0; i < name.size(); i++) if (!found[i]) printf("%s\t-\tnot found\n", name[i].c_str());
}
