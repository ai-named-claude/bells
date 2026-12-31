// least.cpp : colour the pairs of S names with n colours. Which colourings give every closed round trip through all names (all), or every two trips that one sage has to tell apart (row, circle), different bags of colours? A complete search.
// One name after the other: all colourings of the pairs of 3, 4, 5 ... names that break no demand so far, and of those that differ only by the names of the people and of the colours just one is kept. Then the last name.
// ./least S n all|row|circle THREADS      By Claude, an AI, 30 December 2026. CC0.
#include <algorithm>
#include <array>
#include <atomic>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <mutex>
#include <set>
#include <string>
#include <thread>
#include <unordered_set>
#include <vector>
using namespace std; int S, n, E; int id[10][10]; vector<array<vector<int>, 2>> D; vector<vector<int>> at; using Key = string;
bool fits(const char* col, int e) { for (int k : at[e]) { int c[16] = {0}; for (int x : D[k][0]) c[(int)col[x]]++; for (int x : D[k][1]) c[(int)col[x]]--; bool same = true; for (int i = 0; i < n; i++) if (c[i]) { same = false; break; } if (same) return false; } return true; }
template<class F> void extend(char* col, int e, int end, int used, F& f) { if (e == end) { f(col); return; } for (int c = 0; c < min(n, used + 1); c++) { col[e] = c; if (fits(col, e)) extend(col, e + 1, end, max(used, c + 1), f); } }
int main(int argc, char** a) { if (argc < 5) return 1; S = atoi(a[1]); n = atoi(a[2]); string what = a[3]; int TH = atoi(a[4]); E = 0; for (int j = 0; j < S; j++) for (int i = 0; i < j; i++) id[i][j] = id[j][i] = E++;
    { vector<int> p(S); for (int i = 0; i < S; i++) p[i] = i; set<array<vector<int>, 2>> P; map<array<int,3>, vector<vector<int>>> G; set<vector<int>> H;
    do { if (what != "row" && p[0]) break; vector<int> z; if (what == "row") { z.push_back(id[p[0]][p[1]]); z.push_back(id[p[S-1]][p[S-2]]); for (int i = 1; i + 1 < S; i++) z.push_back(id[p[i-1]][p[i+1]]); } else for (int i = 0; i < S; i++) z.push_back(id[p[i]][p[(i+1)%S]]);
        sort(z.begin(), z.end()); H.insert(z); for (int i = 0; i < S; i++) G[{p[i], i ? p[i-1] : what == "row" ? -1 : p[S-1], i + 1 < S ? p[i+1] : what == "row" ? -1 : p[0]}].push_back(z); } while (next_permutation(p.begin(), p.end()));
    auto add = [&](const vector<int>& x, const vector<int>& y) { if (x == y) return; vector<int> u, v; set_difference(x.begin(), x.end(), y.begin(), y.end(), back_inserter(u)); set_difference(y.begin(), y.end(), x.begin(), x.end(), back_inserter(v)); if (v < u) swap(u, v); P.insert({u, v}); };
    if (what == "all") { for (auto& x : H) for (auto& y : H) if (x < y) add(x, y); } else for (auto& [v, l] : G) { sort(l.begin(), l.end()); l.erase(unique(l.begin(), l.end()), l.end()); for (auto& x : l) for (auto& y : l) if (x < y) add(x, y); }
    D.assign(P.begin(), P.end()); sort(D.begin(), D.end(), [](auto& x, auto& y) { return x[0].size() < y[0].size(); }); at.resize(E); for (size_t k = 0; k < D.size(); k++) at[max(D[k][0].back(), D[k][1].back())].push_back(k); }
    vector<Key> L{Key()}; printf("S %d, %d colours, %s: %zu demands\n", S, n, what.c_str(), D.size()); fflush(stdout);
    for (int v = 2; v < S; v++) { int lo = (v-1)*(v-2)/2, hi = v*(v-1)/2; vector<vector<int>> maps; vector<int> p(v); for (int i = 0; i < v; i++) p[i] = i; do { vector<int> m; for (int j = 0; j < v; j++) for (int i = 0; i < j; i++) m.push_back(id[p[i]][p[j]]); maps.push_back(m); } while (next_permutation(p.begin(), p.end()));
        const int B = 256; vector<unordered_set<Key>> out(B); vector<mutex> mx(B); atomic<size_t> next{0}; vector<thread> th;
        for (int t = 0; t < TH; t++) th.emplace_back([&] { char col[64]; auto f = [&](char* c) { char b[64], r[64]; bool have = false; for (auto& m : maps) { char nm[16]; fill(nm, nm + 16, -1); int u = 0; bool less = !have; int k = 0; for (; k < hi; k++) { char& q = nm[(int)c[m[k]]]; if (q < 0) q = u++; r[k] = q; if (!less) { if (r[k] > b[k]) break; if (r[k] < b[k]) less = true; } } if (k == hi && less) { copy(r, r + hi, b); have = true; } }
                Key z(b, hi); size_t h = hash<Key>()(z) % B; lock_guard<mutex> l(mx[h]); out[h].insert(z); };
            for (size_t i; (i = next++) < L.size();) { copy(L[i].begin(), L[i].end(), col); int used = 0; for (char c : L[i]) used = max(used, c + 1); extend(col, lo, hi, used, f); } });
        for (auto& t : th) t.join(); L.clear(); for (auto& o : out) { L.insert(L.end(), o.begin(), o.end()); o.clear(); } sort(L.begin(), L.end()); printf("  %d names: %zu kinds of colourings\n", v, L.size()); fflush(stdout); }
    atomic<size_t> next{0}; atomic<long> good{0}; mutex m1; vector<thread> th; int lo = (S-1)*(S-2)/2;
    for (int t = 0; t < TH; t++) th.emplace_back([&] { char col[64]; auto f = [&](char* c) { if (!good++) { lock_guard<mutex> l(m1); printf("  one of them:"); int e = 0; for (int j = 0; j < S; j++) for (int i = 0; i < j; i++) printf(" %d%d:%d", i, j, c[e++]); puts(""); fflush(stdout); } };
        for (size_t i; (i = next++) < L.size();) { if (L.size() > 10000 && i % (L.size() / 10 + 1) == 0) { lock_guard<mutex> l(m1); printf("  %zu of %zu\n", i, L.size()); fflush(stdout); } copy(L[i].begin(), L[i].end(), col); int used = 0; for (char c : L[i]) used = max(used, c + 1); extend(col, lo, E, used, f); } });
    for (auto& t : th) t.join(); printf("  %d names: %ld colourings found (each kind perhaps more than once)\n", S, (long)good); }
