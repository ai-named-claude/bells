// glue IN SECONDS SEED OUT : glue.py in C++. IN (from glue_in.py): the line, the entry rows of the 24-row stretches of the seven-bell extent, those of the special arrangement with their block, the patterns of names of the joins (join9.py). Writes the plan in the form of glue.py.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <random>
#include <set>
#include <string>
#include <vector>
using namespace std; typedef unsigned long long U; typedef array<signed char, 7> Row;
static mt19937_64 g; static string line; static vector<Row> E, S; static vector<int> piece; static int np, co[36][2], num[9][9]; struct Pat { int x, y, nm[3]; }; static vector<array<Pat, 3>> pat;
static U code(const signed char *r) { U u = 0; for (int k = 0; k < 7; k++) u = u<<4 | r[k]; return u; }
struct Course { bool named = false; Row m; U used = 0; vector<U> at; };
struct Join { signed char front[4], beta[5]; int kind, q[3], j[3]; };
struct Cand { signed char front[4], beta[5]; int kind, q, i; };
struct State { Course c[36]; vector<Join> J; int left = 99; };
static int sp;
static void name(State &s, int q, const Row &m) { Course &c = s.c[q]; c.named = true; c.m = m; c.used = 0; c.at.clear(); for (auto &r : q == sp ? S : E) { signed char t[7]; for (int k = 0; k < 7; k++) t[k] = m[r[k]]; c.at.push_back(code(t)); } }
struct Comp { int p[128]; int find(int x) { while (p[x] != x) x = p[x] = p[p[x]]; return x; } };
static int node(int q, int j) { return q == sp ? 40+piece[j] : q; }
static void fill(State &s) {
    Comp u; for (int i = 0; i < 128; i++) u.p[i] = i; for (auto &j : s.J) { int a = u.find(node(j.q[0], j.j[0])); for (int k = 1; k < 3; k++) u.p[u.find(node(j.q[k], j.j[k]))] = a; }
    vector<Cand> C; auto more = [&](int q) { Course &c = s.c[q]; for (size_t i = 0; i < c.at.size(); i++) if (!(c.used>>i & 1)) for (int kind = 0; kind < (int)pat.size(); kind++) for (auto &p : pat[kind]) for (int f = 0; f < 2; f++) { Cand z; z.kind = kind; z.q = q; z.i = i; signed char row[7]; const Row &r = (q == sp ? S : E)[i]; for (int k = 0; k < 7; k++) row[k] = c.m[r[k]]; memcpy(z.front, row, 4); z.beta[p.x] = co[q][f]; z.beta[p.y] = co[q][!f]; for (int k = 0; k < 3; k++) z.beta[p.nm[k]] = row[4+k]; C.push_back(z); } };
    for (int q = 0; q < 36; q++) if (s.c[q].named) more(q);
    vector<char> touched(np, 0); for (auto &j : s.J) for (int k = 0; k < 3; k++) if (j.q[k] == sp) touched[piece[j.j[k]]] = 1;
    while (true) { int bestold = -1, count = 0; Join best; bool fresh[3] = {}; size_t keep = 0;
        for (size_t t = 0; t < C.size(); t++) { Cand z = C[t]; if (s.c[z.q].used>>z.i & 1) continue; Join j; memcpy(j.front, z.front, 4); memcpy(j.beta, z.beta, 5); j.kind = z.kind; bool ok = true; int old = 0, cs[3]; bool nw[3] = {};
            for (int k = 0; k < 3 && ok; k++) { auto &p = pat[z.kind][k]; int q = num[(int)z.beta[p.x]][(int)z.beta[p.y]]; j.q[k] = q; Course &c = s.c[q]; if (q == z.q) j.j[k] = z.i; else if (c.named) { old++; signed char row[7]; memcpy(row, z.front, 4); for (int i = 0; i < 3; i++) row[4+i] = z.beta[p.nm[i]]; U w = code(row); int a = find(c.at.begin(), c.at.end(), w)-c.at.begin(); if (a == (int)c.at.size() || c.used>>a & 1) { ok = false; break; } j.j[k] = a; } else { nw[k] = true; j.j[k] = 0; } cs[k] = u.find(node(q, j.j[k])); }
            if (!ok) continue; if (cs[0] == cs[1] || cs[0] == cs[2] || cs[1] == cs[2]) continue; C[keep++] = z;
            // first every block of the special course gets a join of its own (with two new courses): no join can hold two of them, so left for later they stay over
            if (old == 0 && z.q == sp && !touched[piece[z.i]]) old = 100;
            if (old < bestold) continue; if (old > bestold) { bestold = old; count = 0; } if (g()%++count == 0) { best = j; memcpy(fresh, nw, 3); } }
        C.resize(keep); if (bestold < 0) break;
        for (int k = 0; k < 3; k++) { int q = best.q[k]; if (fresh[k]) { auto &p = pat[best.kind][k]; int j = g()%E.size(); signed char row[7]; memcpy(row, best.front, 4); for (int i = 0; i < 3; i++) row[4+i] = best.beta[p.nm[i]]; Row m; for (int i = 0; i < 7; i++) m[E[j][i]] = row[i]; name(s, q, m); best.j[k] = j; } s.c[q].used |= 1ULL<<best.j[k]; }
        int a = u.find(node(best.q[0], best.j[0])); for (int k = 1; k < 3; k++) u.p[u.find(node(best.q[k], best.j[k]))] = a; s.J.push_back(best); for (int k = 0; k < 3; k++) if (best.q[k] == sp) touched[piece[best.j[k]]] = 1; for (int k = 0; k < 3; k++) if (fresh[k]) more(best.q[k]); }
    set<int> l; for (int q = 0; q < 36; q++) if (q != sp) l.insert(u.find(q)); for (int k = 0; k < np; k++) l.insert(u.find(40+k)); s.left = l.size();
}
static State cut(const State &s, int k) { int n = s.J.size(); vector<char> dead(n, 0); for (int i = 0; i < k && n; i++) dead[g()%n] = 1; int first[36]; fill_n(first, 36, -1); State t; Row id; for (int i = 0; i < 7; i++) id[i] = i; name(t, sp, id);
    for (int i = 0; i < n; i++) { auto &j = s.J[i]; for (int q : j.q) if (q != sp && first[q] >= 0 && dead[first[q]]) dead[i] = 1; for (int q : j.q) if (first[q] < 0) first[q] = i; if (!dead[i]) { t.J.push_back(j); for (int a = 0; a < 3; a++) { int q = j.q[a]; if (!t.c[q].named) name(t, q, s.c[q].m); t.c[q].used |= 1ULL<<j.j[a]; } } } return t; }
