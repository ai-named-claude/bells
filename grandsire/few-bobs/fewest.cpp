// fewest MOSTBOBS SECONDS SEED [CALLS] : an extent of Grandsire Triples in one round block from plain leads, bobs and ordinary singles with at most MOSTBOBS bobs. No parts are assumed. CALLS: a known extent (letters p b s) from which the search starts;
// or rows with a comma between them: the plain leads leave their trips at the fives of these rows and nowhere else (rounds must be one of them).
// The unknowns are not the leads but what README.md calls fives and fours: f[five] = the five ends of a five are left with plain leads; w[four] = the four ends z, S(z), T(z), U(z) are joined by two bobs and not by two singles; and the direction of
// each of the 360 trips. SAT solver (cadical). A set of trips that is closed in itself is forbidden as it turns up. "none" is a complete answer. An extent that is found is rung row by row and its rows are counted.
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
static vector<Row> lead(Row x, char c, Row &next) { vector<Row> o; vector<string> pn{"3", "1", "7", "1", "7", "1", "7", "1", "7", "1", "7", "1"}; pn.insert(pn.end(), E[c].begin(), E[c].end()); for (auto &p : pn) { o.push_back(x); x = change(x, p); } next = x; return o; }
int main(int n, char **v) {
    if (n < 4) return 1; int most = atoi(v[1]); double limit = atof(v[2]); int seed = atoi(v[3]); vector<Row> rows; map<Row, int> id; Row r = "1234567"; do { id[r] = rows.size(); rows.push_back(r); } while (next_permutation(r.begin()+1, r.end())); int N = rows.size(); if (N != 720) return 1;
    vector<int> R(N), Ri(N), S(N), U(N); for (int i = 0; i < N; i++) R[i] = id.at(change(change(rows[i], "7"), "3")), S[i] = id.at(change(rows[i], "123")), U[i] = id.at(change(rows[i], "1")); for (int i = 0; i < N; i++) Ri[R[i]] = i;
    CaDiCaL::Solver s; s.set("quiet", 1); s.set("seed", seed); int nv = 0; auto cl = [&](const vector<int> &c) { for (int x : c) s.add(x); s.add(0); };
    vector<int> f(N, 0), w(N, 0), e(N, 0); for (int i = 0; i < N; i++) if (!f[i]) { nv++; for (int k = 0, x = i; k < 5; k++, x = R[x]) f[x] = nv; } for (int i = 0; i < N; i++) if (!w[i]) { nv++; for (int x : {i, S[i], U[i], S[U[i]]}) w[x] = nv; } for (int i = 0; i < N; i++) if (!e[i]) { nv++; e[i] = nv; e[U[i]] = -nv; }          // e[x]: its trip is entered at x
    struct Link { int a, b, var; char c; }; vector<Link> link; vector<int> bobs; for (int i = 0; i < N; i++) if (i < U[i]) cl({-f[i], -f[U[i]]});
    for (int x = 0; x < N; x++) { int a = Ri[U[x]]; link.push_back({x, a, f[x], 'p'}); cl({-f[x], -e[x]}); cl({-f[x], e[a]}); }                                               // plain: left at x, entered at a
    for (int z = 0; z < N; z++) { int t = S[U[z]]; vector<int> P{f[z], f[S[z]], f[t], f[U[z]]};
        if (z < S[z]) { int q = ++nv; for (int p : P) cl({-q, -p}); cl({-q, -w[z]}); auto c = P; c.push_back(w[z]); c.push_back(q); cl(c); link.push_back({Ri[z], Ri[S[z]], q, 's'}); cl({-q, e[Ri[z]], e[Ri[S[z]]]}); cl({-q, -e[Ri[z]], -e[Ri[S[z]]]}); }
        if (z < U[z]) { int q = ++nv; cl({-q, -f[z]}); cl({-q, -f[U[z]]}); cl({-q, f[S[z]], f[t], w[z]}); cl({f[z], f[U[z]], -f[S[z]], q}); cl({f[z], f[U[z]], -f[t], q}); cl({f[z], f[U[z]], -w[z], q}); bobs.push_back(q); link.push_back({Ri[z], Ri[U[z]], q, 'b'}); cl({-q, e[Ri[z]], e[Ri[U[z]]]}); cl({-q, -e[Ri[z]], -e[Ri[U[z]]]}); } }
    for (int i = 0; i < N; i++) { bool first = true; for (int x : {S[i], U[i], S[U[i]]}) first &= i < x; if (first) for (int p : {f[i], f[S[i]], f[U[i]], f[S[U[i]]]}) cl({-w[i], -p}); }                                                  // w says nothing where a plain lead is: then it is false
    cl({f[0]});                                                                                                                                                                // without any plain lead there is no extent (called.py); rename the bells so that rounds lies in P
    { vector<int> c(most+2); c[0] = ++nv; cl({c[0]}); for (int j = 1; j <= most+1; j++) { c[j] = ++nv; cl({-c[j]}); } for (int x : bobs) { vector<int> d(most+2); d[0] = c[0]; for (int j = 1; j <= most+1; j++) { d[j] = ++nv; cl({-c[j], d[j]}); cl({-x, -c[j-1], d[j]}); cl({-d[j], c[j], c[j-1]}); cl({-d[j], c[j], x}); } c = d; } cl({-c[most+1]}); }
    vector<vector<int>> at(N); for (size_t k = 0; k < link.size(); k++) at[link[k].a].push_back(k), at[link[k].b].push_back(k);
    if (n > 4 && v[4][0] == '1') { set<int> on; string t = v[4]; for (size_t i = 0; i+7 <= t.size(); i += 8) on.insert(f[id.at(t.substr(i, 7))]); for (int x : f) cl({on.count(x) ? x : -x}); }              // the plain leads are given
    else if (n > 4) { string t = v[4]; Row h = "1234567"; vector<Row> hs; for (char c : t) { hs.push_back(h); Row e2; lead(h, c, e2); h = e2; } if (h != "1234567" || t.size() != 360) return 1; int k = t.find('p'); Row x0 = rows[U[Ri[id.at(hs[k])]]], back = "1234567"; for (int i = 0; i < 7; i++) back[x0[i]-'1'] = '1'+i;   // that plain lead leaves its trip at rounds
        vector<char> val(nv+1, 0); for (int i = 0; i < 360; i++) { Row g = hs[i]; for (char &c : g) c = back[c-'1']; int a = Ri[id.at(g)], x = U[a]; val[abs(e[a])] = e[a] > 0; if (t[i] == 'p') val[f[x]] = 1; if (t[i] == 'b') val[w[R[x]]] = 1; } for (int z = 0; z < N; z++) if (val[f[z]]) val[w[z]] = 0; int m = 0; for (int x : f) m = max(m, x); for (int x : w) m = max(m, x); for (int x : e) m = max(m, abs(x)); for (int i = 1; i <= m; i++) s.phase(val[i] ? i : -i); }
    auto t0 = chrono::steady_clock::now(); struct Stop : CaDiCaL::Terminator { double end; chrono::steady_clock::time_point t0; bool terminate() override { return chrono::duration<double>(chrono::steady_clock::now()-t0).count() > end; } } stop; stop.end = limit; stop.t0 = t0; s.connect_terminator(&stop); auto sec = [&]() { return chrono::duration<double>(chrono::steady_clock::now()-t0).count(); };
    map<int, long> hist; long sets = 0; while (true) { int res = s.solve(); if (res != 10) { printf("at most %d bobs: %s | sets %ld |", most, res == 20 ? "none" : "time", sets); int k = 0; for (auto &p : hist) if (k++ < 12) printf(" %d(%ld)", p.first, p.second); printf(" | %.0f s\n", sec()); return 0; }
        sets++; vector<int> to(N, -1); vector<char> how(N, 0); for (auto &l : link) if (s.val(l.var) > 0) { if (to[l.a] >= 0 || to[l.b] >= 0) { printf("an end twice\n"); return 1; } to[l.a] = l.b; to[l.b] = l.a; how[l.a] = how[l.b] = l.c; } for (int x : to) if (x < 0) { printf("an end without a link\n"); return 1; }
        vector<int> block(N, -1); int nb = 0; vector<string> text; vector<int> first; for (int a = 0; a < N; a++) if (block[a] < 0 && (e[a] > 0 ? s.val(e[a]) > 0 : s.val(-e[a]) < 0)) { string t; int x = a; do { block[x] = block[U[x]] = nb; t += how[U[x]]; x = to[U[x]]; } while (x != a); text.push_back(t); first.push_back(a); nb++; } hist[nb]++;
        if (nb == 1) { Row h = "1234567", nx; set<Row> all; for (char c : text[0]) { for (auto &y : lead(h, c, nx)) all.insert(y); h = nx; } printf("at most %d bobs: EXTENT with %ld bobs, %ld singles, %ld plain leads: %s | rows %zu, comes round %s | sets %ld | %.0f s\n", most, (long)count(text[0].begin(), text[0].end(), 'b'), (long)count(text[0].begin(), text[0].end(), 's'), (long)count(text[0].begin(), text[0].end(), 'p'), text[0].c_str(), all.size(), h == "1234567" ? "yes" : "NO", sets, sec()); return 0; }
        for (int k = 0; k < nb; k++) { set<int> c; for (int x = 0; x < N; x++) if (block[x] == k) for (int l : at[x]) if ((block[link[l].a] == k) != (block[link[l].b] == k)) c.insert(link[l].var); cl(vector<int>(c.begin(), c.end())); } }
}
