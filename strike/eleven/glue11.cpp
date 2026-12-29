// glue11 IN SECONDS SEED OUT : joins the 55 courses on eleven bells (as glue9.cpp does it for 36 courses on nine). Each course rings an arrangement on nine bells with quiet stretches at its left end.
// A row of nine at a stretch, seen from the right: four bells in front, three, and the pair behind (it takes no part in the join, but has to be the same two bells in all three courses, in either order).
// IN (glue11_in.py): number of kinds; for each kind the number of stretches and of blocks, then for each stretch 4 + 3 + 2 symbols and its block; number of special courses, for each the pair and the kind (all others: kind 0, one block); then the patterns of the names.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <map>
#include <random>
#include <set>
#include <string>
#include <vector>
using namespace std; typedef unsigned long long u64; typedef array<signed char, 9> Row; const int NC = 55;
static mt19937_64 g; static int K, np, sp, co[NC][2], num[11][11], kd[NC], base[NC]; static vector<vector<Row>> T; static vector<vector<int>> pc; static vector<int> nb; struct Pat { int x, y, nm[3]; }; static vector<array<Pat, 3>> pat;
static inline u64 code(const signed char *r) { u64 u = 0; for (int k = 0; k < 7; k++) u = u<<4 | r[k]; return u<<8 | (r[7] < r[8] ? r[7]<<4 | r[8] : r[8]<<4 | r[7]); }
static inline int hs(u64 c) { return c*0x9E3779B97F4A7C15ULL >> 56; }
static inline u64 ends(u64 c) { return c>>20<<8 | (c & 255); } // the four in front and the pair behind
struct Course { bool named = false; Row m; unsigned long long used = 0; int n = 0; u64 at[42]; unsigned long long filt[4], front[4]; int find(u64 c) const { int h = hs(c); if (!(filt[h>>6]>>(h&63) & 1)) return -1; for (int i = 0; i < n; i++) if (at[i] == c) return i; return -1; } };
struct Join { signed char front[4], beta[5], far[2]; signed char kind, q[3], j[3]; }; // j = -1: not known
struct State { Course c[NC]; vector<Join> J, pairs, full; int left = 99; };
struct Comp { int p[256]; Comp() { for (int i = 0; i < 256; i++) p[i] = i; } int find(int x) { while (p[x] != x) x = p[x] = p[p[x]]; return x; } };
static inline int node(int q, int j) { return base[q] ? base[q]+pc[kd[q]][j] : q; }
static inline void complete(Join &z, int k0) { for (int k = 0; k < 3; k++) if (k != k0) { auto &p = pat[z.kind][k]; z.q[k] = num[(int)z.beta[p.x]][(int)z.beta[p.y]]; } }
static inline Join cand(const State &s, int q, int i, int kind, int k0, int f) { Join z; z.kind = kind; auto &p = pat[kind][k0]; const Row &r = T[kd[q]][i], &m = s.c[q].m; for (int k = 0; k < 4; k++) z.front[k] = m[r[k]]; z.far[0] = m[r[7]]; z.far[1] = m[r[8]]; z.beta[p.x] = co[q][f]; z.beta[p.y] = co[q][!f]; for (int k = 0; k < 3; k++) z.beta[p.nm[k]] = m[r[4+k]]; z.j[0] = z.j[1] = z.j[2] = -1; z.q[k0] = q; z.j[k0] = i; complete(z, k0); return z; }
static inline u64 want(const Join &z, int k) { auto &p = pat[z.kind][k]; signed char row[9]; memcpy(row, z.front, 4); for (int i = 0; i < 3; i++) row[4+i] = z.beta[p.nm[i]]; row[7] = z.far[0]; row[8] = z.far[1]; return code(row); }
static void name(State &s, int q, const Row &m, bool look = true) {
    Course &c = s.c[q]; c.named = true; c.m = m; c.used = 0; auto &E = T[kd[q]]; c.n = E.size(); memset(c.filt, 0, sizeof c.filt); memset(c.front, 0, sizeof c.front); for (int i = 0; i < c.n; i++) { signed char t[9]; for (int k = 0; k < 9; k++) t[k] = m[E[i][k]]; c.at[i] = code(t); int h = hs(c.at[i]); c.filt[h>>6] |= 1ULL<<(h&63); h = hs(ends(c.at[i])); c.front[h>>6] |= 1ULL<<(h&63); }
    if (!look) return;
    // a partner has the same first four bells and shares one of the pair's bells and one of the three: only six courses to ask
    for (int i = 0; i < c.n; i++) { int h = hs(ends(c.at[i])); bool any = false; for (int e = 4; e < 7 && !any; e++) for (int a : {co[q][0], co[q][1]}) { const Course &d = s.c[num[a][(int)m[E[i][e]]]]; if (d.named && d.front[h>>6]>>(h&63) & 1) any = true; } if (!any) continue;
      for (int kind = 0; kind < (int)pat.size(); kind++) for (int k0 = 0; k0 < 3; k0++) for (int f = 0; f < 2; f++) { Join z = cand(s, q, i, kind, k0, f); int hit = 0; for (int k = 0; k < 3; k++) if (k != k0 && s.c[(int)z.q[k]].named) { int a = s.c[(int)z.q[k]].find(want(z, k)); if (a >= 0) { z.j[k] = a; hit++; } }
        if (hit == 2) { s.full.push_back(z); for (int k = 0; k < 3; k++) if (k != k0) { Join y = z; y.j[k] = -1; s.pairs.push_back(y); } } else if (hit == 1) s.pairs.push_back(z); } }
}
static int third[16][3]; // place (0..2) of the bell c that the two other courses of the join have in common
static int open_(const State &s, int q) { int o = 0; for (int c = 0; c < 11; c++) if (c != co[q][0] && c != co[q][1] && !s.c[num[co[q][0]][c]].named && !s.c[num[co[q][1]][c]].named) o |= 1<<c; return o; }
static bool clash(const State &s, const Join &z) { for (int k = 0; k < 3; k++) if (z.j[k] >= 0 && s.c[(int)z.q[k]].used>>z.j[k] & 1) return true; return false; }
static void fill(State &s) {
    Comp u; vector<char> touched(np, 0); auto unite = [&](const Join &j) { int a = u.find(node(j.q[0], j.j[0])); for (int k = 0; k < 3; k++) { u.p[u.find(node(j.q[k], j.j[k]))] = a; if (base[(int)j.q[k]]) touched[node(j.q[k], j.j[k])-NC] = 1; } }; for (auto &j : s.J) unite(j);
    // courses are joined only if all three blocks are different; a course without names is a block of its own
    while (true) { Join best; int count = 0; bool found = false;
        // 1. blocks of special courses without a join: a join with two courses that have no names
        { int w[4]; for (int q = 0; q < NC; q++) if (base[q] && s.c[q].named) { int o = open_(s, q); if (o) for (int i = 0; i < s.c[q].n; i++) if (!touched[node(q, i)-NC] && !(s.c[q].used>>i & 1)) { const Row &r = T[kd[q]][i], &m = s.c[q].m; if (!(o & (1<<m[r[4]] | 1<<m[r[5]] | 1<<m[r[6]]))) continue; for (int kind = 0; kind < (int)pat.size(); kind++) for (int k0 = 0; k0 < 3; k0++) if (o>>m[r[4+third[kind][k0]]] & 1 && g()%++count == 0) w[0] = q, w[1] = i, w[2] = kind, w[3] = k0, found = true; } } if (found) best = cand(s, w[0], w[1], w[2], w[3], g()&1); }
        // 2. all three fit
        if (!found) for (auto &z : s.full) { if (clash(s, z)) continue; int a = u.find(node(z.q[0], z.j[0])), b = u.find(node(z.q[1], z.j[1])), c = u.find(node(z.q[2], z.j[2])); if (a == b || a == c || b == c) continue; if (g()%++count == 0) best = z, found = true; }
        // 3. two fit, the third has no names
        if (!found) for (auto &z : s.pairs) { int o = z.j[0] < 0 ? 0 : z.j[1] < 0 ? 1 : 2; if (s.c[(int)z.q[o]].named || clash(s, z)) continue; int x = (o+1)%3, y = (o+2)%3; if (u.find(node(z.q[x], z.j[x])) == u.find(node(z.q[y], z.j[y]))) continue; if (g()%++count == 0) best = z, found = true; }
        // 4. two courses without names
        if (!found) { int nm[NC], o[NC], n = 0; for (int q = 0; q < NC; q++) if (s.c[q].named && (o[n] = open_(s, q))) nm[n++] = q; auto test = [&](int a, int i, int kind, int k0) { const Course &d = s.c[nm[a]]; return !(d.used>>i & 1) && o[a]>>d.m[T[kd[nm[a]]][i][4+third[kind][k0]]] & 1; }; int w[4];
            for (int t = 0; t < 200 && n && !found; t++) { int a = g()%n; w[0] = a; w[1] = g()%s.c[nm[a]].n; w[2] = g()%pat.size(); w[3] = g()%3; found = test(w[0], w[1], w[2], w[3]); }
            if (!found) for (int a = 0; a < n; a++) for (int i = 0; i < s.c[nm[a]].n; i++) for (int kind = 0; kind < (int)pat.size(); kind++) for (int k0 = 0; k0 < 3; k0++) if (test(a, i, kind, k0) && g()%++count == 0) w[0] = a, w[1] = i, w[2] = kind, w[3] = k0, found = true;
            if (found) best = cand(s, nm[w[0]], w[1], w[2], w[3], g()&1); }
        if (!found) break;
        bool fresh[3]; for (int k = 0; k < 3; k++) fresh[k] = best.j[k] < 0;
        Row nw[3]; for (int k = 0; k < 3; k++) if (fresh[k]) { int q = best.q[k]; auto &p = pat[best.kind][k]; auto &E = T[kd[q]]; int j = g()%E.size(); signed char row[9]; memcpy(row, best.front, 4); for (int i = 0; i < 3; i++) row[4+i] = best.beta[p.nm[i]]; int f = g()&1; row[7] = best.far[f]; row[8] = best.far[!f]; for (int i = 0; i < 9; i++) nw[k][E[j][i]] = row[i]; best.j[k] = j; }
        for (int k = 0; k < 3; k++) if (fresh[k]) name(s, best.q[k], nw[k]);
        for (int k = 0; k < 3; k++) s.c[(int)best.q[k]].used |= 1ULL<<best.j[k];
        unite(best); s.J.push_back(best); }
    set<int> l; for (int q = 0; q < NC; q++) if (!base[q]) l.insert(u.find(q)); for (int k = 0; k < np; k++) l.insert(u.find(NC+k)); s.left = l.size();
}
static void cut(State &t, const State &s, int k) { int n = s.J.size(); static vector<char> dead; dead.assign(n, 0); for (int i = 0; i < k && n; i++) dead[g()%n] = 1; int first[NC]; fill_n(first, NC, -1); bool stay[NC] = {}; stay[sp] = true; t.J.clear(); t.pairs.clear(); t.full.clear();
    for (int i = 0; i < n; i++) { auto &j = s.J[i]; for (int q : j.q) if (q != sp && first[q] >= 0 && dead[first[q]]) dead[i] = 1; for (int q : j.q) if (first[q] < 0) first[q] = i; if (!dead[i]) { t.J.push_back(j); for (int q : j.q) stay[q] = true; } }
    for (int q = 0; q < NC; q++) { if (stay[q]) { t.c[q] = s.c[q]; t.c[q].used = 0; } else t.c[q].named = false; } for (auto &j : t.J) for (int a = 0; a < 3; a++) t.c[(int)j.q[a]].used |= 1ULL<<j.j[a];
    for (auto &z : s.pairs) { bool ok = true; for (int a = 0; a < 3; a++) if (z.j[a] >= 0 && !stay[(int)z.q[a]]) ok = false; if (ok) t.pairs.push_back(z); } for (auto &z : s.full) if (stay[(int)z.q[0]] && stay[(int)z.q[1]] && stay[(int)z.q[2]]) t.full.push_back(z); }
