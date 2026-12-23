// walk SECONDS SEED THREADS K : statistics for ivin.cpp. Grandsire Triples with exactly two singles and as many calls as possible (Stephen Ivin's question, on Richard Pullin's page).
// In-course leads: 360, known by the lead head (treble 1 left out). With bobs everywhere they form 120 blocks of 3. A plain lead brings its whole Q-set of 5 with it (72 Q-sets).
// One bob block is left out, to be put in later by S B B S. Wanted: Q-sets to be plained, as few as possible, so that the other 357 leads form ONE round block. 29 are not enough (119 - 4*29 = 3), so 30 is the least.
#include <algorithm>
#include <array>
#include <atomic>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <mutex>
#include <random>
#include <string>
#include <thread>
#include <vector>
using namespace std; typedef array<int, 7> Row;
static Row change(Row r, const char *stay) { bool s[8] = {}; for (; *stay; stay++) s[*stay - '0'] = true; for (int i = 0; i < 7;) if (s[i + 1]) i++; else { swap(r[i], r[i + 1]); i += 2; } return r; }
static Row lead(Row r, bool bob) { r = change(change(r, "3"), "1"); for (int i = 0; i < 5; i++) r = change(change(r, "7"), "1"); return change(change(r, bob ? "3" : "7"), "1"); }
int P[360], B[360], Q[360], blockof[360]; vector<vector<int>> qs, bl;
int main(int argc, char **argv) {
    double limit = atof(argv[1]); int seed = atoi(argv[2]), T = atoi(argv[3]), want = argc > 4 ? atoi(argv[4]) : 30; map<Row, int> id; vector<Row> rows; Row r = {0, 1, 2, 3, 4, 5, 6}; id[r] = 0; rows.push_back(r);
    for (size_t i = 0; i < rows.size(); i++) for (int b = 0; b < 2; b++) { Row n = lead(rows[i], b); if (!id.count(n)) { id[n] = rows.size(); rows.push_back(n); } (b ? B : P)[i] = id[n]; }
    if (rows.size() != 360) { printf("leads %zu?\n", rows.size()); return 1; }
    vector<int> backB(360); for (int i = 0; i < 360; i++) backB[B[i]] = i; fill(Q, Q + 360, -1); fill(blockof, blockof + 360, -1);
    for (int i = 0; i < 360; i++) if (Q[i] < 0) { vector<int> q; int x = i; while (Q[x] < 0) { Q[x] = qs.size(); q.push_back(x); x = backB[P[x]]; } qs.push_back(q); }
    for (int i = 0; i < 360; i++) if (blockof[i] < 0) { vector<int> q; int x = i; while (blockof[x] < 0) { blockof[x] = bl.size(); q.push_back(x); x = B[x]; } bl.push_back(q); }
    printf("leads 360, Q-sets %zu of %zu, bob blocks %zu of %zu\n", qs.size(), qs[0].size(), bl.size(), bl[0].size()); fflush(stdout);
    vector<int> can; for (int q = 0; q < (int)qs.size(); q++) { bool ok = true; for (int x : bl[0]) ok &= Q[x] != q; if (ok) can.push_back(q); }
    // walk over choices of `want` Q-sets for which all 119 blocks hang together, and count how many round blocks they give
    vector<thread> th; mutex m; map<int, long> all; long steps = 0, distinct = 0; auto t0 = chrono::steady_clock::now();
    for (int t = 0; t < T; t++) th.emplace_back([&, t] { mt19937 g(seed * 1000 + t); auto rnd = [&](int n) { return int(g() % n); }; map<int, long> h; long n = 0; vector<unsigned long long> key(72); for (auto &k : key) k = (unsigned long long)(g()) << 32 | g(); vector<unsigned long long> had;
        while (chrono::duration<double>(chrono::steady_clock::now() - t0).count() < limit) {
            vector<int> c = can; shuffle(c.begin(), c.end(), g); vector<char> on(qs.size(), 0); for (int i = 0; i < want; i++) on[c[i]] = 1;
            auto parts = [&] { int up[120]; for (int i = 0; i < 120; i++) up[i] = i; auto f = [&](int x) { while (up[x] != x) x = up[x] = up[up[x]]; return x; }; int k = 119; for (int i = 0; i < want; i++) { int a = f(blockof[qs[c[i]][0]]); for (int x : qs[c[i]]) { int b = f(blockof[x]); if (a != b) { up[b] = a; k--; } } } return k; };
            auto faces = [&] { static thread_local int seen[360], mark = 0; mark++; int k = 0; for (int i = 0; i < 360; i++) if (blockof[i] && seen[i] != mark) { k++; int x = i; while (seen[x] != mark) { seen[x] = mark; x = on[Q[x]] ? P[x] : B[x]; } } return k; };
            int k = parts(); for (long s = 0; s < 300000; s++, n++) { double temp = 1.0 * pow(0.12, min(1.0, s / 60000.0)); int i = rnd(want), j = want + rnd(c.size() - want); swap(c[i], c[j]); int k2 = parts();
                if (k2 <= k || exp((k - k2) / temp) * 4294967296.0 > g()) { k = k2; on[c[j]] = 0; on[c[i]] = 1; } else { swap(c[i], c[j]); continue; }
                if (k == 1) { unsigned long long z = 0; for (int q = 0; q < want; q++) z ^= key[c[q]]; had.push_back(z); if (had.size() > 4000000) { sort(had.begin(), had.end()); had.erase(unique(had.begin(), had.end()), had.end()); if (had.size() > 3000000) goto out; } h[faces()]++; } } }
        out: lock_guard<mutex> l(m); for (auto &p : h) all[p.first] += p.second; steps += n; sort(had.begin(), had.end()); had.erase(unique(had.begin(), had.end()), had.end()); distinct += had.size(); });
    for (auto &x : th) x.join(); printf("%d Q-sets: steps %.3g, choices that hang together: %ld different (each thread for itself); round blocks:", want, double(steps), distinct); for (auto &p : all) printf(" %d(%ld)", p.first, p.second); printf("\n");
}
