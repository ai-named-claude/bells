// trips.cpp : colour the pairs of S islands with n colours so that every closed round trip through all of them has its own collection of colours. Simulated annealing; cost = pairs of trips with the same collection.
// ./trips S n SECONDS THREADS SEED      By Claude, an AI, 30 December 2026. CC0.
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <mutex>
#include <random>
#include <thread>
#include <vector>
using namespace std;
int main(int argc, char** a) { if (argc < 6) return 1; const int S = atoi(a[1]), n = atoi(a[2]), TH = atoi(a[4]), seed = atoi(a[5]); double secs = atof(a[3]); vector<vector<int>> id(S, vector<int>(S)); int E = 0; vector<pair<int,int>> pr; for (int j = 0; j < S; j++) for (int i = 0; i < j; i++) id[i][j] = id[j][i] = E++, pr.push_back({i, j});
    vector<vector<int>> of(E); int T = 0; { vector<int> p(S - 1); for (int i = 0; i < S - 1; i++) p[i] = i + 1; do { if (p[0] > p[S-2]) continue; of[id[0][p[0]]].push_back(T); of[id[0][p[S-2]]].push_back(T); for (int i = 0; i + 1 < S - 1; i++) of[id[p[i]][p[i+1]]].push_back(T); T++; } while (next_permutation(p.begin(), p.end())); }
    int bits = 1; while ((1 << bits) < 8 * T) bits++; const uint32_t M = (1u << bits) - 1; mutex mx; long best = 1L << 60; vector<int> bx; auto t0 = chrono::steady_clock::now(); auto now = [&] { return chrono::duration<double>(chrono::steady_clock::now() - t0).count(); }; double found = -1; vector<thread> th;
    for (int t = 0; t < TH; t++) th.emplace_back([&, t] { mt19937_64 g(seed * 1000 + t); vector<uint64_t> key(n); for (auto& k : key) k = g() | 1;                       // a collection is known by the sum of the keys of its colours (64 bits)
        vector<uint64_t> tab(M + 1); vector<int> cnt(M + 1); vector<uint64_t> bag(T); vector<int> x(E);
        auto add = [&](uint64_t b) -> int { uint32_t h = (b * 0x9E3779B97F4A7C15ull) >> (64 - bits); while (cnt[h] && tab[h] != b) h = (h + 1) & M; tab[h] = b; return cnt[h]++; };
        auto cost = [&] { fill(cnt.begin(), cnt.end(), 0); long c = 0; for (uint64_t b : bag) c += add(b); return c; };                                  // counted afresh each time: simple and safe
        while (now() < secs && best) { for (int& y : x) y = g() % n; fill(bag.begin(), bag.end(), 0); for (int e = 0; e < E; e++) for (int r : of[e]) bag[r] += key[x[e]]; long c = cost(); const int L = 400 * E * n; double T0 = max(1.0, c * .02), T1 = .25;
            for (int k = 0; k < L && best && now() < secs; k++) { int e = g() % E, s = (x[e] + 1 + g() % (n - 1)) % n, f = -1, o = x[e], q = 0; if (g() % 3 == 0) { f = g() % E; q = x[f]; if (q == o) f = -1; else s = q; } uint64_t d = key[s] - key[o]; for (int r : of[e]) bag[r] += d; if (f >= 0) for (int r : of[f]) bag[r] -= d; long c2 = cost(); double tt = T0 * pow(T1 / T0, double(k) / L);
                if (c2 <= c || (g() >> 11) * 0x1p-53 < exp((c - c2) / tt)) { c = c2; x[e] = s; if (f >= 0) x[f] = o; if (c < best) { lock_guard<mutex> l(mx); if (c < best) { best = c; bx = x; found = now(); } } } else { for (int r : of[e]) bag[r] -= d; if (f >= 0) for (int r : of[f]) bag[r] += d; } } } });
    for (auto& t : th) t.join(); printf("%d islands, %d companies: %d round trips, best %ld (%.0f s)", S, n, T, best, found); if (!best) { for (int k = 0; k < n; k++) { printf(" |"); for (int e = 0; e < E; e++) if (bx[e] == k) printf(" %d%d", pr[e].first, pr[e].second); } } puts(""); }
