// tree.cpp : is there a rule for S sages in a row with n symbols? A complete search made for this question. By Claude, an AI, 30 December 2026. CC0.
// Every view has a set of symbols that are still possible, every row a set of bags that are still possible. A row whose bag is known forbids it to all rows that must differ from it; the six rows of one view need six different bags (Hall's condition).
// Branching looks ahead: every open view (or the best few) is tried with every symbol, and the one that leaves least is taken.
// ./tree S n est SAMPLES THREADS        estimate of the size of the tree (Knuth's method: random paths)
// ./tree S n all CUBES THREADS FEW      the whole tree: the beginnings up to symmetry until there are CUBES of them, then the rest; FEW = how many views are tried at every branching
// ./tree S n solve                      the same without any trick, for small cases
// FIRST=0abc                             in the environment: settle first all views of sage 0 at the left end (a), of 0's right neighbour there (b), of 0 inside (c), at the right end (A, B)
// DONE=FILE                              in the environment: writes down what is done, and goes on from there
// SYM=names:symbols[:r]                 in the environment: only rules that stay the same under this symmetry (of order 2)
#include <algorithm>
#include <array>
#include <atomic>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <mutex>
#include <random>
#include <set>
#include <string>
#include <thread>
#include <vector>
using namespace std;
constexpr int MV = 130, MR = 120; int S, n, NV, NR, NB; vector<array<int,3>> V; map<array<int,3>, int> id; vector<array<int8_t,5>> row; int rv[MR][5]; vector<vector<int>> vr; vector<uint32_t> T; // T[domains of the views of a row] = bags that can come out
vector<vector<int>> nb;
struct State { uint8_t d[MV]; uint32_t b[MR]; };
int mate[MV]; uint8_t mq[8]; bool sym = false; // one symmetry of order 2: view v and symbol set d go with mate[v] and mq[d]
static inline int pc(uint32_t x) { return __builtin_popcount(x); }
int P8[5] = {1, 8, 64, 512, 4096};
struct Search {
    long nodes = 0; int qr[MR + 8], qh, qt; bool inq[MR]; int vq[MV + 8], vh, vt; bool inv[MV];
    void pushr(int r) { if (!inq[r]) { inq[r] = true; qr[qt++ % (MR + 8)] = r; } }
    void pushv(int v) { if (!inv[v]) { inv[v] = true; vq[vt++ % (MV + 8)] = v; } }
    bool setb(State& s, int r, uint32_t m) { m &= s.b[r]; if (m == s.b[r]) return true; s.b[r] = m; if (!m) return false; pushr(r); for (int i = 0; i < S; i++) if (pc(m) < (int)vr[rv[r][i]].size()) pushv(rv[r][i]); return true; }
    bool fail() { while (qh != qt) inq[qr[qh++ % (MR + 8)]] = false; while (vh != vt) inv[vq[vh++ % (MV + 8)]] = false; return false; }
    bool prop(State& s) {
        while (true) {
            if (qh != qt) {
                int r = qr[qh++ % (MR + 8)]; inq[r] = false; int k = 0; for (int i = 0; i < S; i++) k += P8[i] * s.d[rv[r][i]];
                uint32_t m = s.b[r] & T[k]; if (!m) return fail(); if (m != s.b[r]) { s.b[r] = m; if (pc(m) < 24) for (int i = 0; i < S; i++) if (pc(m) < (int)vr[rv[r][i]].size()) pushv(rv[r][i]); }
                for (int i = 0; i < S; i++) { int v = rv[r][i], d = s.d[v]; if (!(d & (d - 1))) continue; int e = 0; for (int x = 1; x < 1 << n; x <<= 1) if (d & x && T[k + P8[i] * (x - d)] & m) e |= x;
                    if (!e) return fail(); if (e != d) { s.d[v] = e; k += P8[i] * (e - d); for (int q : vr[v]) pushr(q); if (sym) { int w = mate[v], z = s.d[w] & mq[e]; if (!z) return fail(); if (z != s.d[w]) { s.d[w] = z; for (int q : vr[w]) pushr(q); if (w == v) return fail2(s); } } } }
                continue;
            }
            if (vh != vt) {   // the rows of one view: all different
                int v = vq[vh++ % (MV + 8)]; inv[v] = false; auto& g = vr[v]; int M = g.size(), sm[8], m = 0; uint32_t un[64]; un[0] = 0; for (int r : g) if (pc(s.b[r]) < M) sm[m++] = r; if (!m) continue;   // only rows with few bags left can take one away from another
                for (int a = 1; a < 1 << m; a++) { un[a] = un[a & (a - 1)] | s.b[sm[__builtin_ctz(a)]]; if (pc(un[a]) < pc(a)) return fail(); }
                for (int a = 1; a < 1 << m; a++) if (pc(un[a]) == pc(a)) for (int r : g) { bool in = false; for (int i = 0; i < m; i++) in |= (a >> i & 1) && sm[i] == r; if (!in && s.b[r] & un[a]) if (!setb(s, r, ~un[a])) return fail(); }
                continue;
            }
            return true;
        }
    }
    bool fail2(State& s) { return prop(s); } // the view is its own mate: go round again with the smaller set
    bool start(State& s) { qh = qt = vh = vt = 0; memset(inq, 0, sizeof inq); memset(inv, 0, sizeof inv); for (int v = 0; v < NV; v++) s.d[v] = (1 << n) - 1; for (int r = 0; r < NR; r++) { s.b[r] = (1u << NB) - 1; pushr(r); } for (int v = 0; v < NV; v++) pushv(v); if (sym) for (int v = 0; v < NV; v++) if (mate[v] == v) { int e = 0; for (int x = 1; x < 1 << n; x <<= 1) if (mq[x] == x) e |= x; s.d[v] = e; if (!e) return fail(); } return prop(s); }
    bool put(State& s, int v, int x) { if (!(s.d[v] & x)) return false; if (s.d[v] == x) return true; s.d[v] = x; for (int q : vr[v]) pushr(q); if (sym) { int w = mate[v], z = s.d[w] & mq[x]; if (!z) return fail(); if (z != s.d[w]) { s.d[w] = z; for (int q : vr[w]) pushr(q); } } return prop(s); }
    float open(const State& s) { static const auto lg = [] { array<float, 33> t{}; for (int i = 1; i < 33; i++) t[i] = log2(i); return t; }(); float o = 0; for (int r = 0; r < NR; r++) o += lg[pc(s.b[r])]; for (int v = 0; v < NV; v++) o += 2 * lg[pc(s.d[v])]; return o; }
    // the best view to branch on; ch gets the states after each symbol. -1: contradiction, -2: all fixed
    int choose(State& s, vector<pair<int, State>>& ch, int few) {
        again: vector<pair<double, int>> c; for (int v = 0; v < NV; v++) if (pc(s.d[v]) > 1) { double w = 0; for (int r : vr[v]) w += 1.0 / pc(s.b[r]); c.push_back({-w * (pc(s.d[v]) == 2 ? 2 : 1), v}); }
        if (c.empty()) return -2; sort(c.begin(), c.end()); if ((int)c.size() > few) c.resize(few);
        double best = 1e18; int bv = -1; double o0 = open(s); vector<pair<int, State>> tmp;
        for (auto& [w, v] : c) { tmp.clear(); double z = 0; int dead = 0; for (int x = 1; x < 1 << n; x <<= 1) if (s.d[v] & x) { State t = s; if (put(t, v, x)) { z += exp2(-(o0 - open(t)) / 14.0); tmp.push_back({x, t}); } else dead |= x; }
            if (tmp.empty()) return -1; if (dead) { int e = s.d[v] & ~dead; s.d[v] = e; for (int q : vr[v]) pushr(q); if (sym) { int w = mate[v], z = s.d[w] & mq[e]; if (!z) { fail(); return -1; } s.d[w] = z; for (int q : vr[w]) pushr(q); } if (!prop(s)) return -1; goto again; }
            if (z < best) { best = z; bv = v; swap(ch, tmp); } }
        return bv;
    }
    bool dfs(State& s, int few, State& sol, atomic<bool>& stop, long limit) { nodes++; if (stop || (limit && nodes > limit)) return false; vector<pair<int, State>> ch; int v = choose(s, ch, few); if (v == -1) return false; if (v == -2) { sol = s; return true; }
        sort(ch.begin(), ch.end(), [&](auto& a, auto& b) { return open(a.second) < open(b.second); }); for (auto& [x, t] : ch) if (dfs(t, few, sol, stop, limit)) return true; return false; }
};
void print(const State& s) { for (int v = 0; v < NV; v++) printf("%d,%d,%d:%d ", V[v][0], V[v][1], V[v][2], __builtin_ctz(s.d[v])); puts(""); fflush(stdout); }
int main(int c, char** a) {
    S = atoi(a[1]); n = atoi(a[2]); string what = a[3]; vector<int> p(S); for (int i = 0; i < S; i++) p[i] = i; vector<vector<int>> R;
    do R.push_back(p); while (next_permutation(p.begin(), p.end())); NR = R.size();
    for (int r = 0; r < NR; r++) for (int i = 0; i < S; i++) { array<int,3> v{R[r][i], i ? R[r][i-1] : -1, i + 1 < S ? R[r][i+1] : -1}; auto [it, neu] = id.insert({v, (int)V.size()}); if (neu) { V.push_back(v); vr.push_back({}); } rv[r][i] = it->second; vr[it->second].push_back(r); }
    NV = V.size(); map<vector<int>, int> bag; { vector<int> w(S, 0); while (true) { auto u = w; sort(u.begin(), u.end()); bag.insert({u, (int)bag.size()}); int i = 0; while (i < S && ++w[i] == n) w[i++] = 0; if (i == S) break; } } NB = bag.size(); if (NB > 31 || n > 3) { puts("too many bags"); return 1; }
    int full = 1; for (int i = 0; i < S; i++) full *= 8; T.assign(full, 0); { vector<int> w(S, 0); while (true) { auto u = w; sort(u.begin(), u.end()); uint32_t b = 1u << bag[u]; vector<int> sup{0}; for (int i = 0; i < S; i++) { vector<int> nx; for (int k : sup) for (int d = 1; d < 1 << n; d++) if (d >> w[i] & 1) nx.push_back(k + P8[i] * d); sup = nx; } for (int k : sup) T[k] |= b; int i = 0; while (i < S && ++w[i] == n) w[i++] = 0; if (i == S) break; } }
    if (const char* e = getenv("SYM")) { string t = e; vector<int> P, Q; size_t k = 0; for (; t[k] != ':'; k++) P.push_back(t[k] - '0'); for (k++; k < t.size() && t[k] != ':'; k++) Q.push_back(t[k] - '0'); bool turn = k < t.size(); sym = true; // e.g. SYM=10324:102:r
        for (int v = 0; v < NV; v++) { auto f = [&](int x) { return x < 0 ? x : P[x]; }; array<int,3> w{f(V[v][0]), f(V[v][1]), f(V[v][2])}; if (turn) swap(w[1], w[2]); mate[v] = id.at(w); } for (int v = 0; v < NV; v++) if (mate[mate[v]] != v) { puts("order 2 only"); return 1; }
        for (int d = 0; d < 1 << n; d++) { mq[d] = 0; for (int x = 0; x < n; x++) if (d >> x & 1) mq[d] |= 1 << Q[x]; } }
    if (what == "est") {
        int N = atoi(a[4]), TH = atoi(a[5]); mutex mx; double sum = 0, sq = 0; int cnt = 0; vector<double> lev(120, 0); vector<thread> th; atomic<int> nx{0}; auto t0 = chrono::steady_clock::now(); atomic<long> work{0};
        int few = c > 6 ? atoi(a[6]) : 100;
        for (int t = 0; t < TH; t++) th.emplace_back([&, t] { mt19937_64 g(77 + t); while (nx++ < N) { Search q; State s; if (!q.start(s)) { puts("no"); return; } double w = 1, tot = 1; vector<double> l(120, 0); int dep = 0; l[0] = 1; while (true) { vector<pair<int, State>> ch; work++; int v = q.choose(s, ch, few); if (v == -1) break; if (v == -2) { lock_guard<mutex> k(mx); puts("FOUND"); print(s); break; } w *= ch.size(); tot += w; s = ch[g() % ch.size()].second; l[++dep] = w; }
            lock_guard<mutex> k(mx); sum += tot; sq += tot * tot; cnt++; for (int i = 0; i < 120; i++) lev[i] += l[i]; } });
        for (auto& t : th) t.join(); double m = sum / cnt, sec = chrono::duration<double>(chrono::steady_clock::now() - t0).count(); printf("%d paths: about %.3g nodes (standard error %.2g), %.0f nodes a second and thread; without symmetry %.3g thread-hours\n", cnt, m, sqrt((sq / cnt - m * m) / cnt), work / sec / TH, m / (work / sec / TH) / 3600);
        for (int i = 0; i < 120 && lev[i] > 0; i++) printf("%d:%.2g ", i, lev[i] / cnt); puts("");
    }
    if (what == "sample") {   // ./tree S n sample DEPTH HOW_MANY SEED: random beginnings of the tree: weight, then view:symbol
        int D = atoi(a[4]), N = atoi(a[5]); mt19937_64 g(c > 6 ? atoi(a[6]) : 1); for (int k = 0; k < N; k++) { Search q; State s; q.start(s); double w = 1; string l; int dep = 0; bool dead = false; while (dep < D) { vector<pair<int, State>> ch; int v = q.choose(s, ch, 100); if (v < 0) { dead = v == -1; break; } w *= ch.size(); int i = g() % ch.size(); l += " " + to_string(V[v][0]) + "," + to_string(V[v][1]) + "," + to_string(V[v][2]) + ":" + to_string(__builtin_ctz(ch[i].first)); s = ch[i].second; dep++; } printf("%g%s\n", dead ? 0 : w, l.c_str()); fflush(stdout); }
    }
    if (what == "all") {   // ./tree S n all CUBES THREADS FEW : the whole tree. First its beginnings, level by level, of all that can be turned into one another only one; then the rest, in parallel
        size_t want = atol(a[4]); int TH = atoi(a[5]), few = atoi(a[6]); vector<array<uint8_t, MV>> gv; vector<array<uint8_t, 8>> gq;
        { vector<int> P(S), Q(n); for (int i = 0; i < S; i++) P[i] = i; do { for (int i = 0; i < n; i++) Q[i] = i; do for (int turn = 0; turn < 2; turn++) { array<uint8_t, MV> g{}; array<uint8_t, 8> h{}; auto f = [&](int x) { return x < 0 ? x : P[x]; };
            for (int v = 0; v < NV; v++) { array<int,3> w{f(V[v][0]), f(V[v][1]), f(V[v][2])}; if (turn) swap(w[1], w[2]); g[v] = id.at(w); } for (int d = 0; d < 1 << n; d++) for (int x = 0; x < n; x++) if (d >> x & 1) h[d] |= 1 << Q[x];
            bool ok = true; if (sym) { for (int v = 0; v < NV; v++) ok &= g[mate[v]] == mate[g[v]]; for (int d = 0; d < 1 << n; d++) ok &= h[mq[d]] == mq[h[d]]; } if (ok) { gv.push_back(g); gq.push_back(h); } } while (next_permutation(Q.begin(), Q.end())); } while (next_permutation(P.begin(), P.end())); }
        auto canon = [&](const State& s) { string b, t(NV, 0); for (size_t k = 0; k < gv.size(); k++) { for (int v = 0; v < NV; v++) t[gv[k][v]] = gq[k][s.d[v]]; if (b.empty() || t < b) b = t; } return b; };
        auto t0 = chrono::steady_clock::now(); auto sec = [&] { return chrono::duration<double>(chrono::steady_clock::now() - t0).count(); }; State s; Search q0; if (!q0.start(s)) { puts("there is no rule, seen at once"); return 0; } vector<int> force; if (const char* e = getenv("FIRST")) { int z = e[0] - '0'; string k = e + 1; for (char o : k) for (int v = 0; v < NV; v++) { auto [x, l, r] = V[v]; bool left = l < 0, right = r < 0; if ((o == 'a' && x == z && left) || (o == 'b' && r == z && left) || (o == 'c' && x == z && !left && !right) || (o == 'A' && x == z && right) || (o == 'B' && l == z && right)) force.push_back(v); } }
        vector<State> L{s}; int dep = 0; long before = 1; mutex mx; atomic<bool> stop{false}; State sol; printf("%zu symmetries to use\n", gv.size());
        auto open1 = [&](const State& u) { for (int v : force) if (pc(u.d[v]) > 1) return v; return -1; }; auto todo = [&] { for (auto& u : L) if (open1(u) >= 0) return true; return L.size() < want; };
        while (todo() && !L.empty() && !stop) { set<string> nx; atomic<size_t> k{0}; vector<thread> th; atomic<long> kids{0}; for (int t = 0; t < TH; t++) th.emplace_back([&] { Search q; while (true) { size_t j = k++; if (j >= L.size() || stop) return; State u; { lock_guard<mutex> l(mx); u = L[j]; } q.qh = q.qt = q.vh = q.vt = 0; memset(q.inq, 0, sizeof q.inq); memset(q.inv, 0, sizeof q.inv); vector<pair<int, State>> ch; int v = open1(u); if (v >= 0) { for (int x = 1; x < 1 << n; x <<= 1) if (u.d[v] & x) { State w = u; if (q.put(w, v, x)) ch.push_back({x, w}); } } else { bool settled = false; for (auto& w : L) if (open1(w) >= 0) { settled = true; break; } if (settled) { lock_guard<mutex> l(mx); nx.insert(canon(u)); continue; } v = q.choose(u, ch, 100); } if (v == -1) continue; if (v == -2) { stop = true; lock_guard<mutex> l(mx); sol = u; return; }
                for (auto& [x, w] : ch) { kids++; string z = canon(w); lock_guard<mutex> l(mx); nx.insert(z); } } }); for (auto& t : th) t.join(); if (stop) break; L.clear(); for (auto& z : nx) { State w; if (!q0.start(w)) return 1; for (int v = 0; v < NV; v++) w.d[v] = z[v]; for (int r = 0; r < NR; r++) q0.pushr(r); if (!q0.prop(w) || memcmp(w.d, z.data(), NV)) { puts("ERROR: the turned beginning is not settled"); return 1; } L.push_back(w); } dep++; before = kids; printf("level %d: %zu beginnings (%ld before leaving out the turned ones), %.0f s\n", dep, L.size(), before, sec()); fflush(stdout); }
        mt19937_64 g(1); for (size_t i = L.size(); i > 1; i--) swap(L[i-1], L[g() % i]); uint64_t sum = 1469598103934665603ull; for (auto& u : L) for (int v = 0; v < NV; v++) sum = (sum ^ u.d[v]) * 1099511628211ull; printf("%zu beginnings, check sum %016llx\n", L.size(), (unsigned long long)sum);
        vector<char> had(L.size(), 0); FILE* log = nullptr; if (const char* e = getenv("DONE")) { if (FILE* f = fopen(e, "r")) { unsigned long long z; size_t j; long m; while (fscanf(f, "%llx %zu %ld", &z, &j, &m) == 3) if (z == sum && j < L.size()) had[j] = 1; fclose(f); } log = fopen(e, "a"); } size_t skipped = count(had.begin(), had.end(), 1); printf("%zu already done\n", skipped); fflush(stdout); atomic<size_t> k{0}, done{0}; atomic<long> nodes{0}; vector<thread> th; double last = 0;
        if (!stop) for (int t = 0; t < TH; t++) th.emplace_back([&] { Search q; while (!stop) { size_t j = k++; if (j >= L.size()) return; if (had[j]) { done++; continue; } q.nodes = 0; q.qh = q.qt = q.vh = q.vt = 0; memset(q.inq, 0, sizeof q.inq); memset(q.inv, 0, sizeof q.inv); State u = L[j], z; bool f = q.dfs(u, few, z, stop, 0); nodes += q.nodes; lock_guard<mutex> l(mx); if (f) { sol = z; stop = true; } else if (!stop) { done++; if (log) { fprintf(log, "%016llx %zu %ld\n", (unsigned long long)sum, j, q.nodes); fflush(log); } } if (sec() - last > (getenv("TICK") ? atof(getenv("TICK")) : 60)) { last = sec(); printf("%zu of %zu done, %ld nodes, %.0f s\n", (size_t)done, L.size(), (long)nodes, sec()); fflush(stdout); } } }); for (auto& t : th) t.join();
        if (stop) { puts("THERE IS A RULE"); print(sol); } else printf("there is no rule: %zu of %zu beginnings worked off, %ld nodes, %.0f s\n", (size_t)done, L.size(), (long)nodes, sec());
    }
    if (what == "solve") { Search q; State s, sol; atomic<bool> stop{false}; bool ok = q.start(s) && q.dfs(s, 100, sol, stop, 0); printf("%s, %ld nodes\n", ok ? "there is a rule" : "there is no rule", q.nodes); if (ok) print(sol); }
}
