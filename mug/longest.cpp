// longest CALLS DIVISIONS SECONDS SEED [SETS]: a true touch of MUG Minor of so many divisions with calls at the division ends only, in one round block, by a SAT solver (cadical).
// CALLS: letters from . = 16 (plain), B = 14, S = 1456, F = 36, T = 1236. No touch can have more than 80 divisions (bridges.py). With 80, exactly one bridge is left out at each of the 20 triples.
// Round blocks that are too short are forbidden as they turn up. "none" is a complete answer. The touch that is found is rung again row by row before it is printed.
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
static Row change(Row r, string pl) { for (int i = 0; i < 6; ) { if (pl.find('1'+i) != string::npos) i++; else { swap(r[i], r[i+1]); i += 2; } } return r; }
int main(int n, char **v) {
    string calls = v[1]; int want = atoi(v[2]); double limit = atof(v[3]); map<char, string> pn{{'.', "16"}, {'B', "14"}, {'S', "1456"}, {'F', "36"}, {'T', "1236"}}; vector<string> lead{"34", "12", "34", "", "34", "12", "34"};
    vector<Row> rows; Row r = "123456"; do rows.push_back(r); while (next_permutation(r.begin(), r.end())); map<Row, int> id; for (size_t i = 0; i < rows.size(); i++) id[rows[i]] = i; int S = 720;
    map<set<Row>, int> cells; vector<int> cell(S); vector<vector<int>> arcs(S); struct Arc { int a, b; char c; }; vector<Arc> arc; vector<vector<int>> in(S), ofcell(90); map<string, int> tr; vector<vector<int>> attri(20);
    auto triple = [&](Row x) { string t = x.substr(0, 3); sort(t.begin(), t.end()); return tr.emplace(t, tr.size()).first->second; };
    for (int i = 0; i < S; i++) { Row x = rows[i]; set<Row> b{x}; for (auto &p : lead) { x = change(x, p); b.insert(x); } if (b.size() != 8) return 1; int k = cells.emplace(b, cells.size()).first->second; cell[i] = k; if (k >= 90) return 1; for (char c : calls) { int j = id.at(change(x, pn.at(c))); arcs[i].push_back(arc.size()); in[j].push_back(arc.size()); ofcell[k].push_back(arc.size()); arc.push_back({i, j, c}); } }
    vector<set<int>> two(90); for (int i = 0; i < S; i++) { two[cell[i]].insert(triple(rows[i])); for (int a : arcs[i]) two[cell[i]].insert(triple(rows[arc[a].b])); } if (tr.size() != 20) return 1; for (int k = 0; k < 90; k++) { if (two[k].size() != 2) return 1; for (int t : two[k]) attri[t].push_back(k); }
    CaDiCaL::Solver s; s.set("quiet", 1); s.set("seed", atoi(v[4])); int nv = arc.size(); auto cl = [&](vector<int> c) { for (int x : c) s.add(x); s.add(0); }; auto amo = [&](const vector<int> &q) { for (size_t i = 0; i < q.size(); i++) for (size_t j = 0; j < i; j++) cl({-q[i], -q[j]}); };
    vector<int> used(90); for (int k = 0; k < 90; k++) { used[k] = ++nv; vector<int> q; for (int a : ofcell[k]) { q.push_back(a+1); cl({-(a+1), used[k]}); } amo(q); q.push_back(-used[k]); cl(q); }
    for (int i = 0; i < S; i++) { vector<int> o, e; for (int a : arcs[i]) o.push_back(a+1); for (int a : in[i]) e.push_back(a+1); amo(e); for (int x : o) { vector<int> q = e; q.push_back(-x); cl(q); } for (int x : e) { vector<int> q = o; q.push_back(-x); cl(q); } }
    { vector<int> q; for (int a : arcs[0]) q.push_back(a+1); cl(q); }                                              // rename the bells: a lead starts from rounds
    int miss = 90-want; for (auto &t : attri) { if (t.size() != 9) return 1; vector<int> q; for (int k : t) q.push_back(-used[k]); cl(q); if (miss == 10) amo(q); }   // nine is odd: one bridge at least is left out at every triple
    { vector<vector<int>> c(91, vector<int>(miss+2, 0)); for (int k = 0; k <= 90; k++) for (int j = 0; j <= miss+1; j++) c[k][j] = ++nv; for (int j = 1; j <= miss+1; j++) cl({-c[0][j]}); for (int k = 0; k <= 90; k++) cl({c[k][0]}); // c[k][j]: at least j of the first k divisions are left out
      for (int k = 1; k <= 90; k++) for (int j = 1; j <= miss+1; j++) { cl({-c[k-1][j], c[k][j]}); cl({used[k-1], -c[k-1][j-1], c[k][j]}); cl({-c[k][j], c[k-1][j], c[k-1][j-1]}); cl({-c[k][j], c[k-1][j], -used[k-1]}); } cl({-c[90][miss+1]}); cl({c[90][miss]}); }
    auto t0 = chrono::steady_clock::now(); auto sec = [&]() { return chrono::duration<double>(chrono::steady_clock::now()-t0).count(); }; struct Stop : CaDiCaL::Terminator { double end; chrono::steady_clock::time_point t0; bool terminate() override { return chrono::duration<double>(chrono::steady_clock::now()-t0).count() > end; } } stop; stop.end = limit; stop.t0 = t0; s.connect_terminator(&stop);
    long sets = 0; map<int, int> hist; while (true) { int res = s.solve(); if (res == 20) { printf("%s %d divisions: none | sets of round blocks looked at %ld | %.0f s\n", v[1], want, sets, sec()); return 0; } if (res != 10) { printf("%s %d divisions: time | sets %ld |", v[1], want, sets); for (auto &p : hist) printf(" %d(%d)", p.first, p.second); printf(" | %.0f s\n", sec()); return 0; }
        sets++; vector<int> go(S, -1); for (size_t a = 0; a < arc.size(); a++) if (s.val(a+1) > 0) go[arc[a].a] = a; vector<char> seen(S, 0); vector<vector<int>> cyc; int tot = 0; for (int i = 0; i < S; i++) if (go[i] >= 0 && !seen[i]) { vector<int> c; int x = i; while (!seen[x]) { seen[x] = 1; c.push_back(x); x = arc[go[x]].b; } tot += c.size(); cyc.push_back(c); } if (tot != want) { printf("count %d\n", tot); return 1; } hist[cyc.size()]++;
        if (cyc.size() == 1) { Row x = "123456"; set<Row> all; string text; long rung = 0; int at = 0; for (int i = 0; i < want; i++) { if (id[x] != at) return 1; all.insert(x); rung++; for (auto &p : lead) { x = change(x, p); all.insert(x); rung++; } char c = arc[go[at]].c; text += c; x = change(x, pn[c]); at = arc[go[at]].b; } printf("%s %d divisions: FOUND %s | rows rung %ld, different %zu, comes round %s | sets %ld | %.0f s\n", v[1], want, text.c_str(), rung, all.size(), x == "123456" ? "yes" : "NO", sets, sec()); return 0; }
        for (auto &c : cyc) { vector<char> is(S, 0); for (int x : c) is[x] = 1; vector<int> q{-(go[c[0]]+1)}; for (int x : c) for (int a : arcs[x]) if (!is[arc[a].b]) q.push_back(a+1); cl(q); } }
}