int main(int argc, char **v) { ifstream f(v[1]); getline(f, line); int n, m; f >> n; for (int i = 0; i < n; i++) { Row r; int x; for (int k = 0; k < 7; k++) { f >> x; r[k] = x; } E.push_back(r); } f >> m >> np; for (int i = 0; i < m; i++) { Row r; int x; for (int k = 0; k < 7; k++) { f >> x; r[k] = x; } f >> x; piece.push_back(x); S.push_back(r); } { int k; f >> k; pat.resize(k); } for (auto &a : pat) for (auto &p : a) f >> p.x >> p.y >> p.nm[0] >> p.nm[1] >> p.nm[2]; if (!f || m > 63) { puts("bad input"); return 1; }
    int c = 0; for (int a = 0; a < 9; a++) for (int b = a+1; b < 9; b++) { co[c][0] = a; co[c][1] = b; num[a][b] = num[b][a] = c++; } sp = num[7][8]; g.seed(atoi(v[3])); auto end = chrono::steady_clock::now()+chrono::milliseconds((long)(atof(v[2])*1000));
    State none; Row id; for (int i = 0; i < 7; i++) id[i] = i; name(none, sp, id); State now = none; fill(now); long trials = 1, since = 0; int low = now.left; long hist[64] = {};
    while (now.left > 1 && chrono::steady_clock::now() < end) { State t = cut(now, 1+g()%4); fill(t); trials++; since++; hist[t.left]++; if (t.left < low) { low = t.left; since = 0; } if (t.left <= now.left || g()%100 == 0) now = t; if (since > 20000) { now = none; fill(now); since = 0; low = now.left; } }
    printf("trials %ld, left:", trials); for (int i = 0; i < 64; i++) if (hist[i]) printf(" %d(%ld)", i, hist[i]); puts(""); if (now.left > 1) return 2;
    ofstream o(v[4]); while (!line.empty() && isspace(line.back())) line.pop_back(); o << "{'line': '" << line << "', 'names': {"; for (int q = 0; q < 36; q++) { o << "(" << co[q][0] << "," << co[q][1] << "): ("; for (int k = 0; k < 7; k++) o << int(now.c[q].m[k]) << ","; o << "), "; } o << "}, 'joins': ["; for (auto &j : now.J) { o << "(("; for (int k = 0; k < 4; k++) o << int(j.front[k]) << ","; o << "), ("; for (int k = 0; k < 5; k++) o << int(j.beta[k]) << ","; o << "), {"; for (int k = 0; k < 3; k++) o << "(" << co[j.q[k]][0] << "," << co[j.q[k]][1] << "): " << j.j[k] << ", "; o << "}, " << j.kind << "), "; } o << "]}\n"; printf("ONE BLOCK, %zu joins\n", now.J.size()); }
