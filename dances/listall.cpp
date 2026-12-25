// Lists every way to colour the ribbons (up to renaming the colours) and counts the different pictures.   g++ -O3 -march=native -std=c++20 -pthread listall.cpp
//   ./a.out PAIRS DANCE THREADS [SHOW]      DANCE: 10 = over, under; 100 = over, under, under (the leaders)
// First the colourings are put into classes by the motions of the grid that carry the weave into itself (ribbon goes to ribbon), then the
// pictures of one of each class are compared under all motions: two weaves can look the same though they are not.
#include <algorithm>
#include <atomic>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <mutex>
#include <numeric>
#include <set>
#include <string>
#include <thread>
#include <vector>
using V = std::vector<unsigned char>; static int n, k, N; static std::string D;
static int own(int i, int j) { i = (i % N + N) % N; j = (j % N + N) % N; return D[((j - i) % k + k) % k] == '1' ? 2 * (i % n) : 2 * (j % n) + 1; }
static void motion(int t, int a, int b, int i, int j, int& x, int& y) { if (t & 1) i = -i; if (t & 2) j = -j; if (t & 4) std::swap(i, j); x = i + a; y = j + b; }
static V tidy(const V& w) { unsigned char m[64]; memset(m, 255, 64); V o(w.size()); int c = 0; for (size_t i = 0; i < w.size(); i++) { if (m[w[i]] == 255) m[w[i]] = c++; o[i] = m[w[i]]; } return o; }
int main(int argc, char** arg) {
    if (argc < 4) return 1; n = atoi(arg[1]); D = arg[2]; k = D.size(); N = std::lcm(n, k); int T = atoi(arg[3]); bool show = argc > 4;
    std::set<V> group;
    for (int t = 0; t < 8; t++) for (int a = 0; a < N; a++) for (int b = 0; b < N; b++) {
        V p(2 * n, 255); bool ok = true; for (int i = 0; i < N && ok; i++) for (int j = 0; j < N && ok; j++) { int x, y; motion(t, a, b, i, j, x, y); auto& q = p[own(i, j)]; int o = own(x, y); if (q == 255) q = o; else ok = q == o; }
        if (ok) group.insert(p);
    }
    std::vector<V> G(group.begin(), group.end()); printf("pairs %d dance %s: %zu motions of the weave\n", n, D.c_str(), G.size());
    std::vector<V> start; { V w(1, 0); auto rec = [&](auto& self, V& w, int m) -> void { if ((int)w.size() == std::min(2 * n, 7)) { start.push_back(w); return; } for (int c = 0; c <= m + 1; c++) { w.push_back(c); self(self, w, std::max(m, c)); w.pop_back(); } }; rec(rec, w, 0); }
    std::vector<V> reps; std::mutex lock; std::atomic<size_t> job{0}; std::vector<std::thread> th;
    for (int z = 0; z < T; z++) th.emplace_back([&] {
        std::vector<V> mine; for (size_t s; (s = job++) < start.size();) {
            V w = start[s]; int m = *std::max_element(w.begin(), w.end());
            auto smallest = [&](const V& w) { unsigned char q[64]; for (auto& g : G) { memset(q, 255, 64); int c = 0; for (int i = 0; i < 2 * n; i++) { auto& x = q[w[g[i]]]; if (x == 255) x = c++; if (x != w[i]) { if (x < w[i]) return false; break; } } } return true; };
            auto rec = [&](auto& self, int m) -> void { if ((int)w.size() == 2 * n) { if (smallest(w)) mine.push_back(w); return; } for (int c = 0; c <= m + 1; c++) { w.push_back(c); self(self, std::max(m, c)); w.pop_back(); } }; rec(rec, m);
        }
        std::lock_guard g(lock); reps.insert(reps.end(), mine.begin(), mine.end()); });
    for (auto& t : th) t.join(); th.clear();
    std::vector<std::map<V, V>> parts(T); job = 0;
    for (int z = 0; z < T; z++) th.emplace_back([&, z] { for (size_t s; (s = job++) < reps.size();) { V best, q(N * N); for (int t = 0; t < 8; t++) for (int a = 0; a < N; a++) for (int b = 0; b < N; b++) {
        for (int i = 0; i < N; i++) for (int j = 0; j < N; j++) { int x, y; motion(t, a, b, i, j, x, y); q[i * N + j] = reps[s][own(x, y)]; } V r = tidy(q); if (best.empty() || r < best) best = r; } parts[z].emplace(best, reps[s]); } });
    for (auto& t : th) t.join();
    std::map<V, V> all; for (auto& p : parts) for (auto& [a, b] : p) { auto it = all.find(a); if (it == all.end()) all.emplace(a, b); else if (b < it->second) it->second = b; }
    std::vector<long> weave(2 * n + 1), pic(2 * n + 1); auto col = [](const V& w) { return *std::max_element(w.begin(), w.end()) + 1; };
    for (auto& r : reps) weave[col(r)]++; for (auto& [a, b] : all) pic[col(b)]++;
    printf("  weaves  "); long s = 0; for (int c = 1; c <= 2 * n; c++) { printf(" %ld", weave[c]); s += weave[c]; } printf("   all %ld\n  pictures", s); s = 0; for (int c = 1; c <= 2 * n; c++) { printf(" %ld", pic[c]); s += pic[c]; } printf("   all %ld\n", s);
    if (show) for (auto& [a, b] : all) { for (int i = 0; i < n; i++) printf("%c%c ", 'A' + b[2 * i], 'A' + b[2 * i + 1]); puts(""); }
}