int main(int argc, char **v) { int c = 0; for (int a = 0; a < 11; a++) for (int b = a+1; b < 11; b++) { co[c][0] = a; co[c][1] = b; num[a][b] = num[b][a] = c++; }
    ifstream f(v[1]); f >> K; T.resize(K); pc.resize(K); nb.resize(K); for (int k = 0; k < K; k++) { int n; f >> n >> nb[k]; if (n > 42) { puts("too many stretches"); return 1; } for (int i = 0; i < n; i++) { Row r; int x; for (int e = 0; e < 9; e++) { f >> x; r[e] = x; } f >> x; T[k].push_back(r); pc[k].push_back(x); } }
    { int n; f >> n; np = 0; sp = num[9][10]; for (int i = 0; i < n; i++) { int a, b, k; f >> a >> b >> k; int q = num[a][b]; kd[q] = k; base[q] = NC+np; np += nb[k]; if (i == 0) sp = q; } if (NC+np > 256) return 1; } { int k; f >> k; pat.resize(k); } for (auto &a : pat) for (auto &p : a) f >> p.x >> p.y >> p.nm[0] >> p.nm[1] >> p.nm[2]; if (!f) { puts("bad input"); return 1; }
    for (int k = 0; k < (int)pat.size(); k++) for (int a = 0; a < 3; a++) { auto &p = pat[k][(a+1)%3], &q = pat[k][(a+2)%3]; int c = p.x == q.x || p.x == q.y ? p.x : p.y; third[k][a] = -1; for (int i = 0; i < 3; i++) if (pat[k][a].nm[i] == c) third[k][a] = i; if (third[k][a] < 0) { puts("bad patterns"); return 1; } }
    g.seed(atoi(v[3])); auto end = chrono::steady_clock::now()+chrono::milliseconds((long)(atof(v[2])*1000)); int R = getenv("R") ? atoi(getenv("R")) : 5000;
    State none; Row id; { int e = 0; for (int b = 0; b < 11; b++) if (b != co[sp][0] && b != co[sp][1]) id[e++] = b; } name(none, sp, id); State now = none, t; fill(now); long trials = 1, since = 0; int low = now.left; map<int, long> hist; hist[now.left]++;
    while (now.left > 1 && chrono::steady_clock::now() < end) { cut(t, now, 1+g()%4); fill(t); trials++; since++; hist[t.left]++; if (t.left < low) { low = t.left; since = 0; } if (t.left <= now.left) swap(now, t); if (since > R) { now = none; fill(now); since = 0; low = now.left; } }
    printf("trials %ld, left:", trials); for (auto &[i, h] : hist) printf(" %d(%ld)", i, h); puts(""); if (now.left > 1) return 2;
    ofstream o(v[4]); o << "{'names': {"; for (int q = 0; q < NC; q++) { o << "(" << co[q][0] << "," << co[q][1] << "): ("; for (int k = 0; k < 9; k++) o << int(now.c[q].m[k]) << ","; o << "), "; } o << "}, 'joins': ["; for (auto &j : now.J) { o << "(("; for (int k = 0; k < 4; k++) o << int(j.front[k]) << ","; o << "), ("; for (int k = 0; k < 5; k++) o << int(j.beta[k]) << ","; o << "), {"; for (int k = 0; k < 3; k++) o << "(" << co[(int)j.q[k]][0] << "," << co[(int)j.q[k]][1] << "): " << int(j.j[k]) << ", "; o << "}, " << int(j.kind) << "), "; } o << "]}\n"; printf("ONE BLOCK, %zu joins\n", now.J.size()); }
