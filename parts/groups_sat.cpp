// groups_sat FILE SECONDS SEED : as parts_sat, for a plan written by groups_write.py. Counts by which relabelling ONE COMPLETE part ends, by type; "!" behind a type = groups.py says never.
// FILE: states S, row classes R, order n, arcs A; then per arc: from, to, shift, number of classes, classes.
// Wanted: arcs that form one single round block through every class once; k = sum of the shifts modulo n. k prime to n: an exact n-part extent with part end g^k.
// Every single block that comes is counted by its k and then forbidden. When the solver says "no more", the count is complete ("ALL"), else "time".
#include <cadical/cadical.hpp>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <map>
#include <ctime>
#include <numeric>
#include <string>
using namespace std;
struct Arc { int a, b, sh; vector<int> r; };
int main(int argc, char **argv) {
    FILE *f = fopen(argv[1], "r"); int S, R, n, A; if (fscanf(f, "%d%d%d%d", &S, &R, &n, &A) != 4) return 1;
    vector<Arc> arc(A); vector<vector<int>> out(S), in(S), by(R);
    for (int i = 0; i < A; i++) { int m; if (fscanf(f, "%d%d%d%d", &arc[i].a, &arc[i].b, &arc[i].sh, &m) != 4) return 1; arc[i].r.resize(m); for (int &x : arc[i].r) { if (fscanf(f, "%d", &x) != 1) return 1; by[x].push_back(i); }
        out[arc[i].a].push_back(i); in[arc[i].b].push_back(i); }
    vector<vector<int>> mt(n, vector<int>(n)); for (auto &v : mt) for (int &x : v) if (fscanf(f, "%d", &x) != 1) return 1; vector<string> ty(n); for (auto &t : ty) { char z[64]; if (fscanf(f, "%63s", z) != 1) return 1; t = z; } map<string, long> kinds;
    double limit = atof(argv[2]); CaDiCaL::Solver s; s.set("quiet", 1); s.set("seed", atoi(argv[3])); s.set("phase", atoi(argv[3]) % 2);
    auto amo = [&](const vector<int> &v) { for (size_t i = 0; i < v.size(); i++) for (size_t j = i + 1; j < v.size(); j++) if (v[i] != v[j]) { s.add(-v[i] - 1); s.add(-v[j] - 1); s.add(0); } };
    for (auto &v : by) { for (int i : v) s.add(i + 1); s.add(0); amo(v); }
    for (int x = 0; x < S; x++) { amo(out[x]); amo(in[x]);
        for (int i : out[x]) { s.add(-i - 1); for (int j : in[x]) s.add(j + 1); s.add(0); }
        for (int i : in[x]) { s.add(-i - 1); for (int j : out[x]) s.add(j + 1); s.add(0); } }
    map<int, long> seen; map<int, string> ex; long rounds = 0, singles = 0; clock_t t0 = clock(); const char *end = "time";
    struct T : CaDiCaL::Terminator { clock_t stop; bool terminate() override { return clock() > stop; } } term; term.stop = t0 + clock_t(limit * CLOCKS_PER_SEC); s.connect_terminator(&term);
    while (true) {
        int res = s.solve(); if (res == 20) { end = "ALL"; break; } if (res != 10) break; rounds++;
        vector<int> go(S, -1); for (int i = 0; i < A; i++) if (s.val(i + 1) > 0) go[arc[i].a] = i;
        vector<char> done(S, 0); vector<vector<int>> cyc;
        for (int x = 0; x < S; x++) if (go[x] >= 0 && !done[x]) { vector<int> c; int y = x; while (!done[y]) { done[y] = 1; c.push_back(go[y]); y = arc[go[y]].b; } cyc.push_back(c); }
        if (cyc.size() == 1) { singles++; int k = -1; for (int i = 0; i < n; i++) if (ty[i] == "rounds") k = i; for (int i : cyc[0]) k = mt[k][arc[i].sh]; seen[k]++; kinds[ty[k]]++;
            if (!ex.count(k)) { string t; for (int i : cyc[0]) t += ' ' + to_string(i); ex[k] = t; }
            for (int i : cyc[0]) s.add(-i - 1); s.add(0); }
        else for (auto &c : cyc) { vector<char> ins(S, 0); for (int i : c) ins[arc[i].a] = 1; vector<int> leave; for (int i : c) for (int j : out[arc[i].a]) if (!ins[arc[j].b]) leave.push_back(j);
            s.add(-c[0] - 1); for (int j : leave) s.add(j + 1); s.add(0); }
    }
    printf("%s | sets tried %ld, complete parts %ld | they end with:", end, rounds, singles); for (auto &p : kinds) printf(" %s(%ld)", p.first.c_str(), p.second); printf("\n");
}
