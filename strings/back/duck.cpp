// duck.cpp : every way in which the two hands exchange the loops of one finger after RECIPE, compared with the targets on stdin; says where on which string each finger takes hold
//   duck "RECIPE" FINGER "after 1|after 2|..." < targets
#include "recipe.hpp"
#include <iostream>
#include <map>
#include <set>
using namespace sf;
static std::string nm(int s) { s -= END0; return std::string(1, s < 20 ? 'L' : 'R')+char('1'+s%20/4)+(s%2 ? "f" : "n")+(s/2%2 ? "^" : ""); }
static std::string where(const Tangle &t, int d) {      // the string on which the dart lies, and how many crossings before the place, seen from its left end
  auto walk = [&](int x) { int n = 0; while (x < END0) { x = (x & ~3)|((x+2)&3); x = t.mate[x]; n++; } return std::make_pair(nm(x), n); }; auto a = walk(d), b = d >= END0 ? walk(t.mate[d]) : walk(t.mate[d]); std::string over = ""; return a.first+"+"+std::to_string(a.second)+".."+b.first+"+"+std::to_string(b.second); }
static std::vector<int> all(const Tangle &t, int h) { std::set<int> r; for (int i = h ? 0 : 20; i < (h ? 20 : 40); i++) if (t.mate[Tangle::ring(i)] >= 0) { int e = Tangle::ring(i); for (int d : {e, t.after(i)}) { std::vector<int> o; t.space(d, o); for (int x : o) { r.insert(x); r.insert(t.mate[x]); } } } return std::vector<int>(r.begin(), r.end()); }
int main(int, char **argv) { std::map<uint64_t, std::string> K; for (std::string l; std::getline(std::cin, l);) { auto t = l.find('\t'); if (t != std::string::npos) K[fromGauss(l.substr(t+1)).plain] += l.substr(0, t)+", "; }
  Tangle s; for (auto &m : cut(argv[1])) movement(s, m); const int f = atoi(argv[2]); std::set<std::string> done;
  for (int first = 1; first >= 0; first--) for (int up = 1; up >= 0; up--) for (int d : all(s, !first)) { Tangle a = s; try { a.cross(first, f, d, up); a.simplify(2); a.drop(!first, f); a.simplify(2); } catch (std::exception &) { continue; }
    for (int up2 = 1; up2 >= 0; up2--) for (int e : all(a, first)) { Tangle b = a; try { b.cross(!first, f, e, up2); b.simplify(2); if (getenv("SLIP")) b.slip(first, f); else b.lower(first, f); b.simplify(2); } catch (std::exception &) { continue; }
      for (auto &x : cut(argv[3], '|')) { Tangle c = b; try { if (x != "-") for (auto &m : cut(x, ',')) movement(c, m); } catch (std::exception &) { continue; } auto q = K.find(keys(c).plain); if (q == K.end()) continue; std::string line = std::string(first ? "R" : "L")+" first, "+(up ? "over" : "under")+" to "+where(s, d)+"; then "+(up2 ? "over" : "under")+" to "+where(a, e)+"; "+x+" = "+q->second+" "+std::to_string(c.n); if (done.insert(line).second) std::cout << line << "\n"; } } } }
