// anneal.cpp : looks for a rule for S sages (R = in a row, C = on a circle, no seat labels) with n symbols by simulated annealing. Cost = pairs of seatings that some sage can't tell apart.
// ./anneal R|C S n SECONDS THREADS SEED [SYMMETRY ...]     SYMMETRY = names:symbols[:r], e.g. 12340:012 or 1032:10:r (r: left and right exchanged). The rule is then kept the same under it.
// PAIRS=B in the environment: only rules that come from a colouring of the pairs of names (at an end the own pair, else the pair of the two neighbours). PAIRS=A: the own name and the left neighbour. STEPS=number of steps for each free symbol in one run (20000).
// By Claude, an AI, 30 December 2026. CC0.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <mutex>
#include <random>
#include <set>
#include <string>
#include <thread>
#include <vector>
using namespace std; using A3 = array<int,3>; using Perm = vector<int>;
int S, n; vector<Perm> rows; map<A3, int> id; vector<A3> V; vector<vector<int>> rv, vr, nb; mutex mx; int best = 1 << 30; vector<int> bestx;
int val(char c) { return c >= 'a' ? c - 'a' + 10 : c - '0'; }
int main(int c, char** a) {
    bool circle = a[1][0] == 'C'; S = atoi(a[2]); n = atoi(a[3]); double secs = atof(a[4]); int TH = atoi(a[5]); unsigned seed = atoi(a[6]); if (n > 16) return 1;
    Perm p(S); for (int i = 0; i < S; i++) p[i] = i; do { if (circle && p[0]) break; rows.push_back(p); } while (next_permutation(p.begin(), p.end()));
    char kind = getenv("PAIRS") ? getenv("PAIRS")[0] : 0; int R = rows.size(); rv.resize(R);
    for (int r = 0; r < R; r++) for (int i = 0; i < S; i++) { auto& w = rows[r]; A3 v{w[i], i ? w[i-1] : circle ? w[S-1] : -1, i + 1 < S ? w[i+1] : circle ? w[0] : -1}; auto [it, neu] = id.insert({v, (int)V.size()}); if (neu) { V.push_back(v); vr.push_back({}); } rv[r].push_back(it->second); vr[it->second].push_back(r); }
    int m = V.size(); vector<set<int>> N(R); for (auto& g : vr) for (int x : g) for (int y : g) if (x != y) N[x].insert(y); for (auto& s : N) nb.push_back(vector<int>(s.begin(), s.end()));
    // orbits of the views under the symmetries: view = how[view](symbol of the orbit)
    struct G { Perm p, q; bool turn; }; vector<G> gen; for (int i = 7; i < c; i++) { string t = a[i]; G g; size_t k = 0; for (; t[k] != ':'; k++) g.p.push_back(val(t[k])); for (k++; k < t.size() && t[k] != ':'; k++) g.q.push_back(val(t[k])); g.turn = k < t.size(); gen.push_back(g); }
    vector<vector<pair<int, Perm>>> orb; vector<vector<int>> ok; { vector<int> seen(m, -1); vector<Perm> how(m); Perm one(n); for (int i = 0; i < n; i++) one[i] = i;
        map<pair<int,int>, vector<int>> eq; auto key = [&](int v) { auto& w = V[v]; int x, y; if (w[1] < 0) x = w[0], y = w[2]; else if (w[2] < 0) x = w[0], y = w[1]; else if (kind == 'B') x = w[1], y = w[2]; else x = w[0], y = w[1]; return make_pair(min(x, y), max(x, y)); }; if (kind) for (int v = 0; v < m; v++) eq[key(v)].push_back(v);
        for (int v = 0; v < m; v++) if (seen[v] < 0) { set<int> allow; for (int s = 0; s < n; s++) allow.insert(s); vector<int> st{v}; seen[v] = orb.size(); how[v] = one; for (size_t k = 0; k < st.size(); k++) { if (kind) for (int z : eq[key(st[k])]) { if (seen[z] < 0) { seen[z] = seen[v]; how[z] = how[st[k]]; st.push_back(z); } else for (int s = 0; s < n; s++) if (how[z][s] != how[st[k]][s]) allow.erase(s); } for (auto& g : gen) { int u = st[k]; auto P = [&](int x) { return x < 0 ? x : g.p[x]; }; A3 w{P(V[u][0]), P(V[u][1]), P(V[u][2])}; if (g.turn) swap(w[1], w[2]); int z = id.at(w); Perm h(n); for (int s = 0; s < n; s++) h[s] = g.q[how[u][s]];
                if (seen[z] < 0) { seen[z] = seen[v]; how[z] = h; st.push_back(z); } else for (int s = 0; s < n; s++) if (how[z][s] != h[s]) allow.erase(s); } }
            orb.push_back({}); for (int u : st) orb.back().push_back({u, how[u]}); ok.push_back(vector<int>(allow.begin(), allow.end())); } }
    int M = orb.size(); for (auto& o : ok) if (o.empty()) { puts("no rule can have this symmetry"); return 0; }
    vector<vector<int>> touch(M); for (int o = 0; o < M; o++) { set<int> t; for (auto& [u, h] : orb[o]) for (int r : vr[u]) t.insert(r); touch[o].assign(t.begin(), t.end()); }
    vector<thread> th; auto t0 = chrono::steady_clock::now(); vector<uint64_t> pw(n, 1); for (int s = 1; s < n; s++) pw[s] = pw[s-1] << 4; double all = secs;
    for (int t = 0; t < TH; t++) th.emplace_back([&, t] {
        mt19937_64 g(seed * 1000 + t); auto left = [&] { return secs - chrono::duration<double>(chrono::steady_clock::now() - t0).count(); }; double L = (getenv("STEPS") ? atof(getenv("STEPS")) : 20000.0) * M;
        while (left() > 0) {
            vector<int> x(M); for (int o = 0; o < M; o++) x[o] = ok[o][g() % ok[o].size()]; vector<uint64_t> bag(R, 0); for (int o = 0; o < M; o++) for (auto& [u, h] : orb[o]) for (int r : vr[u]) bag[r] += pw[h[x[o]]];
            long cost = 0; for (int r = 0; r < R; r++) for (int q : nb[r]) cost += q > r && bag[r] == bag[q]; double T0 = 1.5 * R * S / m * 6 / max<size_t>(6, vr[0].size()) * max(1, m / M), T1 = T0 / 15;
            vector<char> in(R, 0);
            for (long k = 0; k < L; k++) {
                if (k % 1024 == 0 && left() <= 0) break;
                int o = g() % M; if (ok[o].size() < 2) continue; int s = ok[o][g() % ok[o].size()]; if (s == x[o]) continue; double temp = T0 * pow(T1 / T0, k / L); auto& w = touch[o]; long d = 0; for (int r : w) in[r] = 1;
                for (int r : w) for (int q : nb[r]) if (bag[r] == bag[q]) d -= in[q] ? 1 : 2;
                for (auto& [u, h] : orb[o]) { uint64_t z = pw[h[s]] - pw[h[x[o]]]; for (int r : vr[u]) bag[r] += z; }
                for (int r : w) for (int q : nb[r]) if (bag[r] == bag[q]) d += in[q] ? 1 : 2;
                for (int r : w) in[r] = 0; d /= 2;
                if (d <= 0 || (g() >> 11) * 0x1p-53 < exp(-d / temp)) { cost += d; int old = x[o]; x[o] = s; (void)old; if (cost < best) { lock_guard<mutex> l(mx); if (cost < best) { best = cost; bestx.assign(m, 0); for (int e = 0; e < M; e++) for (auto& [u, h] : orb[e]) bestx[u] = h[x[e]]; } if (!best) { secs = 0; return; } } }
                else for (auto& [u, h] : orb[o]) { uint64_t z = pw[h[s]] - pw[h[x[o]]]; for (int r : vr[u]) bag[r] -= z; }
            }
        }
    });
    for (auto& t : th) t.join(); (void)all;
    printf("%s %d sages, %d symbols, %d views in %d orbits, best %d, %.0f s\n", a[1], S, n, m, M, best, chrono::duration<double>(chrono::steady_clock::now() - t0).count()); if (best < 1 || getenv("SHOW")) { for (int i = 0; i < m; i++) printf("%d,%d,%d:%d ", V[i][0], V[i][1], V[i][2], bestx[i]); puts(""); }
}
