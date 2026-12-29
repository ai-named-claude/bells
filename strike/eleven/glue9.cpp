// glue9 IN SECONDS SEED OUT [BLOCKS] : joins the 36 courses on nine bells three at a time, so that one round block is left. IN: from glue9_in.py. A search by chance: take back one to four joins and all that hang on them, join again as long as it goes, keep the result if it is not worse.
// A course that gets names is compared once with all courses that have names already. All pairs of matching stretches are kept (pairs: a join for which two courses fit and the third is given), and the joins in which all three fit (full). Taking joins back only removes entries.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <random>
#include <set>
#include <string>
#include <vector>
using namespace std; typedef unsigned u32; typedef array<signed char, 7> Row;
static mt19937_64 g; static int K, np, sp, co[36][2], num[9][9], kd[36]; static vector<vector<Row>> T; static vector<vector<int>> pc; static vector<int> bs; struct Pat { int x, y, nm[3]; }; static vector<array<Pat, 3>> pat;
static inline u32 code(const signed char *r) { u32 u = 0; for (int k = 0; k < 7; k++) u = u<<4 | r[k]; return u; }
static inline int hs(u32 c) { return c*2654435761u >> 24; }
struct Course { bool named = false; Row m; unsigned long long used = 0; int n = 0; u32 at[42]; unsigned long long filt[4], front[4]; int find(u32 c) const { int h = hs(c); if (!(filt[h>>6]>>(h&63) & 1)) return -1; for (int i = 0; i < n; i++) if (at[i] == c) return i; return -1; } };
struct Join { signed char front[4], beta[5]; signed char kind, q[3], j[3]; }; // j = -1: not known
struct State { Course c[36]; vector<Join> J, pairs, full; int left = 99; };
struct Comp { int p[128]; Comp() { for (int i = 0; i < 128; i++) p[i] = i; } int find(int x) { while (p[x] != x) x = p[x] = p[p[x]]; return x; } };
static inline int node(int q, int j) { return kd[q] ? 40+bs[kd[q]]+pc[kd[q]][j] : q; }
static inline void complete(Join &z, int k0) { for (int k = 0; k < 3; k++) if (k != k0) { auto &p = pat[z.kind][k]; z.q[k] = num[(int)z.beta[p.x]][(int)z.beta[p.y]]; } }
static inline Join cand(const State &s, int q, int i, int kind, int k0, int f) { Join z; z.kind = kind; auto &p = pat[kind][k0]; const Row &r = T[kd[q]][i], &m = s.c[q].m; for (int k = 0; k < 4; k++) z.front[k] = m[r[k]]; z.beta[p.x] = co[q][f]; z.beta[p.y] = co[q][!f]; for (int k = 0; k < 3; k++) z.beta[p.nm[k]] = m[r[4+k]]; z.j[0] = z.j[1] = z.j[2] = -1; z.q[k0] = q; z.j[k0] = i; complete(z, k0); return z; }
static inline u32 want(const Join &z, int k) { auto &p = pat[z.kind][k]; signed char row[7]; memcpy(row, z.front, 4); for (int i = 0; i < 3; i++) row[4+i] = z.beta[p.nm[i]]; return code(row); }
static void name(State &s, int q, const Row &m, bool look = true) {
    Course &c = s.c[q]; c.named = true; c.m = m; c.used = 0; auto &E = T[kd[q]]; c.n = E.size(); memset(c.filt, 0, sizeof c.filt); memset(c.front, 0, sizeof c.front); for (int i = 0; i < c.n; i++) { signed char t[7]; for (int k = 0; k < 7; k++) t[k] = m[E[i][k]]; c.at[i] = code(t); int h = hs(c.at[i]); c.filt[h>>6] |= 1ULL<<(h&63); h = hs(c.at[i]>>12); c.front[h>>6] |= 1ULL<<(h&63); }
    if (!look) return;
    // a partner has the same first four bells and shares one of the pair's bells and one of the three: only six courses to ask
    for (int i = 0; i < c.n; i++) { int h = hs(c.at[i]>>12); bool any = false; for (int e = 4; e < 7 && !any; e++) for (int a : {co[q][0], co[q][1]}) { const Course &d = s.c[num[a][(int)m[E[i][e]]]]; if (d.named && d.front[h>>6]>>(h&63) & 1) any = true; } if (!any) continue;
      for (int kind = 0; kind < (int)pat.size(); kind++) for (int k0 = 0; k0 < 3; k0++) for (int f = 0; f < 2; f++) { Join z = cand(s, q, i, kind, k0, f); int hit = 0; for (int k = 0; k < 3; k++) if (k != k0 && s.c[(int)z.q[k]].named) { int a = s.c[(int)z.q[k]].find(want(z, k)); if (a >= 0) { z.j[k] = a; hit++; } }
        if (hit == 2) { s.full.push_back(z); for (int k = 0; k < 3; k++) if (k != k0) { Join y = z; y.j[k] = -1; s.pairs.push_back(y); } } else if (hit == 1) s.pairs.push_back(z); } }
}
static int third[16][3]; // place (0..2) of the bell c that the two other courses of the join have in common
static int open_(const State &s, int q) { int o = 0; for (int c = 0; c < 9; c++) if (c != co[q][0] && c != co[q][1] && !s.c[num[co[q][0]][c]].named && !s.c[num[co[q][1]][c]].named) o |= 1<<c; return o; }
static bool clash(const State &s, const Join &z) { for (int k = 0; k < 3; k++) if (z.j[k] >= 0 && s.c[(int)z.q[k]].used>>z.j[k] & 1) return true; return false; }
static void fill(State &s) {
    Comp u; vector<char> touched(np, 0); auto unite = [&](const Join &j) { int a = u.find(node(j.q[0], j.j[0])); for (int k = 0; k < 3; k++) { u.p[u.find(node(j.q[k], j.j[k]))] = a; if (kd[(int)j.q[k]]) touched[node(j.q[k], j.j[k])-40] = 1; } }; for (auto &j : s.J) unite(j);
    // courses are joined only if all three blocks are different; a course without names is a block of its own
    while (true) { Join best; int count = 0; bool found = false;
        // 1. blocks of special courses without a join: a join with two courses that have no names
        { int w[4]; for (int q = 0; q < 36; q++) if (kd[q] && s.c[q].named) { int o = open_(s, q); if (o) for (int i = 0; i < s.c[q].n; i++) if (!touched[node(q, i)-40] && !(s.c[q].used>>i & 1)) { const Row &r = T[kd[q]][i], &m = s.c[q].m; if (!(o & (1<<m[r[4]] | 1<<m[r[5]] | 1<<m[r[6]]))) continue; for (int kind = 0; kind < (int)pat.size(); kind++) for (int k0 = 0; k0 < 3; k0++) if (o>>m[r[4+third[kind][k0]]] & 1 && g()%++count == 0) w[0] = q, w[1] = i, w[2] = kind, w[3] = k0, found = true; } } if (found) best = cand(s, w[0], w[1], w[2], w[3], g()&1); }
        // 2. all three fit
        if (!found) for (auto &z : s.full) { if (clash(s, z)) continue; int a = u.find(node(z.q[0], z.j[0])), b = u.find(node(z.q[1], z.j[1])), c = u.find(node(z.q[2], z.j[2])); if (a == b || a == c || b == c) continue; if (g()%++count == 0) best = z, found = true; }
        // 3. two fit, the third has no names
        if (!found) for (auto &z : s.pairs) { int o = z.j[0] < 0 ? 0 : z.j[1] < 0 ? 1 : 2; if (s.c[(int)z.q[o]].named || clash(s, z)) continue; int x = (o+1)%3, y = (o+2)%3; if (u.find(node(z.q[x], z.j[x])) == u.find(node(z.q[y], z.j[y]))) continue; if (g()%++count == 0) best = z, found = true; }
        // 4. two courses without names
        if (!found) { int nm[36], o[36], n = 0; for (int q = 0; q < 36; q++) if (s.c[q].named && (o[n] = open_(s, q))) nm[n++] = q; auto test = [&](int a, int i, int kind, int k0) { const Course &d = s.c[nm[a]]; return !(d.used>>i & 1) && o[a]>>d.m[T[kd[nm[a]]][i][4+third[kind][k0]]] & 1; }; int w[4];
            for (int t = 0; t < 200 && n && !found; t++) { int a = g()%n; w[0] = a; w[1] = g()%s.c[nm[a]].n; w[2] = g()%pat.size(); w[3] = g()%3; found = test(w[0], w[1], w[2], w[3]); }
            if (!found) for (int a = 0; a < n; a++) for (int i = 0; i < s.c[nm[a]].n; i++) for (int kind = 0; kind < (int)pat.size(); kind++) for (int k0 = 0; k0 < 3; k0++) if (test(a, i, kind, k0) && g()%++count == 0) w[0] = a, w[1] = i, w[2] = kind, w[3] = k0, found = true;
            if (found) best = cand(s, nm[w[0]], w[1], w[2], w[3], g()&1); }
        if (!found) break;
        bool fresh[3]; for (int k = 0; k < 3; k++) fresh[k] = best.j[k] < 0;
        Row nw[3]; for (int k = 0; k < 3; k++) if (fresh[k]) { int q = best.q[k]; auto &p = pat[best.kind][k]; auto &E = T[kd[q]]; int j = g()%E.size(); signed char row[7]; memcpy(row, best.front, 4); for (int i = 0; i < 3; i++) row[4+i] = best.beta[p.nm[i]]; for (int i = 0; i < 7; i++) nw[k][E[j][i]] = row[i]; best.j[k] = j; }
        for (int k = 0; k < 3; k++) if (fresh[k]) name(s, best.q[k], nw[k]);
        for (int k = 0; k < 3; k++) s.c[(int)best.q[k]].used |= 1ULL<<best.j[k];
        unite(best); s.J.push_back(best); }
    set<int> l; for (int q = 0; q < 36; q++) if (!kd[q]) l.insert(u.find(q)); for (int k = 0; k < np; k++) l.insert(u.find(40+k)); s.left = l.size();
}
static void cut(State &t, const State &s, int k) { int n = s.J.size(); static vector<char> dead; dead.assign(n, 0); for (int i = 0; i < k && n; i++) dead[g()%n] = 1; int first[36]; fill_n(first, 36, -1); bool stay[36] = {}; stay[sp] = true; t.J.clear(); t.pairs.clear(); t.full.clear();
    for (int i = 0; i < n; i++) { auto &j = s.J[i]; for (int q : j.q) if (q != sp && first[q] >= 0 && dead[first[q]]) dead[i] = 1; for (int q : j.q) if (first[q] < 0) first[q] = i; if (!dead[i]) { t.J.push_back(j); for (int q : j.q) stay[q] = true; } }
    for (int q = 0; q < 36; q++) { if (stay[q]) { t.c[q] = s.c[q]; t.c[q].used = 0; } else t.c[q].named = false; } for (auto &j : t.J) for (int a = 0; a < 3; a++) t.c[(int)j.q[a]].used |= 1ULL<<j.j[a];
    for (auto &z : s.pairs) { bool ok = true; for (int a = 0; a < 3; a++) if (z.j[a] >= 0 && !stay[(int)z.q[a]]) ok = false; if (ok) t.pairs.push_back(z); } for (auto &z : s.full) if (stay[(int)z.q[0]] && stay[(int)z.q[1]] && stay[(int)z.q[2]]) t.full.push_back(z); }
