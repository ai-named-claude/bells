// two_sat FILE SECONDS SEED [q ...] : complete search for the general case. FILE = CNF of cover2.py; structure in FILE.st (written by structure2.py): 720 lines "P B Qset block odd".
// Lazy cuts: (1) two groups of blocks on the same side that no plained Q-set joins: one of the two blocks changes sides, or a further Q-set leads out of the group. (2) all joined, but not one round block on each side: this choice of Q-sets is forbidden (with its images under the symmetries in FILE.sy).
// q ... : literals fixed for this run (positive = plained), for splitting.
#include <cadical/cadical.hpp>
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <functional>
#include <map>
#include <string>
#include <vector>
using namespace std;
static FILE *logf = 0;   // with CUTS=FILE in the environment the added conditions are written there
int main(int argc, char **argv) {
    CaDiCaL::Solver s; if (getenv("CUTS")) logf = fopen(getenv("CUTS"), "w"); auto A = [&](int l) { s.add(l); if (logf) fprintf(logf, l ? "%d " : "%d\n", l); }; s.set("quiet", 1); s.set("seed", atoi(argv[3])); int vars; if (s.read_dimacs(argv[1], vars)) return 1;
    int P[720], B[720], Q[720], bo[720], odd[720]; FILE *f = fopen((string(argv[1]) + ".st").c_str(), "r"); for (int i = 0; i < 720; i++) if (fscanf(f, "%d%d%d%d%d", P + i, B + i, Q + i, bo + i, odd + i) != 5) return 1; fclose(f);
    vector<vector<int>> sym; f = fopen((string(argv[1]) + ".sy").c_str(), "r"); if (f) { vector<int> v(144); while (true) { bool ok = true; for (int &x : v) ok = ok && fscanf(f, "%d", &x) == 1; if (!ok) break; sym.push_back(v); } fclose(f); }
    vector<vector<int>> qb(144); vector<int> qodd(144); for (int i = 0; i < 720; i++) qb[Q[i]].push_back(bo[i]), qodd[Q[i]] = odd[i];
    for (int i = 4; i < argc; i++) { s.add(atoi(argv[i])); s.add(0); }
    struct T : CaDiCaL::Terminator { chrono::steady_clock::time_point stop; bool terminate() override { return chrono::steady_clock::now() > stop; } } term; auto t0 = chrono::steady_clock::now(); term.stop = t0 + chrono::milliseconds(long(atof(argv[2]) * 1000)); s.connect_terminator(&term);
    long rounds = 0, whole = 0, cuts = 0; map<int, long> cyc; const char *end = "time"; auto side = [](int b) { return 145 + b; };
    while (true) {
        int res = s.solve(); if (res == 20) { end = "IMPOSSIBLE"; break; } if (res != 10) break; rounds++;
        vector<char> on(144), out(120); for (int q = 0; q < 144; q++) on[q] = s.val(q + 1) > 0; for (int b = 0; b < 120; b++) out[b] = s.val(side(b)) > 0;
        vector<int> up(120); for (int i = 0; i < 120; i++) up[i] = i; function<int(int)> fd = [&](int x) { return up[x] == x ? x : up[x] = fd(up[x]); };
        for (int q = 0; q < 144; q++) if (on[q]) for (int b : qb[q]) up[fd(b)] = fd(qb[q][0]);
        map<int, vector<int>> comp; for (int b = 0; b < 120; b++) comp[fd(b)].push_back(b); int n[2] = {0, 0}; for (auto &p : comp) n[(int)out[p.first]]++;
        if (n[0] > 1 || n[1] > 1) { for (auto &p : comp) { int o = out[p.first]; if (n[o] < 2) continue; vector<int> lead; for (int q = 0; q < 144; q++) if (qodd[q] == o) { int in = 0; for (int b : qb[q]) in += fd(b) == p.first; if (in && in < 5) lead.push_back(q + 1); }
                for (auto &r : comp) if (r.first != p.first && out[r.first] == o) { int sg = o ? -1 : 1; A(sg * side(p.second[0])); A(sg * side(r.second[0])); for (int l : lead) A(l); A(0); cuts++; } } continue; }
        whole++; vector<char> seen(720, 0); int k = 0; for (int i = 0; i < 720; i++) if (odd[i] == out[bo[i]] && !seen[i]) { k++; int x = i; while (!seen[x]) { seen[x] = 1; x = on[Q[x]] ? P[x] : B[x]; } } cyc[k]++; int no = 0; for (char c : out) no += c;
        if (k == 1 + (no > 0 && no < 120)) { printf("FOUND %d blocks out of course, Q-sets:", no); for (int q = 0; q < 144; q++) if (on[q]) printf(" %d", q); printf("\n"); end = "FOUND"; break; }
        auto forbid = [&](const vector<int> *g) { for (int q = 0; q < 144; q++) if (on[q]) A(-(g ? (*g)[q] : q) - 1); A(0); }; if (sym.empty()) forbid(0); for (auto &g : sym) forbid(&g);
    }
    if (logf) fclose(logf);
    printf("%s", end); for (int i = 4; i < argc; i++) printf(" %s", argv[i]); printf(" | %.1f s, %ld rounds, %ld cuts, all joined %ld times; round blocks then:", chrono::duration<double>(chrono::steady_clock::now() - t0).count(), rounds, cuts, whole); for (auto &p : cyc) printf(" %d(%ld)", p.first, p.second); printf("\n");
}
