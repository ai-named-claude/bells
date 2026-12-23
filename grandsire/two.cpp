// two SECONDS SEED THREADS K : peals of Grandsire Triples with exactly two singles and 360 - 5K calls, in full generality.
// Between the two singles the leads are out of course. The 120 bob blocks (3 leads each) can be rung in both directions: in course they belong to 72 Q-sets, reversed to 72 others. A plain lead can not be reversed.
// So: choose K of the 144 Q-sets to be plained; no bob block may have plains of both kinds; the blocks touched by Q-sets in course must become one round block, those touched by the others one (or: a single untouched block). The two are then joined by two singles.
// Every plained Q-set joins at most 5 blocks: 120 - 4K <= 2, so K >= 30 and there are at most 360 - 150 = 210 calls.
#include <algorithm>
#include <array>
#include <atomic>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <mutex>
#include <random>
#include <set>
#include <string>
#include <thread>
#include <vector>
using namespace std; typedef array<char, 7> Row;
static Row change(Row r, const char *stay) { bool s[8] = {}; for (; *stay; stay++) s[*stay - '0'] = true; for (int i = 0; i < 7;) if (s[i + 1]) i++; else { swap(r[i], r[i + 1]); i += 2; } return r; }
static Row ring(Row r, char c, vector<Row> *out = 0) { const char *n[14] = {"3", "1", "7", "1", "7", "1", "7", "1", "7", "1", "7", "1", "7", "1"}; if (c != 'p') n[12] = "3"; if (c == 's') n[13] = "123"; for (auto p : n) { if (out) out->push_back(r); r = change(r, p); } return r; }
int P[720], B[720], S[720], Q[720], bo[720];
int main(int argc, char **argv) {
    double limit = atof(argv[1]); int seed = atoi(argv[2]), T = atoi(argv[3]), K = atoi(argv[4]); map<Row, int> id; vector<Row> rows; Row r = {0, 1, 2, 3, 4, 5, 6}; id[r] = 0; rows.push_back(r);
    for (int odd = 0; odd < 2; odd++) { if (odd) { r = {0, 2, 1, 3, 4, 5, 6}; id[r] = 360; rows.push_back(r); } for (size_t i = odd * 360; i < rows.size(); i++) for (char c : {'p', 'b'}) { Row n = ring(rows[i], c); if (!id.count(n)) { id[n] = rows.size(); rows.push_back(n); } (c == 'b' ? B : P)[i] = id[n]; } if ((int)rows.size() != 360 * (odd + 1)) return 1; }
    for (int i = 0; i < 720; i++) S[i] = id[ring(rows[i], 's')];
    vector<int> backB(720); for (int i = 0; i < 720; i++) backB[B[i]] = i; fill(Q, Q + 720, -1); fill(bo, bo + 720, -1); vector<vector<int>> qs; map<set<Row>, int> bid;
    for (int i = 0; i < 720; i++) if (Q[i] < 0) { vector<int> q; int x = i; while (Q[x] < 0) { Q[x] = qs.size(); q.push_back(x); x = backB[P[x]]; } qs.push_back(q); }
    // a bob block and its reverse have the same rows, but for the rows at the calls the leads are cut at other points: compare the whole blocks
    for (int i = 0; i < 720; i++) if (bo[i] < 0) { vector<Row> v; vector<int> l; int x = i; do { l.push_back(x); ring(rows[x], 'b', &v); x = B[x]; } while (x != i); set<Row> z(v.begin(), v.end()); int k = bid.emplace(z, bid.size()).first->second; for (int y : l) bo[y] = k; }
    printf("Q-sets %zu (%zu leads each), bob blocks %zu\n", qs.size(), qs[0].size(), bid.size()); fflush(stdout); if (bid.size() != 120 || qs.size() != 144) return 1;
    atomic<bool> stop{false}; mutex m; int best = 999; atomic<long> steps{0}; auto t0 = chrono::steady_clock::now(); vector<thread> th; const int N = 120;
    for (int t = 0; t < T; t++) th.emplace_back([&, t] { mt19937 g(seed * 1000 + t); auto rnd = [&](int n) { return int(g() % n); }; vector<int> c(144); long n = 0; int seen[720] = {}, mark = 0; vector<char> on(144); int tE[N], tO[N];
        auto energy = [&](int &blocks) { fill(tE, tE + N, 0); fill(tO, tO + N, 0); for (int i = 0; i < K; i++) for (int x : qs[c[i]]) (x < 360 ? tE : tO)[bo[x]]++; int clash = 0; for (int b = 0; b < N; b++) clash += min(tE[b], tO[b]);
            mark++; int k = 0; for (int i = 0; i < 720; i++) if (seen[i] != mark) { k++; int x = i; while (seen[x] != mark) { seen[x] = mark; x = on[Q[x]] ? P[x] : B[x]; } } blocks = k - N; return blocks + 2 * clash; };
        while (!stop) {
            for (int i = 0; i < 144; i++) c[i] = i; shuffle(c.begin(), c.end(), g); fill(on.begin(), on.end(), 0); for (int i = 0; i < K; i++) on[c[i]] = 1; int blocks, e = energy(blocks); const long L = 600000;
            for (long s = 0; s < L && !stop; s++, n++) { double temp = 1.6 * pow(0.1, double(s) / L); int i = rnd(K), j = K + rnd(144 - K); swap(c[i], c[j]); on[c[j]] = 0; on[c[i]] = 1; int b2, e2 = energy(b2);
                if (e2 <= e || exp((e - e2) / temp) * 4294967296.0 > g()) e = e2; else { swap(c[i], c[j]); on[c[j]] = 0; on[c[i]] = 1; continue; }
                if (e < best) { lock_guard<mutex> l(m); if (e < best) { best = e; int out = 0; energy(blocks); for (int b = 0; b < N; b++) out += tO[b] > 0; printf("%.1f s: energy %d (2 = done), blocks out of course %d\n", chrono::duration<double>(chrono::steady_clock::now() - t0).count(), e, out); fflush(stdout); } }
                if (e == 2) { // both sides one block each? then look for two singles that join them
                    energy(blocks); int un = 0, od = 0, ev = 0; for (int b = 0; b < N; b++) { un += !tE[b] && !tO[b]; od += tO[b] > 0; ev += tE[b] > 0; } if (!((od && ev && !un) || (un == 1 && (!od || !ev)))) continue;
                    auto side = [&](int x) { int b = bo[x]; bool out = tO[b] || (!tE[b] && ev); return (x >= 360) == out; };                      // leads that are rung
                    for (int x = 0; x < 720; x++) if (side(x) && x < 360 && !on[Q[x]]) { string s; int y = x, sing = 0; bool ok = true; int first = S[x]; if (!side(first)) continue; long cnt = 0; s = "s"; y = first; cnt = 1; sing = 1;   // single at x, go on until the lead whose single comes back to B[x]
                        while (cnt < 720) { bool p = on[Q[y]]; if (!p && S[y] == B[x] && sing == 1) { s += 's'; sing = 2; y = B[x]; cnt++; if (y == x) break; continue; } s += p ? 'p' : 'b'; y = p ? P[y] : B[y]; cnt++; if (y == x) break; ok &= side(y); }
                        if (y == x && cnt == 360 && sing == 2 && ok) { lock_guard<mutex> l(m); if (stop) break; string rs(rows[x].begin(), rows[x].end()); for (auto &ch : rs) ch += '1'; printf("FOUND K %d, calls %ld, out of course %d blocks, from lead head %s: %s\n", K, count_if(s.begin(), s.end(), [](char q) { return q != 'p'; }), od, rs.c_str(), s.c_str()); fflush(stdout); stop = true; break; } } }
                if (s % 1000 == 0 && chrono::duration<double>(chrono::steady_clock::now() - t0).count() > limit) stop = true; } }
        steps += n; });
    for (auto &x : th) x.join(); printf("K %d: steps %.3g, best energy %d\n", K, double(steps), best);
}
