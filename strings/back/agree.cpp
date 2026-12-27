// agree.cpp : reads lines "recipe so far TAB gauss line" and says for every whole recipe after how many movements the two models still agree, by the key and by the bracket, and the last numbers.
#include "bracket.hpp"
#include <iostream>
#include <map>
#include <set>
using namespace sf;
// both numbers in one; 0 for what is too large to calculate
static uint64_t both(const Tangle &t) { return keys(t).named^bracket(t); }
int main() {
  std::string l; std::map<std::string, uint64_t> G; std::vector<std::string> R; std::set<std::string> inner;
  while (std::getline(std::cin, l)) { auto tab = l.find('\t'); if (tab == std::string::npos) continue; std::string r = l.substr(0, tab); try { G[r] = both(fromLine(l.substr(tab+1))); } catch (std::exception &) { G[r] = 0; } R.push_back(r); auto c = r.rfind(';'); if (c != std::string::npos) inner.insert(r.substr(0, c)); }
  for (auto &r : R) { if (r == "-") continue; auto M = cut(r); Tangle t = Tangle::openingA(); size_t good = 0; bool ok = true; std::string pre; uint64_t last = 0;
    try { for (auto &m : M) { movement(t, m); pre += (pre.empty() ? "" : ";")+m; last = both(t); if (ok && G.count(pre) && last == G[pre]) good++; else ok = false; } } catch (std::exception &) { last = 0; }
    printf("%s\t%zu\t%zu\t%016lx\t%016lx\t%d\n", r.c_str(), good, M.size(), last, G[r], int(inner.count(r))); }
}
