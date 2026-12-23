// sortkinds KINDSFILE THREADS NEWFILE FILE : like classify, with threads and only a summary: how many solutions of each kind, how many different ones. Sets of an unknown kind go to NEWFILE (first of each kind).
#include "kinds.h"
int main(int c, char **a) {
  build(); setup(); map<unsigned long long, int> K; int n = 0; for (auto &v : readsets(a[1])) { n++; auto w = v; normal(w); K[canon(pack(w))] = n; }
  auto L = readsets(a[4]); atomic<size_t> nx{0}; vector<thread> W; map<int, long> cnt; map<int, set<unsigned long long>> dif; mutex m; ofstream o(a[3]); long bad = 0; map<unsigned long long, int> fresh;
  for (int t = 0; t < atoi(a[2]); t++) W.emplace_back([&] { size_t i; while ((i = nx++) < L.size()) { Sol r; auto w = L[i]; if (!solve_arcs(w, r)) { lock_guard<mutex> g(m); bad++; continue; } unsigned long long h = 0; for (int s = 0; s < NS; s++) if (w[s]) h += Z[s]; auto v = w; normal(w); auto k = canon(pack(w)); lock_guard<mutex> g(m); auto f = K.find(k); int q;
      if (f == K.end()) { q = K[k] = ++n; fresh[k] = q; bool od; auto u = unpack(pack(v)); string s = info(pack(w), od); printf("NEW kind %d: %s %s\n", q, od ? "ODD" : "even", s.c_str()); for (int x = 0; x < NS; x++) if (v[x]) o << nm[x] << " "; o << endl; } else q = f->second; cnt[q]++; dif[q].insert(h); } });
  for (auto &t : W) t.join(); printf("solutions %zu, not valid %ld, kinds %zu, new %zu\n", L.size(), bad, cnt.size(), fresh.size()); for (auto &x : cnt) printf("kind %d: %ld (%zu different)\n", x.first, x.second, dif[x.first].size()); }
