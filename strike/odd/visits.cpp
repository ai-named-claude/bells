// visits N S J R SECONDS SEED : odd N = 2m+3 bells, D = 2^m - S with D > 3/4 * 2^m (so S < 2^(m-2)). Only the skeleton of an extent, no single changes.
// T_j = odd swaps up to o_j = 2(m+1-j)-1 and even swaps from o_j+3 on (j = 0..m+1); q_j = T_j without o_j = T_(j+1) without o_j+1 (j = 0..m).
// Words: README.md says "passing" for "mixed" here, "box" for "coset", Q for <q_j>. This program takes Lemmas 1 to 3 of README.md for granted and tests Lemma 4 and the count.
// Facts used (proved in README.md): the ringing is a ring of visits. A visit of type j lies in one coset K of <T_j>, and no K has two. It begins and ends with a bridge; a bridge lies in a coset H of <q_j>, fills it but for at most S rows, no H has two, and belongs to one visit of type j and one of type j+1.
// So: K visited <=> exactly two of its four halves (cosets of q_(j-1) and of q_j) have a bridge. "Mixed" = one of each kind; then the visit is the union of the two bridges (they overlap in time). Not mixed: rows between the bridges are possible.
// A row that lies in visits of type j and j' > j lies in the visits and bridges of all types in between. Every row lies in a visit.
// Planted: a mixed visit of type J at rounds. Region: R times all cosets of all T_k from there on. NONE = no extent with this D has a mixed visit of type J (and every extent needs one for each J = 1..m).
#include <cadical/cadical.hpp>
#include <chrono>
#include <cstdio>
#include <map>
#include <string>
#include <vector>
#include <algorithm>
using namespace std;
struct Clock : CaDiCaL::Terminator { chrono::steady_clock::time_point end; bool terminate() { return chrono::steady_clock::now() > end; } };
typedef string Row;
int main(int argc, char **v) {
    int n = atoi(v[1]), S = atoi(v[2]), J = atoi(v[3]), R = atoi(v[4]); double sec = atof(v[5]); int seed = atoi(v[6]); int m = (n-3)/2;
    if (4*S >= 1 << m && !(argc > 7)) { puts("S too large for the facts"); return 1; }
    auto od = [&](int j) { return 2*(m+1-j)-1; }; vector<vector<int>> T, q; for (int j = 0; j <= m+1; j++) { vector<int> t; for (int o = 1; o <= od(j); o += 2) t.push_back(o); for (int e = max(2, od(j)+3); e < n; e += 2) t.push_back(e); if ((int)t.size() != m+1) return 2; T.push_back(t); }
    for (int j = 0; j <= m; j++) { vector<int> t; for (int i : T[j]) if (i != od(j)) t.push_back(i); q.push_back(t); }
    auto sw = [&](Row r, int i) { swap(r[i-1], r[i]); return r; }; auto low = [&](Row r, const vector<int> &t) { for (int i : t) if (r[i-1] > r[i]) swap(r[i-1], r[i]); return r; };          // smallest row of the coset
    auto all = [&](Row r, const vector<int> &t) { vector<Row> o; for (int s = 0; s < 1 << t.size(); s++) { Row a = r; for (int k = 0; k < (int)t.size(); k++) if (s >> k & 1) a = sw(a, t[k]); o.push_back(a); } return o; };
    map<Row, int> id; vector<Row> X; Row e; for (int i = 0; i < n; i++) e += char('a'+i); auto put = [&](Row r) { if (id.emplace(r, X.size()).second) X.push_back(r); };
    for (auto &r : all(e, T[J])) put(r);
    for (int k = 0; k < R; k++) { int a = X.size(); for (int x = 0; x < a; x++) for (auto &t : T) for (auto &r : all(X[x], t)) put(r); }
    CaDiCaL::Solver s; s.set("seed", seed); int nv = 0; long ncl = 0; auto add = [&](const vector<int> &c) { for (int l : c) s.add(l); s.add(0); ncl++; };
    map<pair<int,Row>, int> bv, kv, mv; auto B = [&](Row r, int j) { int &x = bv[{j, low(r, q[j])}]; if (!x) x = ++nv; return x; }; int N = X.size();
    auto Kv = [&](Row r, int j) -> pair<int,int> { Row l = low(r, T[j]); int &x = kv[{j, l}], &y = mv[{j, l}]; if (!x) { x = ++nv; y = ++nv; int vis = x, mix = y; vector<int> up, dn; if (j <= m) up = {B(l, j), B(sw(l, od(j)), j)}; if (j >= 1) dn = {B(l, j-1), B(sw(l, od(j-1)+1), j-1)};
            // vis <=> exactly two of the halves; mix = vis and one of each
            vector<int> h = up; h.insert(h.end(), dn.begin(), dn.end()); for (int a : h) add({-a, vis}); int c = h.size(); for (int i = 0; i < c; i++) for (int k = i+1; k < c; k++) for (int w = k+1; w < c; w++) add({-h[i], -h[k], -h[w]});
            for (int i = 0; i < c; i++) { vector<int> cl{-vis}; for (int k = 0; k < c; k++) if (k != i) cl.push_back(h[k]); add(cl); }
            if (up.empty() || dn.empty()) add({-mix}); else { add({-mix, vis}); add({-mix, up[0], up[1]}); add({-mix, dn[0], dn[1]}); add({-mix, -up[0], -up[1]}); add({-mix, -dn[0], -dn[1]}); for (int a : up) for (int b : dn) add({-a, -b, mix}); } }
        return {kv[{j, l}], mv[{j, l}]}; };
    // I(x,j) row x lies in the bridge of its coset of q_j; W(x,j) row x lies in the visit of its coset of T_j
    int i0 = nv; nv += N*(m+1); int w0 = nv; nv += N*(m+2); auto I = [&](int x, int j) { return i0+x*(m+1)+j+1; }; auto W = [&](int x, int j) { return w0+x*(m+2)+j+1; };
    for (int x = 0; x < N; x++) {
        for (int j = 0; j <= m; j++) { add({-I(x, j), B(X[x], j)}); add({-I(x, j), W(x, j)}); add({-I(x, j), W(x, j+1)}); add({-W(x, j), -W(x, j+1), I(x, j)}); }
        for (int j = 0; j <= m+1; j++) { auto [vis, mix] = Kv(X[x], j); add({-W(x, j), vis}); vector<int> c{-W(x, j), -mix}; if (j <= m) c.push_back(I(x, j)); if (j) c.push_back(I(x, j-1)); add(c); for (int k = j+2; k <= m+1; k++) add({-W(x, j), -W(x, k), W(x, j+1)}); }
        // same visit twice in time: in a visit that is not mixed the two bridges have no row in common (they are different halves, nothing to say)
        vector<int> c; for (int j = 0; j <= m+1; j++) c.push_back(W(x, j)); add(c);
    }
    // at most S rows of a bridged H are missing
    map<pair<int,Row>, vector<int>> mem; for (int x = 0; x < N; x++) for (int j = 0; j <= m; j++) mem[{j, low(X[x], q[j])}].push_back(x);
    for (auto &[h, l] : mem) { int j = h.first, b = B(h.second, j); if (S == 0) { for (int x : l) add({-b, I(x, j)}); continue; } vector<int> p(S+1, 0); for (int x : l) { int mi = -I(x, j); vector<int> z(S+1); for (int k = 0; k <= S; k++) z[k] = ++nv; add({-b, -mi, z[0]}); for (int k = 0; k <= S; k++) if (p[k]) { add({-p[k], z[k]}); if (k < S) add({-b, -p[k], -mi, z[k+1]}); } add({-z[S]}); p = z; } }
    add({Kv(e, J).second}); add({B(e, J)}); add({B(e, J-1)});
    Clock clk; clk.end = chrono::steady_clock::now()+chrono::microseconds((long)(sec*1e6)); s.connect_terminator(&clk); auto t0 = chrono::steady_clock::now(); int r = s.solve(); double el = chrono::duration<double>(chrono::steady_clock::now()-t0).count();
    printf("n %d D %d (S %d) mixed visit of type %d, R %d, rows %d vars %d clauses %ld: %s after %.1f s\n", n, (1 << m)-S, S, J, R, N, nv, ncl, r == 10 ? "FOUND" : r == 20 ? "NONE" : "out of time", el);
}
