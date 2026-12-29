// region N D R SECONDS SEED [PLANT] : odd N = 2m+3 bells, D changes in a row must fit. Is a "mixed visit" possible, seen only from the rows near it?
// Sets of separate swaps: T_0 = 1 3 5 .. N-2, T_1 = 1 3 .. N-4 N-1, ..., T_(m+1) = 2 4 .. N-1.
// PLANT=j (1 to m, default m): the way comes into rounds with swap o_(j-1), the odd swap that T_(j-1) has and T_j has not, then uses only swaps of T_j until it leaves with the even swap o_j+1, that T_(j+1) has and T_j has not. If D is large enough every extent must have such a visit (or one backwards).
// PLANT=0: nothing planted (control: must be possible as soon as a course exists).
// Words: README.md says "passing" for "mixed" here and "box" for "coset".
// Region: K = <T_j>, then R times: all cosets of all T_k that meet it. Every row of the region has one change before and one after it. A change that leads out of the region or comes in from outside is free,
// except that its swaps are separate and that the swap counts for the rows inside. Closed rings are not forbidden, except those inside one coset of separate swaps; nothing is assumed about symmetry. So NONE is a proof for all extents, FOUND proves nothing.
#include <cadical/cadical.hpp>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <string>
#include <vector>
#include <algorithm>
using namespace std;
struct Clock : CaDiCaL::Terminator { chrono::steady_clock::time_point end; bool terminate() { return chrono::steady_clock::now() > end; } };
typedef string Row;
int main(int argc, char **v) {
    int n = atoi(v[1]), D = atoi(v[2]), R = atoi(v[3]); double sec = atof(v[4]); int seed = atoi(v[5]); int m = (n-3)/2, plant = argc > 6 ? atoi(v[6]) : m; vector<vector<int>> T; for (int j = 0; j <= m+1; j++) { vector<int> t; for (int o = 1; o <= n-2-2*j; o += 2) t.push_back(o); for (int e = n+1-2*j; e <= n-1; e += 2) t.push_back(e); if ((int)t.size() != m+1) { puts("bad set"); return 1; } T.push_back(t); }
    auto sw = [&](Row r, int i) { swap(r[i-1], r[i]); return r; }; auto app = [&](Row r, int c) { for (int i = 1; i < n; i++) if (c >> i & 1) swap(r[i-1], r[i]); return r; };
    map<Row, int> id; vector<Row> rows; auto put = [&](Row r) { if (id.emplace(r, rows.size()).second) rows.push_back(r); };
    auto coset = [&](Row r, const vector<int> &t) { for (int s = 0; s < 1 << t.size(); s++) { Row q = r; for (int k = 0; k < (int)t.size(); k++) if (s >> k & 1) q = sw(q, t[k]); put(q); } };
    Row e; for (int i = 0; i < n; i++) e += char('1'+i); coset(e, T[plant ? plant : m]); int K = rows.size(); for (int r = 0; r < R; r++) { int a = rows.size(); for (int x = 0; x < a; x++) for (auto &t : T) coset(rows[x], t); }
    int X = rows.size(); vector<int> ch; for (int c = 2; c < 1 << n; c += 2) if (!(c & c << 1)) ch.push_back(c);
    CaDiCaL::Solver s; s.set("seed", seed); int nv = 0; long ncl = 0; auto add = [&](const vector<int> &c) { for (int l : c) s.add(l); s.add(0); ncl++; };
    auto exactly = [&](vector<int> l) { add(l); int p = 0; for (int i = 0; i < (int)l.size(); i++) { int q = ++nv; add({-l[i], q}); if (p) { add({-p, q}); add({-p, -l[i]}); } p = q; } };
    // variables: U(x,i) the change after x uses i, P(x,i) the change before x uses i, Q(x,i,t) swap i was used in one of the last t changes before x (t = 1 .. D-1)
    int u0 = nv; nv += X*n; int p0 = nv; nv += X*n; int q0 = nv; nv += X*n*(D-1); auto U = [&](int x, int i) { return u0+x*n+i; }; auto P = [&](int x, int i) { return p0+x*n+i; }; auto Q = [&](int x, int i, int t) { return q0+(x*n+i)*(D-1)+t; };
    vector<vector<int>> in(X), out(X); struct Ed { int x, y, c, v; }; vector<Ed> E;
    for (int x = 0; x < X; x++) for (int c : ch) { auto it = id.find(app(rows[x], c)); if (it != id.end()) { E.push_back({x, it->second, c, ++nv}); out[x].push_back(nv); in[it->second].push_back(nv); } }
    vector<int> I(X), O(X); for (int x = 0; x < X; x++) { I[x] = ++nv; O[x] = ++nv; out[x].push_back(O[x]); in[x].push_back(I[x]); }
    for (int x = 0; x < X; x++) {
        exactly(out[x]); exactly(in[x]); vector<int> a, b; for (int i = 1; i < n; i++) { a.push_back(U(x, i)); b.push_back(P(x, i)); } add(a); add(b);
        for (int i = 1; i+1 < n; i++) { add({-U(x, i), -U(x, i+1)}); add({-P(x, i), -P(x, i+1)}); }
        // a free change must lead out of the region: forbid the swap sets that stay inside
        for (int c : ch) { if (id.count(app(rows[x], c))) { vector<int> f{-O[x]}, g{-I[x]}; for (int i = 1; i < n; i++) { f.push_back(c >> i & 1 ? -U(x, i) : U(x, i)); g.push_back(c >> i & 1 ? -P(x, i) : P(x, i)); } add(f); add(g); } }
        for (int i = 1; i < n; i++) { add({-P(x, i), Q(x, i, 1)}); for (int t = 1; t < D-1; t++) add({-Q(x, i, t), Q(x, i, t+1)}); if (i > 1) add({-U(x, i-1), -Q(x, i, D-1)}); if (i < n-1) add({-U(x, i+1), -Q(x, i, D-1)}); }
    }
    for (auto &g : E) for (int i = 1; i < n; i++) { bool b = g.c >> i & 1; add({-g.v, b ? U(g.x, i) : -U(g.x, i)}); add({-g.v, b ? P(g.y, i) : -P(g.y, i)}); for (int t = 1; t < D-1; t++) add({-g.v, -Q(g.x, i, t), Q(g.y, i, t+1)}); }
    // No ring inside one coset of separate swaps: for every set A of separate swaps that can't be made larger (the T_k and smaller ones like 2 5), Z(x,k,t) = the last t changes before x all lie in A_k; 2^|A| of them can't be, there are only that many rows in the coset (and the next one would be a repeat).
    vector<int> tm, tM; for (int c : ch) { bool mx = true; for (int i = 1; i < n; i++) if (!(c >> i & 1) && !(c >> (i-1) & 1) && !(c >> (i+1) & 1)) mx = false; if (mx) { tm.push_back(c); tM.push_back(1 << __builtin_popcount(c)); } }
    int KT = tm.size(), M = 1 << (m+1); int z0 = nv; nv += X*KT*M; auto Z = [&](int x, int k, int t) { return z0+(x*KT+k)*M+t; };
    for (int x = 0; x < X; x++) for (int k = 0; k < KT; k++) add({-Z(x, k, tM[k])});
    for (auto &g : E) for (int k = 0; k < KT; k++) if (!(g.c & ~tm[k])) { add({-g.v, Z(g.y, k, 1)}); for (int t = 1; t < tM[k]; t++) add({-g.v, -Z(g.x, k, t), Z(g.y, k, t+1)}); }
    int go = 0; if (plant) { int oj = 2*(m+1-plant)-1; go = oj+1; vector<int> V(K); for (int x = 0; x < K; x++) V[x] = ++nv; add({V[0]}); add({P(0, oj+2)}); auto &t = T[plant]; for (int x = 0; x < K; x++) for (int i = 1; i < n; i++) if (i != go && find(t.begin(), t.end(), i) == t.end()) add({-V[x], -U(x, i)});
        for (auto &g : E) if (g.x < K && !(g.c >> go & 1) && g.y < K) add({-V[g.x], -g.v, V[g.y]});
        // K is left only with swap o_j+1 (the others are forbidden above), and that must come: a ring inside K cannot contain rounds, which is entered with o_(j-1)
    }
    Clock clk; clk.end = chrono::steady_clock::now()+chrono::microseconds((long)(sec*1e6)); s.connect_terminator(&clk); auto t0 = chrono::steady_clock::now(); int r = s.solve(); double el = chrono::duration<double>(chrono::steady_clock::now()-t0).count();
    printf("n %d D %d plant %d R %d rows %d vars %d clauses %ld: %s after %.1f s\n", n, D, plant, R, X, nv, ncl, r == 10 ? "FOUND" : r == 20 ? "NONE" : "out of time", el);
    if (r == 10 && plant) { int x = 0; printf("  visit:"); for (int k = 0; k < 40; k++) { int c = 0; for (int i = 1; i < n; i++) if (s.val(U(x, i)) > 0) c |= 1 << i; printf(" %s", rows[x].c_str()); printf(" -"); for (int i = 1; i < n; i++) if (c >> i & 1) printf("%d", i); printf("-"); if (c >> go & 1) break; auto it = id.find(app(rows[x], c)); if (it == id.end()) break; x = it->second; } puts(""); }
    if (r == 10 && getenv("DUMP")) {          // all pieces of ringing inside the region that meet K: rows and the changes between them; ( ) = comes from or goes to outside
        vector<int> nx(X, -1), pv(X, -1), nc(X, 0); for (auto &g : E) if (s.val(g.v) > 0) nx[g.x] = g.y, pv[g.y] = g.x, nc[g.x] = g.c; auto txt = [&](int c) { string o; for (int i = 1; i < n; i++) if (c >> i & 1) o += char('0'+i); return o; };
        auto get = [&](int x, bool o) { int c = 0; for (int i = 1; i < n; i++) if (s.val(o ? U(x, i) : P(x, i)) > 0) c |= 1 << i; return txt(c); }; vector<char> done(X, 0);
        for (int k = 0; k < X; k++) if (!done[k]) { if (k >= K && !getenv("ALL")) break; int x = k; int g = 0; while (pv[x] >= 0 && g++ < X) x = pv[x]; if (g > X) x = k; bool ring = pv[x] >= 0; int st = x; printf("PIECE %s ", ring ? "ring" : ("("+get(x, 0)+")").c_str()); while (1) { done[x] = 1; printf("%s ", rows[x].c_str()); if (nx[x] < 0) { printf("(%s)", get(x, 1).c_str()); break; } printf("%s ", txt(nc[x]).c_str()); x = nx[x]; if (x == st) break; } puts(""); }
    }
}
