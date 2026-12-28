// most CALLS LOW HIGH MINLEADS MAXLEADS PARTEND SECONDS SEED : a round block of whole leads of Grandsire Triples in which every row comes at least LOW and at most HIGH times, with MINLEADS to MAXLEADS leads in all.
// CALLS: letters from p = 7.1 (plain), b = 3.1 (bob), s = 3.123 (single). In equal parts with the part end PARTEND (1234567: no parts). The same lead with the same ending is used once at most. SAT solver (cadical); blocks that don't hang
// together are joined or forbidden as they turn up. "none" is a complete answer to that. The touch is rung again row by row and its rows are counted.
#include <cadical/cadical.hpp>
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <set>
#include <string>
#include <vector>
using namespace std;
typedef string Row;
static Row change(Row r, const string &pl) { for (int i = 0; i < 7; ) { if (pl.find('1'+i) != string::npos) i++; else { swap(r[i], r[i+1]); i += 2; } } return r; }
static map<char, vector<string>> E{{'p', {"7", "1"}}, {'b', {"3", "1"}}, {'s', {"3", "123"}}};
static vector<Row> ring(Row x, char c, Row &next) { vector<Row> o; vector<string> pn{"3", "1", "7", "1", "7", "1", "7", "1", "7", "1", "7", "1"}; pn.insert(pn.end(), E[c].begin(), E[c].end()); for (auto &p : pn) { o.push_back(x); x = change(x, p); } next = x; return o; }
int main(int n, char **v) {
    if (n < 9) return 1; string calls = v[1], pe = v[6]; int lo = atoi(v[2]), hi = atoi(v[3]), lmin = atoi(v[4]), lmax = atoi(v[5]); double limit = atof(v[7]); int seed = atoi(v[8]);
    auto ren = [&](Row x, const Row &g) { for (char &c : x) c = g[c-'1']; return x; }; vector<Row> G{"1234567"}; while (true) { Row h = ren(G.back(), pe); if (h == G[0]) break; G.push_back(h); } int P = G.size(); if (pe[0] != '1' || lmin % P || lmax % P) return 1;
    map<Row, int> rid; map<Row, pair<int, int>> hid; vector<Row> heads; int R = 0; Row r = "1234567"; do { if (!rid.count(r)) { for (auto &g : G) rid[ren(r, g)] = R; R++; } if (r[0] == '1' && !hid.count(r)) { for (int g = 0; g < P; g++) hid[ren(r, G[g])] = {(int)heads.size(), g}; heads.push_back(r); } } while (next_permutation(r.begin(), r.end())); int S = heads.size();
    struct Arc { int a, b, h; char c; }; vector<Arc> arc; vector<vector<int>> out(S), in(S), over(R); for (int i = 0; i < S; i++) for (char c : calls) { Row e; int k = arc.size()+1; for (auto &x : ring(heads[i], c, e)) over[rid.at(x)].push_back(k); auto t = hid.at(e); out[i].push_back(k); in[t.first].push_back(k); arc.push_back({i, t.first, t.second, c}); }
    CaDiCaL::Solver s; s.set("quiet", 1); s.set("seed", seed); int nv = arc.size(); auto cl = [&](const vector<int> &c) { for (int x : c) s.add(x); s.add(0); };
    auto count = [&](const vector<int> &q, int top) { vector<int> c(top+1); c[0] = ++nv; cl({c[0]}); for (int j = 1; j <= top; j++) { c[j] = ++nv; cl({-c[j]}); } for (int x : q) { vector<int> d(top+1); d[0] = c[0]; for (int j = 1; j <= top; j++) { d[j] = ++nv; cl({-c[j], d[j]}); cl({-x, -c[j-1], d[j]}); cl({-d[j], c[j], c[j-1]}); cl({-d[j], c[j], x}); } c = d; } return c; };   // c[j]: at least j of them
    set<vector<int>> had; for (auto &q : over) { sort(q.begin(), q.end()); if (!had.insert(q).second) continue; if (lo == 1) cl(q); auto c = count(q, hi+1); if (lo) cl({c[lo]}); cl({-c[hi+1]}); }
    for (int i = 0; i < S; i++) { int t = out[i].size(); auto a = count(out[i], t), b = count(in[i], t); for (int j = 1; j <= t; j++) cl({-a[j], b[j]}), cl({a[j], -b[j]}); }                    // as many come as go
    { vector<int> all; for (size_t a = 0; a < arc.size(); a++) all.push_back(a+1); auto c = count(all, lmax/P+1); cl({c[lmin/P]}); cl({-c[lmax/P+1]}); }
    auto t0 = chrono::steady_clock::now(); struct Stop : CaDiCaL::Terminator { double end; chrono::steady_clock::time_point t0; bool terminate() override { return chrono::duration<double>(chrono::steady_clock::now()-t0).count() > end; } } stop; stop.end = limit; stop.t0 = t0; s.connect_terminator(&stop); auto sec = [&]() { return chrono::duration<double>(chrono::steady_clock::now()-t0).count(); };
    map<int, long> hist; for (long tries = 1; ; tries++) {
        int res = s.solve(); if (res != 10) { printf("%s each row %d to %d times, %d to %d leads, part end %s: %s | sets %ld |", v[1], lo, hi, lmin, lmax, pe.c_str(), res == 20 ? "none" : "time", tries-1); int k = 0; for (auto &x : hist) if (k++ < 12) printf(" %d(%ld)", x.first, x.second); printf(" | %.0f s\n", sec()); return 0; }
        vector<vector<int>> go(S); int tot = 0; for (size_t a = 0; a < arc.size(); a++) if (s.val(a+1) > 0) go[arc[a].a].push_back(a), tot++; vector<int> comp(S, -1); int nc = 0; vector<vector<int>> where; for (int i = 0; i < S; i++) if (go[i].size() && comp[i] < 0) { vector<int> st{i}, q; comp[i] = nc; while (st.size()) { int x = st.back(); st.pop_back(); q.push_back(x); for (int a : go[x]) if (comp[arc[a].b] < 0) comp[arc[a].b] = nc, st.push_back(arc[a].b); } where.push_back(q); nc++; }
        hist[nc]++; if (nc > 1) { for (auto &q : where) { vector<int> c{-(go[q[0]][0]+1)}; vector<char> is(S, 0); for (int x : q) is[x] = 1; for (int x : q) for (int a : out[x]) if (!is[arc[a-1].b]) c.push_back(a); cl(c); } continue; }
        // one piece: walk every lead once (Hierholzer); the part end is what the whole walk adds up to
        vector<size_t> at(S, 0); vector<pair<int, int>> st{{where[0][0], -1}}; vector<int> walk; while (st.size()) { int x = st.back().first; if (at[x] < go[x].size()) { int a = go[x][at[x]++]; st.push_back({arc[a].b, a}); } else { if (st.back().second >= 0) walk.push_back(st.back().second); st.pop_back(); } } reverse(walk.begin(), walk.end()); if ((int)walk.size() != tot) return 1;
        int h = 0; string text; for (int a : walk) h += arc[a].h, text += arc[a].c; int g = 0; { int a = h % P, b = P; while (b) { int t = a % b; a = b; b = t; } g = a; } if (g != 1 && P > 1) { vector<int> c; for (int a : walk) c.push_back(-(a+1)); cl(c); continue; }
        Row x = "1234567", next; map<Row, int> times; for (int p = 0; p < P; p++) for (char c : text) { for (auto &y : ring(x, c, next)) times[y]++; x = next; } int l = 999, u = 0; long sum = 0; for (auto &t : times) l = min(l, t.second), u = max(u, t.second), sum += t.second; if (times.size() < 5040) l = 0;
        printf("%s: FOUND %d parts of %d leads, part end %s: %s | rows %ld, different %zu, each %d to %d times, comes round %s | sets %ld | %.0f s\n", v[1], P, tot, pe.c_str(), text.c_str(), sum, times.size(), l, u, x == "1234567" ? "yes" : "NO", tries, sec()); fflush(stdout); return 0;
    }
}