// BLOCKS = 3: a plan with three blocks is enough, if each of them has a block of the kinds 2, 3, .. (those with stretches at the left end) and one of them has blocks of two such kinds
static bool good3(const State &s) { if (s.left != 3) return false; Comp u; for (auto &j : s.J) { int a = u.find(node(j.q[0], j.j[0])); for (int k = 1; k < 3; k++) u.p[u.find(node(j.q[k], j.j[k]))] = a; } int kinds[128] = {}; for (int k = 2; k < K; k++) for (int b = bs[k]; b < (k+1 < K ? bs[k+1] : np); b++) kinds[u.find(40+b)] |= 1<<k; int n = 0; bool two = false; for (int m : kinds) if (m) { n++; if (__builtin_popcount(m) > 1) two = true; } return n == 3 && two; }
int main(int argc, char **v) { int c = 0; for (int a = 0; a < 9; a++) for (int b = a+1; b < 9; b++) { co[c][0] = a; co[c][1] = b; num[a][b] = num[b][a] = c++; }
    ifstream f(v[1]); f >> K; T.resize(K); pc.resize(K); bs.assign(K, 0); np = 0; for (int k = 0; k < K; k++) { int n, b; f >> n >> b; if (n > 42) { puts("too many stretches"); return 1; } if (k) { bs[k] = np; np += b; } for (int i = 0; i < n; i++) { Row r; int x; for (int e = 0; e < 7; e++) { f >> x; r[e] = x; } f >> x; T[k].push_back(r); pc[k].push_back(x); } }
    for (int k = 1; k < K; k++) { int a, b; f >> a >> b; kd[num[a][b]] = k; if (k == 1) sp = num[a][b]; } { int k; f >> k; pat.resize(k); } for (auto &a : pat) for (auto &p : a) f >> p.x >> p.y >> p.nm[0] >> p.nm[1] >> p.nm[2]; if (!f) { puts("bad input"); return 1; }
    for (int k = 0; k < (int)pat.size(); k++) for (int a = 0; a < 3; a++) { auto &p = pat[k][(a+1)%3], &q = pat[k][(a+2)%3]; int c = p.x == q.x || p.x == q.y ? p.x : p.y; third[k][a] = -1; for (int i = 0; i < 3; i++) if (pat[k][a].nm[i] == c) third[k][a] = i; if (third[k][a] < 0) { puts("bad patterns"); return 1; } }
    g.seed(atoi(v[3])); auto end = chrono::steady_clock::now()+chrono::milliseconds((long)(atof(v[2])*1000)); int R = getenv("R") ? atoi(getenv("R")) : 20000;
    State none; Row id; for (int i = 0; i < 7; i++) id[i] = i; name(none, sp, id); State now = none, t; fill(now); long trials = 1, since = 0; int low = now.left; long hist[128] = {}; bool three = argc > 5 && atoi(v[5]) == 3, found = now.left == 1;
    while (!found && ((trials & 63) || chrono::steady_clock::now() < end)) { cut(t, now, 1+g()%4); fill(t); trials++; since++; hist[t.left]++; if (t.left < low) { low = t.left; since = 0; } if (t.left <= now.left) swap(now, t); found = now.left == 1 || (three && good3(now)); if (!found && since > R) { now = none; fill(now); since = 0; low = now.left; } }
    printf("trials %ld, left:", trials); for (int i = 0; i < 128; i++) if (hist[i]) printf(" %d(%ld)", i, hist[i]); puts(""); if (!found) return 2;
    ofstream o(v[4]); o << "{'names': {"; for (int q = 0; q < 36; q++) { o << "(" << co[q][0] << "," << co[q][1] << "): ("; for (int k = 0; k < 7; k++) o << int(now.c[q].m[k]) << ","; o << "), "; } o << "}, 'joins': ["; for (auto &j : now.J) { o << "(("; for (int k = 0; k < 4; k++) o << int(j.front[k]) << ","; o << "), ("; for (int k = 0; k < 5; k++) o << int(j.beta[k]) << ","; o << "), {"; for (int k = 0; k < 3; k++) o << "(" << co[(int)j.q[k]][0] << "," << co[(int)j.q[k]][1] << "): " << int(j.j[k]) << ", "; o << "}, " << int(j.kind) << "), "; } o << "]}\n"; printf("%d BLOCK(S), %zu joins\n", now.left, now.J.size()); }
