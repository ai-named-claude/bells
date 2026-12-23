// ivin_sat SECONDS K SEED : complete version of ivin.cpp. Are there K Q-sets (of 72) whose plaining joins the 119 bob blocks (all but one) into ONE round block?
// Cuts: the bob blocks joined so far by common Q-sets must get a further Q-set that leads out of them. If all 119 hang together but the round block is not one, exactly this choice is forbidden (with its images under the symmetries that keep the block left out).
#include <cadical/cadical.hpp>
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <functional>
#include <map>
#include <set>
#include <vector>
using namespace std; typedef array<int, 7> Row;
static Row change(Row r, const char *stay) { bool s[8] = {}; for (; *stay; stay++) s[*stay - '0'] = true; for (int i = 0; i < 7;) if (s[i + 1]) i++; else { swap(r[i], r[i + 1]); i += 2; } return r; }
static Row lead(Row r, bool bob) { r = change(change(r, "3"), "1"); for (int i = 0; i < 5; i++) r = change(change(r, "7"), "1"); return change(change(r, bob ? "3" : "7"), "1"); }
int P[360], B[360], Q[360], bo[360];
static FILE *logf = 0;   // with CUTS=FILE in the environment the whole formula is written there, one clause a line
int main(int argc, char **argv) {
    if (getenv("CUTS")) logf = fopen(getenv("CUTS"), "w");
    double limit = atof(argv[1]); int K = atoi(argv[2]); map<Row, int> id; vector<Row> rows; Row r = {0, 1, 2, 3, 4, 5, 6}; id[r] = 0; rows.push_back(r);
    for (size_t i = 0; i < rows.size(); i++) for (int b = 0; b < 2; b++) { Row n = lead(rows[i], b); if (!id.count(n)) { id[n] = rows.size(); rows.push_back(n); } (b ? B : P)[i] = id[n]; }
    vector<int> backB(360); for (int i = 0; i < 360; i++) backB[B[i]] = i; fill(Q, Q + 360, -1); fill(bo, bo + 360, -1); vector<vector<int>> qs, bl;
    for (int i = 0; i < 360; i++) if (Q[i] < 0) { vector<int> q; int x = i; while (Q[x] < 0) { Q[x] = qs.size(); q.push_back(x); x = backB[P[x]]; } qs.push_back(q); }
    for (int i = 0; i < 360; i++) if (bo[i] < 0) { vector<int> q; int x = i; while (bo[x] < 0) { bo[x] = bl.size(); q.push_back(x); x = B[x]; } bl.push_back(q); }
    int NQ = qs.size(), NB = bl.size();
    // symmetries: relabellings of the bells 2-7 that keep in-course leads in-course and the left-out block in its place
    set<vector<int>> sym; for (auto &g : rows) { vector<int> im(NQ); bool ok = true; for (int i = 0; i < 360; i++) { Row s; for (int j = 0; j < 7; j++) s[j] = g[rows[i][j]]; int k = id[s]; im[Q[i]] = Q[k]; if (!bo[i] && bo[k]) ok = false; } if (ok) sym.insert(im); }
    printf("Q-sets %d, bob blocks %d, symmetries that keep the left-out block %zu\n", NQ, NB, sym.size());
    CaDiCaL::Solver s; s.set("quiet", 1); s.set("seed", argc > 3 ? atoi(argv[3]) : 0); auto A = [&](int l) { s.add(l); if (logf) fprintf(logf, l ? "%d " : "%d\n", l); }; int nv = NQ;
    for (int x : bl[0]) { A(-Q[x] - 1); A(0); }
    for (int b = 1; b < NB; b++) { for (int x : bl[b]) A(Q[x] + 1); A(0); }
    // at most K: a counter c[i][j] = at least j of the first i
    vector<vector<int>> c(NQ + 1, vector<int>(K + 2, 0)); for (int i = 1; i <= NQ; i++) for (int j = 1; j <= min(i, K + 1); j++) c[i][j] = ++nv;
    for (int i = 1; i <= NQ; i++) for (int j = 1; j <= min(i, K + 1); j++) { if (j <= i - 1) { A(-c[i - 1][j]); A(c[i][j]); A(0); } A(-i); if (j > 1) A(-c[i - 1][j - 1]); A(c[i][j]); A(0); }
    A(-c[NQ][K + 1]); A(0);
    struct T : CaDiCaL::Terminator { chrono::steady_clock::time_point stop; bool terminate() override { return chrono::steady_clock::now() > stop; } } term; auto t0 = chrono::steady_clock::now(); term.stop = t0 + chrono::milliseconds(long(limit * 1000)); s.connect_terminator(&term);
    long rounds = 0, whole = 0, cuts = 0; map<int, long> cyc; set<vector<int>> had; const char *end = "time";
    auto addcut = [&](const vector<int> &q) { for (auto &g : sym) { vector<int> v; for (int x : q) v.push_back(g[x] + 1); sort(v.begin(), v.end()); if (had.insert(v).second) { for (int x : v) A(x); A(0); cuts++; } } };
    while (true) {
        int res = s.solve(); if (res == 20) { end = "IMPOSSIBLE"; break; } if (res != 10) break; rounds++;
        vector<char> on(NQ); int n = 0; for (int q = 0; q < NQ; q++) n += on[q] = s.val(q + 1) > 0;
        vector<int> up(NB); for (int i = 0; i < NB; i++) up[i] = i; function<int(int)> f = [&](int x) { return up[x] == x ? x : up[x] = f(up[x]); };
        for (int q = 0; q < NQ; q++) if (on[q]) for (int x : qs[q]) up[f(bo[x])] = f(bo[qs[q][0]]);
        map<int, vector<int>> comp; for (int b = 1; b < NB; b++) comp[f(b)].push_back(b);
        if (comp.size() > 1) { for (auto &p : comp) if (p.second.size() <= 60) { vector<int> out; for (int q = 0; q < NQ; q++) { int in = 0; for (int x : qs[q]) in += bo[x] && f(bo[x]) == p.first; if (in && in < 5) out.push_back(q); } addcut(out); } continue; }
        whole++; vector<char> seen(360, 0); int k = 0; for (int i = 0; i < 360; i++) if (bo[i] && !seen[i]) { k++; int x = i; while (!seen[x]) { seen[x] = 1; x = on[Q[x]] ? P[x] : B[x]; } } cyc[k]++;
        if (k == 1) { printf("FOUND with %d Q-sets:", n); for (int q = 0; q < NQ; q++) if (on[q]) printf(" %d", q); printf("\n"); end = "FOUND"; break; }
        for (auto &g : sym) { vector<char> z(NQ, 0); for (int q = 0; q < NQ; q++) z[g[q]] = on[q]; for (int q = 0; q < NQ; q++) if (z[q]) A(-q - 1); A(0); }   // more Q-sets of the same kind stay allowed only if one of these goes
    }
    if (logf) fclose(logf);
    printf("K = %d: %s after %.1f s, %ld rounds, %ld cuts, all 119 hanging together %ld times; round blocks then:", K, end, chrono::duration<double>(chrono::steady_clock::now() - t0).count(), rounds, cuts, whole); for (auto &p : cyc) printf(" %d(%ld)", p.first, p.second); printf("\n");
}
