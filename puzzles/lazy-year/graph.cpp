// Reads the positions (pos.txt of moves.cpp) and writes the graph of all steps with at most K composites (K = 1, 2, 3); then measures it.
// Steps are found as in moves.cpp: positions with a common key are neighbours.  graph POS K OUT [all]   "all": also the greatest distance in every component
#include <bits/stdc++.h>
#include <cassert>
#include <thread>
#include <mutex>
#include <atomic>
using namespace std; typedef unsigned long long u64;
static u64 mix(u64 x) { x += 0x9e3779b97f4a7c15ULL; x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL; x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL; return x ^ (x >> 31); }
static const char NAME[9] = "LNPUVYZR"; typedef vector<pair<int,int>> Cells;
int main(int argc, char **argv) {
  ifstream in(argv[1]); int K = atoi(argv[2]); vector<string> X; string s; while (in >> s) { assert(s.size() == 43); X.push_back(s); } int N = X.size(); assert(N == 59787);
  int Y[43], W[43], c = 0; for (int y = 0; y < 7; y++) for (int x = 0; x < (y < 2 ? 6 : y < 6 ? 7 : 3); x++) Y[c] = y, W[c] = x, c++;
  // positions with the same key, K sets or fewer (fewer are contained: a set may be put back where it was)
  int parts = K == 3 ? 24 : K == 2 ? 8 : 1; vector<vector<unsigned>> nb(N); vector<mutex> lock(1024); atomic<int> next(0);
  auto work = [&]() { for (;;) { int part = next++; if (part >= parts) return; vector<pair<u64, int>> T;
    for (int i = 0; i < N; i++) { const string &b = X[i]; int grid[9][9]; memset(grid, -1, sizeof grid); Cells pc[8]; for (int k = 0; k < 43; k++) if (b[k] != '.') { int p = strchr(NAME, b[k]) - NAME; grid[Y[k]+1][W[k]+1] = p; pc[p].push_back({Y[k], W[k]}); }
      int adj[8] = {}; for (int y = 1; y < 8; y++) for (int x = 1; x < 8; x++) { int p = grid[y][x]; if (p < 0) continue; for (auto [u, v] : {pair{0, 1}, pair{1, 0}}) { int q = grid[y+u][x+v]; if (q >= 0 && q != p) adj[p] |= 1 << q, adj[q] |= 1 << p; } }
      u64 place[8]; for (int p = 0; p < 8; p++) { place[p] = 0; for (auto [y, x] : pc[p]) place[p] += mix(mix(1000 + p) + y * 7 + x); }
      static thread_local u64 fig[256]; for (int S = 1; S < 256; S++) { fig[S] = 0; int r = S & -S, t; while ((t = [&] { int z = r; for (int p = 0; p < 8; p++) if (r >> p & 1) z |= adj[p] & S; return z; }()) != r) r = t; if (r != S) continue; u64 best = ~0ull;
        for (int g = 0; g < 8; g++) { int a = 99, d = 99; pair<int,int> q[43]; char w[43]; int n = 0; for (int p = 0; p < 8; p++) if (S >> p & 1) for (auto [y, x] : pc[p]) { int u = g & 1 ? -y : y, v = g & 2 ? -x : x; if (g & 4) swap(u, v); q[n] = {u, v}; w[n++] = p; a = min(a, u); d = min(d, v); } u64 h = 0; for (int i2 = 0; i2 < n; i2++) h += mix(mix(5000 + w[i2]) + (q[i2].first - a) * 64 + q[i2].second - d); best = min(best, h); } fig[S] = mix(best + S) ; }
      auto rec = [&](auto &self, int p, int rest, int left, u64 h) -> void { if (!left) { for (int q = 0; q < 8; q++) if (rest >> q & 1) h += place[q]; h = mix(h); if (h % parts == (u64)part) T.push_back({h, i}); return; } for (int q = p; q < 8; q++) if (rest >> q & 1) { int o = rest & ~((2 << q) - 1); for (int t = o;; t = (t - 1) & o) { int S = t | 1 << q; if (fig[S]) self(self, q + 1, rest & ~S, left - 1, h + fig[S]); if (!t) break; } } };
      rec(rec, 0, 255, K, 0); }
    sort(T.begin(), T.end()); for (size_t a = 0; a < T.size();) { size_t b = a; while (b < T.size() && T[b].first == T[a].first) b++; for (size_t i = a; i < b; i++) { lock_guard<mutex> g(lock[T[i].second & 1023]); for (size_t j = a; j < b; j++) if (T[i].second != T[j].second) nb[T[i].second].push_back(T[j].second); } a = b; } } };
  { int n = K == 3 ? 6 : 8; vector<thread> t; for (int i = 0; i < n; i++) t.emplace_back(work); for (auto &x : t) x.join(); }
  long E = 0; size_t most = 0; for (auto &v : nb) { sort(v.begin(), v.end()); v.erase(unique(v.begin(), v.end()), v.end()); E += v.size(); most = max(most, v.size()); }
  printf("K %d: steps (edges) %ld, neighbours on average %.2f, at most %zu, without any %ld\n", K, E / 2, double(E) / N, most, (long)count_if(nb.begin(), nb.end(), [](auto &v) { return v.empty(); })); fflush(stdout);
  FILE *f = fopen(argv[3], "wb"); for (auto &v : nb) { unsigned n = v.size(); fwrite(&n, 4, 1, f); fwrite(v.data(), 4, n, f); } fclose(f);
  if (argc > 4) { vector<int> ecc(N), far(N); atomic<int> at(0); vector<thread> t; for (int w = 0; w < 14; w++) t.emplace_back([&] { vector<int> d(N, -1), q(N); for (;;) { int s = at++; if (s >= N) return; int h = 0, n = 0; q[n++] = s; d[s] = 0; while (h < n) { int a = q[h++]; for (unsigned b : nb[a]) if (d[b] < 0) d[b] = d[a] + 1, q[n++] = b; } ecc[s] = d[q[n-1]]; far[s] = q[n-1]; for (int i = 0; i < n; i++) d[q[i]] = -1; } }); for (auto &x : t) x.join();
    int m = max_element(ecc.begin(), ecc.end()) - ecc.begin(); printf("greatest distance %d, between %d and %d; number of positions with it %ld\n", ecc[m], m, far[m], (long)count(ecc.begin(), ecc.end(), ecc[m])); printf("%s\n%s\n", X[m].c_str(), X[far[m]].c_str()); }
}
