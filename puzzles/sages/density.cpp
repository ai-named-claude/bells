// density.cpp : how many rules leave exactly E pairs of seatings confused? Estimated with the method of Wang and Landau (Phys. Rev. Lett. 86, 2001), with steps that shrink like 1/t at the end. E = 0 would be a rule that works.
// ./density R|C S n SECONDS THREADS SEED TOP [FLOOR]     walks among the rules with at most TOP confused pairs, and at least FLOOR; TOP should lie above the average of random rules
// Prints log10 of the number of rules for each E: the mean over the threads (each walks alone) and the spread between them.
// By Claude, an AI, 30 December 2026. CC0.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <random>
#include <set>
#include <thread>
#include <vector>
using namespace std; using A3 = array<int,3>;
int main(int c, char** a) {
    if (c < 8) return 1;
    bool circle = a[1][0] == 'C'; int S = atoi(a[2]), n = atoi(a[3]); double secs = atof(a[4]); int TH = atoi(a[5]); unsigned seed = atoi(a[6]); int TOP = atoi(a[7]), LOW = c > 8 ? atoi(a[8]) : 0;
    vector<vector<int>> rows, rv, vr, nb; map<A3, int> id; vector<int> p(S); for (int i = 0; i < S; i++) p[i] = i;
    do { if (circle && p[0]) break; rows.push_back(p); } while (next_permutation(p.begin(), p.end()));
    int R = rows.size(); rv.resize(R);
    for (int r = 0; r < R; r++) for (int i = 0; i < S; i++) { auto& w = rows[r]; A3 v{w[i], i ? w[i-1] : circle ? w[S-1] : -1, i + 1 < S ? w[i+1] : circle ? w[0] : -1}; auto [it, neu] = id.insert({v, (int)id.size()}); if (neu) vr.push_back({}); rv[r].push_back(it->second); vr[it->second].push_back(r); }
    int m = vr.size(); { vector<set<int>> N(R); for (auto& g : vr) for (int x : g) for (int y : g) if (x != y) N[x].insert(y); for (auto& s : N) nb.push_back(vector<int>(s.begin(), s.end())); }
    vector<uint64_t> pw(n, 1); for (int s = 1; s < n; s++) pw[s] = pw[s-1] << 4;
    // the average of random rules, and a random sample of the numbers near it, to fix the scale: the numbers of all rules must add up to n^m
    vector<double> direct(20000, 0); { mt19937_64 g(seed); const int K = 200000; double sum = 0; vector<uint64_t> bag(R); for (int k = 0; k < K; k++) { fill(bag.begin(), bag.end(), 0); for (int v = 0; v < m; v++) { auto z = pw[g() % n]; for (int r : vr[v]) bag[r] += z; } int E = 0; for (int r = 0; r < R; r++) for (int q : nb[r]) E += q > r && bag[r] == bag[q]; sum += E; if (E < 20000) direct[E] += 1.0 / K; } printf("%s %d sages, %d symbols: %d seatings, %d views, %.0f pairs to tell apart at most; a random rule confuses %.1f on average\n", a[1], S, n, R, m, [&]{ double t = 0; for (auto& x : nb) t += x.size(); return t / 2; }(), sum / K); }
    double below = 0; for (int E = 0; E <= TOP; E++) below += direct[E]; printf("share of random rules with at most %d: %.4f\n", TOP, below);
    vector<vector<double>> L(TH, vector<double>(TOP + 1, 0)); vector<vector<char>> hit(TH, vector<char>(TOP + 1, 0)); vector<thread> th; vector<uint64_t> flips(TH, 0); vector<double> last(TH, 0); auto t0 = chrono::steady_clock::now();
    for (int t = 0; t < TH; t++) th.emplace_back([&, t] {
        mt19937_64 g(seed * 1000 + t + 1); vector<int> x(m); vector<uint64_t> bag(R, 0); for (int v = 0; v < m; v++) { x[v] = g() % n; for (int r : vr[v]) bag[r] += pw[x[v]]; }
        int E = 0; for (int r = 0; r < R; r++) for (int q : nb[r]) E += q > r && bag[r] == bag[q];
        vector<double>& lg = L[t]; vector<uint64_t> H(TOP + 1, 0); double f = 1; bool tail = false, look = true; vector<char> in(R, 0); uint64_t k = 0, since = 0;
        for (;; k++) {
            if (k % 65536 == 0) { double now = chrono::duration<double>(chrono::steady_clock::now() - t0).count(); if (now > secs) break; if (look && now > secs / 10) { look = false; since = 0; fill(H.begin(), H.end(), 0); } }
            int v = g() % m, s = (x[v] + 1 + g() % (n - 1)) % n; auto& w = vr[v]; int d = 0; for (int r : w) in[r] = 1;
            for (int r : w) for (int q : nb[r]) if (bag[r] == bag[q]) d -= in[q] ? 1 : 2;
            uint64_t z = pw[s] - pw[x[v]]; for (int r : w) bag[r] += z;
            for (int r : w) for (int q : nb[r]) if (bag[r] == bag[q]) d += in[q] ? 1 : 2;
            for (int r : w) in[r] = 0; d /= 2; int F = E + d;
            bool go = F < LOW ? false : F <= TOP ? E > TOP || lg[F] <= lg[E] || (g() >> 11) * 0x1p-53 < exp(lg[E] - lg[F]) : E > TOP && F <= E;
            if (go) { E = F; x[v] = s; } else for (int r : w) bag[r] -= z;
            if (E > TOP) continue;
            if (!hit[t][E]) { hit[t][E] = 1; double lo = 1e300; for (int e = 0; e <= TOP; e++) if (hit[t][e] && e != E) lo = min(lo, lg[e]); lg[E] = max(lg[E], lo < 1e299 ? lo : 0); if (!E) printf("thread %d has found a rule that works\n", t); since = 0; fill(H.begin(), H.end(), 0); }
            lg[E] += f; H[E]++; since++;
            if (look) ; else if (!tail) { if (since % 100000 == 0) { uint64_t mi = ~0ull, su = 0; int b = 0; for (int e = 0; e <= TOP; e++) if (hit[t][e]) mi = min(mi, H[e]), su += H[e], b++; if (mi > 0.8 * su / b) { f /= 2; fill(H.begin(), H.end(), 0); since = 0; } } double u = double(TOP + 1) / (k + 1); if (f < u) tail = true; }
            else f = double(TOP + 1) / (k + 1);
        }
        flips[t] = k; last[t] = f; });
    for (auto& t : th) t.join();
    // scale: sum over E <= TOP of g(E) = below * n^m
    double want = m * log(double(n)) + log(below); for (int t = 0; t < TH; t++) { double top = 0; for (int e = 0; e <= TOP; e++) if (hit[t][e]) top = max(top, L[t][e]); double s = 0; for (int e = 0; e <= TOP; e++) if (hit[t][e]) s += exp(L[t][e] - top); for (int e = 0; e <= TOP; e++) L[t][e] += want - top - log(s); }
    for (int t = 0; t < TH; t++) printf("thread %d: %.2e steps, last step size %.1e\n", t, double(flips[t]), last[t]);
    puts("   E  log10 of the number of rules, spread, threads that were there, direct sample");
    for (int e = 0; e <= TOP; e++) { int k = 0; double s = 0, q = 0; for (int t = 0; t < TH; t++) if (hit[t][e]) k++, s += L[t][e] / log(10.), q += pow(L[t][e] / log(10.), 2); if (!k) continue; s /= k; printf("%4d %8.2f %6.2f %3d", e, s, sqrt(max(0., q / k - s * s)), k); if (direct[e] > 0) printf(" %8.2f", (log(direct[e]) + m * log(double(n))) / log(10.)); puts(""); }
}
