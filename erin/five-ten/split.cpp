// split.cpp : splits a formula into pieces. ./split FILE.cnf MINPIECES SEED > pieces : one piece per line, the literals that are assumed (0 at the end).
// Branches on the variable whose two values both have the most consequences (unit propagation), always the piece with the fewest settled variables next.
// A piece that contradicts itself is dropped; a value that does is replaced by the other one. By Claude, an AI, 30 December 2026. CC0.
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <queue>
#include <random>
#include <vector>
using namespace std; int nv, nc; vector<vector<int>> C; vector<vector<int>> occ; // occ[lit]: clauses with this literal
static inline int L(int x) { return x > 0 ? 2 * x : -2 * x + 1; }
struct St { vector<signed char> v; vector<int> left; vector<char> sat; int n = 0; vector<int> dec; };
bool put(St& s, vector<int> q) { size_t h = 0; while (h < q.size()) { int x = q[h++], a = abs(x), b = x > 0 ? 1 : -1; if (s.v[a] == b) continue; if (s.v[a] == -b) return false; s.v[a] = b; s.n++;
    for (int c : occ[L(x)]) s.sat[c] = 1;
    for (int c : occ[L(-x)]) if (--s.left[c] <= 1 && !s.sat[c]) { if (!s.left[c]) return false; for (int y : C[c]) if (!s.v[abs(y)]) { q.push_back(y); break; } } } return true; }
int main(int c, char** a) { FILE* f = fopen(a[1], "r"); int want = atoi(a[2]); mt19937 g(atoi(a[3])); if (fscanf(f, "p cnf %d %d", &nv, &nc) != 2) return 1; C.resize(nc); occ.resize(2 * nv + 2); for (int i = 0; i < nc; i++) { int x; while (fscanf(f, "%d", &x) == 1 && x) { C[i].push_back(x); occ[L(x)].push_back(i); } }
    St s; s.v.assign(nv + 1, 0); s.left.resize(nc); s.sat.assign(nc, 0); vector<int> u; for (int i = 0; i < nc; i++) { s.left[i] = C[i].size(); if (C[i].size() == 1) u.push_back(C[i][0]); } if (!put(s, u)) { fprintf(stderr, "contradiction at once\n"); return 0; }
    auto cmp = [](const St& x, const St& y) { return x.n > y.n; }; priority_queue<St, vector<St>, decltype(cmp)> Q(cmp); Q.push(s); long dropped = 0; vector<St> full;
    while (!Q.empty() && (int)Q.size() < want) { St t = Q.top(); Q.pop(); bool dead = false, again = true; int best = 0; double bs = -1;
        while (again && !dead) { again = false; best = 0; bs = -1; vector<int> w; for (int i = 1; i <= nv; i++) if (!t.v[i]) w.push_back(i); if (w.empty()) break; shuffle(w.begin(), w.end(), g); // first by the number of short open clauses, then try the best
            vector<pair<double,int>> r; for (int x : w) { double p = 0, m = 0; for (int k : occ[L(x)]) if (!t.sat[k] && t.left[k] == 2) m++; for (int k : occ[L(-x)]) if (!t.sat[k] && t.left[k] == 2) p++; r.push_back({-(p + 1) * (m + 1), x}); } stable_sort(r.begin(), r.end(), [](auto& x, auto& y) { return x.first < y.first; }); if (r.size() > 60) r.resize(60);
            for (auto& [q, x] : r) { if (t.v[x]) continue; St p = t, m = t; bool P = put(p, {x}), M = put(m, {-x}); if (!P && !M) { dead = true; break; } if (!P || !M) { t = P ? p : m; again = true; best = 0; bs = -1; continue; } double z = double(p.n - t.n) * (m.n - t.n) + (p.n + m.n - 2 * t.n) * 0.01; if (z > bs) { bs = z; best = x; } } }
        if (dead) { dropped++; continue; } if (!best) { full.push_back(t); if (t.n < nv) { fprintf(stderr, "?\n"); return 1; } break; }
        for (int x : {best, -best}) { St p = t; if (put(p, {x})) { p.dec.push_back(x); Q.push(p); } } }
    if (!full.empty()) fprintf(stderr, "a solution was met on the way\n");
    fprintf(stderr, "%zu pieces, %ld contradicted themselves\n", Q.size() + full.size(), dropped); for (auto& t : full) { for (int x : t.dec) printf("%d ", x); puts("0"); } while (!Q.empty()) { for (int x : Q.top().dec) printf("%d ", x); puts("0"); Q.pop(); } }
