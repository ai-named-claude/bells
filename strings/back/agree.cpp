// agree.cpp : reads lines "recipe so far TAB gauss line" and says for every whole recipe after how many movements the two models still agree, and the last keys.
#include "recipe.hpp"
#include <iostream>
#include <map>
#include <set>
using namespace sf;
int main() {
  std::string l; std::map<std::string, Keys> G; std::vector<std::string> R; std::set<std::string> inner;
  while (std::getline(std::cin, l)) { auto tab = l.find('\t'); if (tab == std::string::npos) continue; std::string r = l.substr(0, tab); G[r] = fromGauss(l.substr(tab+1)); R.push_back(r); auto c = r.rfind(';'); if (c != std::string::npos) inner.insert(r.substr(0, c)); }
  for (auto &r : R) { if (r == "-") continue; auto M = cut(r); Tangle t = Tangle::openingA(); size_t good = 0; bool ok = true; std::string pre; uint64_t last = 0;
    try { for (auto &m : M) { movement(t, m); pre += (pre.empty() ? "" : ";")+m; last = keys(t).named; if (ok && G.count(pre) && last == G[pre].named) good++; else ok = false; } } catch (std::exception &) { last = 0; }
    printf("%s\t%zu\t%zu\t%016lx\t%016lx\t%d\n", r.c_str(), good, M.size(), last, G[r].named, int(inner.count(r))); }
}
