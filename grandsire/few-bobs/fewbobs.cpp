// fewbobs MOSTBOBS SECONDS SEED PARTEND : an extent of Grandsire Triples from plain leads (7.1), bobs (3.1) and ordinary singles (3.123), every row once, in one round block, with at most MOSTBOBS bobs, in equal parts with the part end PARTEND
// (1234567: no parts). SAT solver (cadical); round blocks that are too short are forbidden as they turn up. "none" is a complete answer to that. An extent that is found is rung again row by row.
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
int main(int n, char **v) {
    string ends = "pbs"; int most = atoi(v[1]); double limit = atof(v[2]); int seed = atoi(v[3]); string pe = n > 4 ? v[4] : "1234567"; map<char, vector<string>> E{{'p', {"7", "1"}}, {'b', {"3", "1"}}, {'s', {"3", "123"}}}; vector<string> body{"3", "1", "7", "1", "7", "1", "7", "1", "7", "1", "7", "1"};
    auto ren = [&](Row x, const Row &g) { for (char &c : x) c = g[c-'1']; return x; }; vector<Row> G{"1234567"}; while (true) { Row h = ren(G.back(), pe); if (h == G[0]) break; G.push_back(h); } int P = G.size();
    map<Row, int> rid; map<Row, pair<int, int>> hid; vector<Row> rep, heads; Row r = "1234567"; do { if (!rid.count(r)) { for (auto &g : G) rid[ren(r, g)] = rep.size(); rep.push_back(r); } if (r[0] == '1' && !hid.count(r)) { for (int g = 0; g < P; g++) hid[ren(r, G[g])] = {(int)heads.size(), g}; heads.push_back(r); } } while (next_permutation(r.begin(), r.end())); int S = heads.size(), R = rep.size();
    if (pe[0] != '1') { printf("the part end must keep the treble\n"); return 1; } struct Arc { int a, b, h; char c; }; vector<Arc> arc; vector<vector<int>> out(S), in(S), cover(R);
    for (int i = 0; i < S; i++) for (char c : ends) { Row x = heads[i]; vector<int> rows; auto pns = body; pns.insert(pns.end(), E[c].begin(), E[c].end()); for (auto &p : pns) { rows.push_back(rid.at(x)); x = change(x, p); } set<int> u(rows.begin(), rows.end()); if (u.size() != 14) continue; int k = arc.size(); for (int y : rows) cover[y].push_back(k); auto t = hid.at(x); out[i].push_back(k); in[t.first].push_back(k); arc.push_back({i, t.first, t.second, c}); }
    CaDiCaL::Solver s; s.set("quiet", 1); s.set("seed", seed); auto cl = [&](const vector<int> &c) { for (int x : c) s.add(x); s.add(0); }; set<vector<int>> done; for (auto &c : cover) { vector<int> q; for (int a : c) q.push_back(a+1); sort(q.begin(), q.end()); if (!done.insert(q).second) continue; cl(q); for (size_t i = 0; i < q.size(); i++) for (size_t j = 0; j < i; j++) cl({-q[i], -q[j]}); }
    for (int i = 0; i < S; i++) { vector<int> o, e; for (int a : out[i]) o.push_back(a+1); for (int a : in[i]) e.push_back(a+1); for (int x : o) { auto q = e; q.push_back(-x); cl(q); } for (int x : e) { auto q = o; q.push_back(-x); cl(q); } }
    { int nv = arc.size(), m = most/P; vector<int> c(m+2); c[0] = ++nv; cl({c[0]}); for (int j = 1; j <= m+1; j++) { c[j] = ++nv; cl({-c[j]}); } for (size_t a = 0; a < arc.size(); a++) if (arc[a].c == 'b') { vector<int> d(m+2); d[0] = c[0]; for (int j = 1; j <= m+1; j++) { d[j] = ++nv; cl({-c[j], d[j]}); cl({-(int)(a+1), -c[j-1], d[j]}); cl({-d[j], c[j], c[j-1]}); cl({-d[j], c[j], (int)a+1}); } c = d; } cl({-c[m+1]}); }     // not more bobs than that
    if (P == 1) { vector<int> q; for (int a : out[0]) q.push_back(a+1); cl(q); }                                              // rename the bells: a lead starts from rounds
    auto t0 = chrono::steady_clock::now(); struct Stop : CaDiCaL::Terminator { double end; chrono::steady_clock::time_point t0; bool terminate() override { return chrono::duration<double>(chrono::steady_clock::now()-t0).count() > end; } } stop; stop.end = limit; stop.t0 = t0; s.connect_terminator(&stop); auto sec = [&]() { return chrono::duration<double>(chrono::steady_clock::now()-t0).count(); };
    map<int, long> hist; long sets = 0; while (true) { int res = s.solve(); if (res != 10) { printf("at most %s bobs, part end %s: %s | sets %ld |", v[1], pe.c_str(), res == 20 ? "none" : "time", sets); for (auto &p : hist) printf(" %d(%ld)", p.first, p.second); printf(" | %.0f s\n", sec()); return 0; }
        sets++; vector<int> go(S, -1); int tot = 0; map<char, int> kinds; for (size_t a = 0; a < arc.size(); a++) if (s.val(a+1) > 0) go[arc[a].a] = a, tot++, kinds[arc[a].c]++; if (tot*P != 360) { printf("count %d\n", tot); return 1; } vector<char> seen(S, 0); vector<vector<int>> cyc; vector<int> hol; for (int i = 0; i < S; i++) if (go[i] >= 0 && !seen[i]) { vector<int> c; int x = i, h = 0; while (!seen[x]) { seen[x] = 1; c.push_back(x); h += arc[go[x]].h; x = arc[go[x]].b; } cyc.push_back(c); hol.push_back(h % P); }
        int g = P; if (cyc.size() == 1) for (int a = hol[0], b = P; ; ) { if (!b) { g = a; break; } int c = a % b; a = b; b = c; } bool whole = cyc.size() == 1 && (P == 1 || g == 1); hist[cyc.size()]++;
        if (whole) { int f = cyc[0][0]; string text; int at = f; for (int i = 0; i < tot; i++) { text += arc[go[at]].c; at = arc[go[at]].b; } Row x = heads[f]; set<Row> all; for (int p = 0; p < P; p++) for (char c : text) { auto pns = body; pns.insert(pns.end(), E[c].begin(), E[c].end()); for (auto &q : pns) { all.insert(x); x = change(x, q); } } printf("at most %s bobs, part end %s: EXTENT with %ld bobs and %ld singles, %d parts of %d leads: %s | rows %zu, comes round %s | sets %ld | %.0f s\n", v[1], pe.c_str(), P*(long)count(text.begin(), text.end(), 'b'), P*(long)count(text.begin(), text.end(), 's'), P, tot, text.c_str(), all.size(), x == heads[f] ? "yes" : "NO", sets, sec()); return 0; }
        for (size_t k = 0; k < cyc.size(); k++) { auto &c = cyc[k]; vector<char> is(S, 0); for (int x : c) is[x] = 1; vector<int> q; if (cyc.size() == 1) for (int x : c) q.push_back(-(go[x]+1)); else { q.push_back(-(go[c[0]]+1)); for (int x : c) for (int a : out[x]) if (!is[arc[a].b]) q.push_back(a+1); } cl(q); } }
}
