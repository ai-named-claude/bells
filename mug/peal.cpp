// peal CALLS EXTRA PARTEND SECONDS SEED [MOST] : a true touch of MUG Minor in whole divisions, calls at the division ends only, in which every row comes 7 times and those of EXTRA divisions once more.
// It is looked for in equal parts with the part end PARTEND (123456: no parts). A lead can start from eight rows, so there are 720 lead heads, and all of them once are 8 extents. We leave 90-EXTRA of them out,
// at most one of each lead, so that the others can be joined with the calls, each used once, in one round block. SAT solver (cadical); round blocks that are too short are forbidden as they turn up.
// MOST: at most so many calls in a part. The touch is rung again row by row and its rows are counted.
#include <cadical/cadical.hpp>
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <random>
#include <set>
#include <string>
#include <vector>
using namespace std;
typedef string Row;
static Row change(Row r, string pl) { for (int i = 0; i < 6; ) { if (pl.find('1'+i) != string::npos) i++; else { swap(r[i], r[i+1]); i += 2; } } return r; }
int main(int n, char **v) {
    string calls = v[1], pe = v[3]; int extra = atoi(v[2]); double limit = atof(v[4]); int seed = atoi(v[5]); map<char, string> pn{{'.', "16"}, {'B', "14"}, {'S', "1456"}, {'F', "36"}, {'T', "1236"}}; vector<string> lead{"34", "12", "34", "", "34", "12", "34"};
    auto ren = [&](Row x, const Row &g) { for (char &c : x) c = g[c-'1']; return x; }; vector<Row> G{"123456"}; while (true) { Row h = ren(G.back(), pe); if (h == G[0]) break; G.push_back(h); } int P = G.size();
    vector<Row> rep; map<Row, pair<int, int>> id; Row r = "123456"; do if (!id.count(r)) { for (int g = 0; g < P; g++) id[ren(r, G[g])] = {(int)rep.size(), g}; rep.push_back(r); } while (next_permutation(r.begin(), r.end())); int S = rep.size();
    auto leadof = [&](Row x) { set<Row> b{x}; for (auto &p : lead) { x = change(x, p); b.insert(x); } return b; }; map<set<Row>, int> cells; vector<int> size; vector<int> cell(S); // divisions modulo the part end
    for (int i = 0; i < S; i++) { int k = -1; set<set<Row>> im; for (auto &g : G) im.insert(leadof(ren(rep[i], g))); for (auto &b : im) if (cells.count(b)) k = cells[b]; if (k < 0) { k = size.size(); size.push_back(im.size()); for (auto &b : im) cells[b] = k; } cell[i] = k; } int Z = size.size(); if (cells.size() != 90) return 1;
    for (int x : size) if (x != P) { printf("a lead is its own image\n"); return 1; } if (extra % P) { printf("does not divide\n"); return 1; }
    struct Arc { int a, b, h; char c; }; vector<Arc> arc; vector<vector<int>> out(S), in(S), of(Z); for (int i = 0; i < S; i++) { Row x = rep[i]; for (auto &p : lead) x = change(x, p); for (char c : calls) { auto q = id.at(change(x, pn[c])); out[i].push_back(arc.size()); in[q.first].push_back(arc.size()); of[cell[i]].push_back(arc.size()); arc.push_back({i, q.first, q.second, c}); } }
    CaDiCaL::Solver s; s.set("quiet", 1); s.set("seed", seed); int nv = arc.size(); auto cl = [&](vector<int> c) { for (int x : c) s.add(x); s.add(0); };
    auto amo = [&](const vector<int> &q) { for (size_t i = 0; i < q.size(); i++) for (size_t j = 0; j < i; j++) cl({-q[i], -q[j]}); };
    vector<int> off(S); for (int i = 0; i < S; i++) off[i] = ++nv; for (int i = 0; i < S; i++) for (int side = 0; side < 2; side++) { vector<int> q{off[i]}; for (int a : side ? out[i] : in[i]) q.push_back(a+1); amo(q); cl(q); } cl({-off[id["123456"].first]});
    { vector<vector<int>> q(Z); for (int i = 0; i < S; i++) q[cell[i]].push_back(off[i]); for (auto &x : q) amo(x); }
    { int m = (90-extra)/P; vector<int> c(m+2); c[0] = ++nv; cl({c[0]}); for (int j = 1; j <= m+1; j++) { c[j] = ++nv; cl({-c[j]}); } for (int x : off) { vector<int> d(m+2); d[0] = c[0]; for (int j = 1; j <= m+1; j++) { d[j] = ++nv; cl({-c[j], d[j]}); cl({-x, -c[j-1], d[j]}); cl({-d[j], c[j], c[j-1]}); cl({-d[j], c[j], x}); } c = d; } cl({c[m]}); cl({-c[m+1]}); }
    if (n > 6) { int m = atoi(v[6]); vector<int> c(m+2); c[0] = ++nv; cl({c[0]}); for (int j = 1; j <= m+1; j++) { c[j] = ++nv; cl({-c[j]}); } for (size_t a = 0; a < arc.size(); a++) if (arc[a].c != '.') { vector<int> d(m+2); d[0] = c[0]; for (int j = 1; j <= m+1; j++) { d[j] = ++nv; cl({-c[j], d[j]}); cl({-(int)(a+1), -c[j-1], d[j]}); } c = d; } cl({-c[m+1]}); }
    auto t0 = chrono::steady_clock::now(); struct Stop : CaDiCaL::Terminator { double end; chrono::steady_clock::time_point t0; bool terminate() override { return chrono::duration<double>(chrono::steady_clock::now()-t0).count() > end; } } stop; stop.end = limit; stop.t0 = t0; s.connect_terminator(&stop); auto sec = [&]() { return chrono::duration<double>(chrono::steady_clock::now()-t0).count(); };
    int L = (630+extra)/P; map<int, long> hist; for (long tries = 1; ; tries++) { int res = s.solve(); if (res != 10) { printf("%s 7*90+%d part end %s: %s | sets %ld |", v[1], extra, pe.c_str(), res == 20 ? "none" : "time", tries-1); for (auto &x : hist) printf(" %d(%ld)", x.first, x.second); printf(" | %.0f s\n", sec()); return 0; }
        vector<int> go(S, -1); int tot = 0; for (size_t a = 0; a < arc.size(); a++) if (s.val(a+1) > 0) go[arc[a].a] = a, tot++; if (tot != L) { printf("count %d\n", tot); return 1; } vector<char> seen(S, 0); vector<vector<int>> cyc; for (int i = 0; i < S; i++) if (go[i] >= 0 && !seen[i]) { vector<int> c; int x = i, h = 0; while (!seen[x]) { seen[x] = 1; c.push_back(x); h += arc[go[x]].h; x = arc[go[x]].b; } if ((int)c.size() == L && P > 1 && h % P == 0) { vector<int> q; for (int y : c) q.push_back(-(go[y]+1)); cl(q); } cyc.push_back(c); } hist[cyc.size()]++;
        if (cyc.size() == 1) { string text; int at = id["123456"].first; for (int i = 0; i < L; i++) { text += arc[go[at]].c; at = arc[go[at]].b; } Row x = "123456", end; map<Row, int> times; for (int part = 0; part < P; part++) { for (char c : text) { times[x]++; for (auto &q : lead) { x = change(x, q); times[x]++; } x = change(x, pn[c]); } if (!part) end = x; } if (P > 1 && end == "123456") continue; int lo = 999, hi = 0; long sum = 0, more = 0; for (auto &t : times) lo = min(lo, t.second), hi = max(hi, t.second), sum += t.second, more += t.second == 8;
            printf("%s 7*90+%d: FOUND %d parts of %d divisions, part end %s: %s | rows %ld, different %zu, each %d to %d times (%ld of them 8 times), comes round %s | sets %ld | %.0f s\n", v[1], extra, P, L, end.c_str(), text.c_str(), sum, times.size(), lo, hi, more, x == "123456" ? "yes" : "NO", tries, sec()); return 0; }
        for (auto &c : cyc) { vector<char> is(S, 0); for (int x : c) is[x] = 1; vector<int> q{-(go[c[0]]+1)}; for (int x : c) for (int a : out[x]) if (!is[arc[a].b]) q.push_back(a+1); cl(q); } }
}
