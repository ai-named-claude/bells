// ivin SECONDS SEED THREADS : Grandsire Triples with exactly two singles and as many calls as possible (Stephen Ivin's question, on Richard Pullin's page).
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
    atomic<bool> stop{false}; mutex m; atomic<long> tries{0}; int best = 999; auto t0 = chrono::steady_clock::now(); vector<thread> th;
    for (int t = 0; t < T; t++) th.emplace_back([&, t] { mt19937 g(seed * 1000 + t); auto rnd = [&](int n) { return int(g() % n); }; long n = 0;
        while (!stop) {
            vector<int> c = can; shuffle(c.begin(), c.end(), g); vector<char> on(qs.size(), 0); for (int i = 0; i < want; i++) on[c[i]] = 1;       // the first `want` are plained
            auto count = [&] { static thread_local int seen[360], mark = 0; mark++; int k = 0; for (int i = 0; i < 360; i++) if (blockof[i] && seen[i] != mark) { k++; int x = i; while (seen[x] != mark) { seen[x] = mark; x = on[Q[x]] ? P[x] : B[x]; } } return k; };
            int k = count(); double temp = 1.2;
            for (long s = 0; s < 400000 && !stop; s++, n++) { temp = 1.2 * pow(0.15 / 1.2, s / 400000.0); int i = rnd(want), j = want + rnd(c.size() - want); on[c[i]] = 0; on[c[j]] = 1; int k2 = count();
                if (k2 <= k || exp((k - k2) / temp) * 4294967296.0 > g()) { swap(c[i], c[j]); k = k2; } else { on[c[i]] = 1; on[c[j]] = 0; }
                if (k < best) { lock_guard<mutex> l(m); if (k < best) { best = k; printf("%.1f s: %d blocks\n", chrono::duration<double>(chrono::steady_clock::now() - t0).count(), k); fflush(stdout); } }
                if (k == 1) { lock_guard<mutex> l(m); string s; int x = bl[1][0], y = x; do { bool p = on[Q[y]]; s += p ? 'p' : 'b'; y = p ? P[y] : B[y]; } while (y != x); printf("FOUND %zu leads from ", s.size()); for (int v : rows[x]) printf("%d", v + 1); printf(" without the bob block of 1234567: %s\n", s.c_str()); fflush(stdout); stop = true; break; }
                if (s % 1000 == 0 && chrono::duration<double>(chrono::steady_clock::now() - t0).count() > limit) stop = true; } }
        tries += n; });
    for (auto &x : th) x.join(); printf("steps %.3g, best %d blocks\n", double(tries), best);
}
