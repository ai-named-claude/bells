// holt_sat SECONDS K SEED [PART 0..48] : two of Holt's singles (3.14567 for a bob, 7.14567 for a plain lead) instead of ordinary ones. They stay in course, so all 120 bob blocks are in course,
// K of the 72 Q-sets are plained, and what is left must be exactly TWO round blocks that the singles can join. Complete search with added conditions.
// Every block must be touched here; the other case (one bob block untouched, the other 119 in one round block) is ivin_sat.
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
static Row start(Row r) { r = change(change(r, "3"), "1"); for (int i = 0; i < 5; i++) r = change(change(r, "7"), "1"); return r; }
static Row lead(Row r, char c) { r = start(r); switch (c) { case 'p': return change(change(r, "7"), "1"); case 'b': return change(change(r, "3"), "1"); case 'h': return change(change(r, "3"), "14567"); default: return change(change(r, "7"), "14567"); } }
int N[4][360], Q[360], bo[360];
static FILE *logf = 0;   // with CUTS=FILE in the environment the whole formula is written there, one clause a line
int main(int argc, char **argv) {
    if (getenv("CUTS")) logf = fopen(getenv("CUTS"), "w");
    double limit = atof(argv[1]); int K = atoi(argv[2]); map<Row, int> id; vector<Row> rows; Row r0 = {0, 1, 2, 3, 4, 5, 6}; id[r0] = 0; rows.push_back(r0);
    for (size_t i = 0; i < rows.size(); i++) for (char c : {'p', 'b'}) { Row n = lead(rows[i], c); if (!id.count(n)) { id[n] = rows.size(); rows.push_back(n); } }
    if (rows.size() != 360) return 1; for (int i = 0; i < 360; i++) for (int c = 0; c < 4; c++) { Row n = lead(rows[i], "pbhq"[c]); if (!id.count(n)) return 2; N[c][i] = id[n]; }
    int *P = N[0], *B = N[1]; vector<int> backB(360), backP(360); for (int i = 0; i < 360; i++) backB[B[i]] = i, backP[P[i]] = i; fill(Q, Q + 360, -1); fill(bo, bo + 360, -1); vector<vector<int>> qs, bl;
    for (int i = 0; i < 360; i++) if (Q[i] < 0) { vector<int> q; int x = i; while (Q[x] < 0) { Q[x] = qs.size(); q.push_back(x); x = backB[P[x]]; } qs.push_back(q); }
    for (int i = 0; i < 360; i++) if (bo[i] < 0) { vector<int> q; int x = i; while (bo[x] < 0) { bo[x] = bl.size(); q.push_back(x); x = B[x]; } bl.push_back(q); }
    int NQ = qs.size(), NB = bl.size(); set<vector<int>> sym; for (auto &g : rows) { vector<int> im(NQ); for (int i = 0; i < 360; i++) { Row s; for (int j = 0; j < 7; j++) s[j] = g[rows[i][j]]; im[Q[i]] = Q[id[s]]; } if (im[0] == 0) sym.insert(im); }
    CaDiCaL::Solver s; s.set("quiet", 1); s.set("seed", argc > 3 ? atoi(argv[3]) : 0); auto A = [&](int l) { s.add(l); if (logf) fprintf(logf, l ? "%d " : "%d\n", l); }; int nv = NQ;
    A(1); A(0); for (int b = 0; b < NB; b++) { for (int x : bl[b]) A(Q[x] + 1); A(0); }
    vector<vector<int>> c(NQ + 1, vector<int>(K + 2, 0)); for (int i = 1; i <= NQ; i++) for (int j = 1; j <= min(i, K + 1); j++) c[i][j] = ++nv;
    for (int i = 1; i <= NQ; i++) for (int j = 1; j <= min(i, K + 1); j++) { if (j <= i - 1) { A(-c[i - 1][j]); A(c[i][j]); A(0); } A(-i); if (j > 1) A(-c[i - 1][j - 1]); A(c[i][j]); A(0); }
    A(-c[NQ][K + 1]); A(0);
    if (K == 30) {   // 30 Q-sets of five meet the 120 blocks 150 times: Q-sets and blocks as points of a graph, 150 points and 150 lines. In one piece it has one ring, in two pieces two independent ones, so at most three rings. Short ones are counted.
        vector<set<int>> has(NQ); for (int q = 0; q < NQ; q++) for (int x : qs[q]) has[q].insert(bo[x]); auto sh = [&](int a, int b) { vector<int> v; for (int x : has[a]) if (has[b].count(x)) v.push_back(x); return v; };
        vector<vector<int>> ring; for (int a = 0; a < NQ; a++) for (int b = a + 1; b < NQ; b++) { if (sh(a, b).size() > 1) ring.push_back({a, b}); for (int d = b + 1; d < NQ; d++) { bool ok = false; for (int x : sh(a, b)) for (int y : sh(b, d)) for (int z : sh(a, d)) ok |= x != y && y != z && x != z; if (ok) ring.push_back({a, b, d}); } }
        for (int a = 0; a < NQ; a++) for (int b = a + 1; b < NQ; b++) if (!sh(a, b).empty()) for (int d = a + 1; d < NQ; d++) if (d != b && !sh(b, d).empty()) for (int e = b + 1; e < NQ; e++) if (e != d && !sh(d, e).empty()) { bool ok = false; for (int w : sh(a, b)) for (int x : sh(b, d)) for (int y : sh(d, e)) for (int z : sh(e, a)) ok |= set<int>{w, x, y, z}.size() == 4; if (ok) ring.push_back({a, b, d, e}); }
        printf("rings of two, three, four Q-sets: %zu\n", ring.size()); vector<int> last(5, 0); for (auto &r : ring) { int v = ++nv; for (int x : r) A(-x - 1); A(v); A(0); vector<int> now(5); for (int j = 1; j <= 4; j++) now[j] = ++nv; for (int j = 1; j <= 4; j++) { if (last[j]) { A(-last[j]); A(now[j]); A(0); } if (j == 1) { A(-v); A(now[1]); A(0); } else if (last[j - 1]) { A(-v); A(-last[j - 1]); A(now[j]); A(0); } } A(-now[4]); A(0); last = now; }
    }
    int part = argc > 4 ? atoi(argv[4]) : -1; if (part >= 0) {   // split: which of the three Q-sets of a block are plained (7 ways), for two blocks away from Q-set 0 and from each other. All 49 parts together are everything.
        vector<int> two; set<int> used = {0}; for (int b = 0; b < NB && two.size() < 2; b++) { set<int> h; for (int x : bl[b]) h.insert(Q[x]); if (h.size() < 3) continue; bool free = true; for (int q : h) free = free && !used.count(q); if (free) two.push_back(b), used.insert(h.begin(), h.end()); }
        if (two.size() < 2) return 3; int m[2] = {part % 7 + 1, part / 7 + 1}; for (int j = 0; j < 2; j++) { set<int> h; for (int x : bl[two[j]]) h.insert(Q[x]); int i = 0; for (int q : h) { A((m[j] >> i++ & 1) ? q + 1 : -q - 1); A(0); } } }
    struct T : CaDiCaL::Terminator { chrono::steady_clock::time_point stop; bool terminate() override { return chrono::steady_clock::now() > stop; } } term; auto t0 = chrono::steady_clock::now(); term.stop = t0 + chrono::milliseconds(long(limit * 1000)); s.connect_terminator(&term);
    long rounds = 0, whole = 0, cuts = 0; map<int, long> cyc, few; const char *end = "time"; auto image = [&](const vector<int> &v, int sign) { set<vector<int>> had; for (auto &g : sym) { vector<int> w; for (int x : v) w.push_back(g[x]); sort(w.begin(), w.end()); if (had.insert(w).second) { for (int x : w) A(sign * (x + 1)); A(0); cuts++; } } };
    while (true) {
        int res = s.solve(); if (res == 20) { end = "IMPOSSIBLE"; break; } if (res != 10) break; rounds++;
        vector<int> on(NQ), chosen; for (int q = 0; q < NQ; q++) if ((on[q] = s.val(q + 1) > 0)) chosen.push_back(q);
        vector<int> up(NB); for (int i = 0; i < NB; i++) up[i] = i; function<int(int)> f = [&](int x) { return up[x] == x ? x : up[x] = f(up[x]); }; for (int q : chosen) for (int x : qs[q]) up[f(bo[x])] = f(bo[qs[q][0]]);
        map<int, int> size; for (int b = 0; b < NB; b++) size[f(b)]++;
        few[size.size()]++;
        if (size.size() > 2) {   // of any three groups that hang together, one must get a Q-set that leads out of it: taken for the smallest ones
            vector<pair<int, int>> z; for (auto &p : size) z.push_back({p.second, p.first}); sort(z.begin(), z.end());
            for (size_t k = 0; k + 2 < z.size(); k++) { set<int> three = {z[k].second, z[k + 1].second, z[k + 2].second}; vector<int> out; for (int q = 0; q < NQ; q++) { set<int> t; for (int x : qs[q]) t.insert(f(bo[x])); bool some = false; for (int x : t) some |= three.count(x) > 0; if (some && t.size() > 1) out.push_back(q); } image(out, 1); } continue; }
        whole++; vector<int> cy(360, -1); int k = 0; for (int i = 0; i < 360; i++) if (cy[i] < 0) { int x = i; while (cy[x] < 0) { cy[x] = k; x = on[Q[x]] ? P[x] : B[x]; } k++; } cyc[k]++;
        if (k == 2) { int nb = 0, np = 0, first[2] = {-1, -1}; for (int x = 0; x < 360; x++) { int p = on[Q[x]], z = p ? backP[N[3][x]] : backB[N[2][x]]; if (on[Q[z]] == p && cy[x] != cy[z]) { (p ? np : nb)++; if (first[p] < 0) first[p] = x; } }
            if (nb || np) { printf("FOUND with %zu Q-sets, %zu groups; %d places for the singles on bobs, %d on plain leads\n", chosen.size(), size.size(), nb, np);
                for (int p = 0; p < 2; p++) if (first[p] >= 0) { int a = first[p], z = p ? backP[N[3][a]] : backB[N[2][a]]; string out; int x = 0; do { bool h = x == a || x == z; out += on[Q[x]] ? (h ? 'q' : 'p') : (h ? 'h' : 'b'); x = N[(on[Q[x]] ? 0 : 1) + (h ? (on[Q[x]] ? 3 : 1) : 0)][x]; } while (x != 0 && out.size() < 400); printf("%s\n", out.c_str()); }
                end = "FOUND"; break; } }
        if ((int)chosen.size() < K) { printf("fewer Q-sets than K: search a smaller K first\n"); break; } image(chosen, -1);
    }
    if (logf) fclose(logf); printf("K = %d part %d: %s after %.1f s, %ld rounds, %ld cuts, at most two groups %ld times; round blocks then:", K, part, end, chrono::duration<double>(chrono::steady_clock::now() - t0).count(), rounds, cuts, whole); for (auto &p : cyc) printf(" %d(%ld)", p.first, p.second); printf("; groups:"); for (auto &p : few) printf(" %d(%ld)", p.first, p.second); printf("\n");
}
