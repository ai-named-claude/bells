// plans FILE SECONDS [MAX] : goes through ALL complete parts of one plan (a file of plans.py): round paths of leads, up to the part ends, with every orbit of rows once.
// For each part: e = its part end. Every pair of bobs x, z with S(x) = B(z) can become a pair of singles (and back); that joins copy g of the part with copy g c.
// So all copies can be joined to one peal by such exchanges alone if and only if e and all the c together generate the whole group G. "reach" = size of what they generate (how many parts hang together).
// Reach with Q-sets = the same if five plain leads of a Q-set may also become bobs, or five bobs plain leads (necessary for a peal, not sufficient).
#include <algorithm>
#include <bitset>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <set>
#include <string>
#include <vector>
using namespace std;
struct Arc { int from, to, g, c; bitset<5040> rows; };
int G, N, R, A; vector<vector<int>> mul_; vector<int> inv; vector<string> type_; vector<vector<int>> mate; vector<Arc> arcs; vector<vector<int>> from_, byrow;
int L; vector<int> path, elt; bitset<5040> have; long found = 0, nodes = 0; double limit; long maxfound; chrono::steady_clock::time_point t0; bool stop = false;
map<string, long> hist; map<string, string> example; map<vector<int>, int> memo;
static int id_;
static int span_(vector<int> gens) { sort(gens.begin(), gens.end()); gens.erase(unique(gens.begin(), gens.end()), gens.end()); auto it = memo.find(gens); if (it != memo.end()) return it->second;
    vector<char> in(G, 0); vector<int> todo = {id_}; in[id_] = 1; for (size_t i = 0; i < todo.size(); i++) for (int g : gens) { int y = mul_[todo[i]][g]; if (!in[y]) in[y] = 1, todo.push_back(y); } return memo[gens] = todo.size(); }
static void report(int e) {
    found++; vector<int> where(N, -1), call(N, -1); for (int i = 0; i < L; i++) where[arcs[path[i]].from] = i, call[arcs[path[i]].from] = arcs[path[i]].c;
    vector<int> gens = {e}, more; int swaps = 0; auto link = [&](int i, int j, int c) { return mul_[mul_[elt[i]][c]][inv[elt[where[j]]]]; };
    for (int i = 0; i < L; i++) { int s = arcs[path[i]].from, c = arcs[path[i]].c, z = mate[s][0]; if (c && where[z] >= 0 && call[z] == c) gens.push_back(link(i, z, mate[s][1])), swaps++; }
    more = gens; for (int i = 0; i < L; i++) { int s = arcs[path[i]].from, c = arcs[path[i]].c; if (c == 2) continue; bool all = true; for (int k = 1; k <= 4; k++) { int z = mate[s][2 * k]; all = all && where[z] >= 0 && call[z] == c; } if (all) for (int k = 1; k <= 4; k++) more.push_back(link(i, mate[s][2 * k], mate[s][2 * k + 1])); }
    int r = span_(gens), q = span_(more); char key[200]; snprintf(key, sizeof key, "reach %3d, with Q-sets %3d, part end %s", r, q, type_[e].c_str()); hist[key]++;
    if (!example.count(key)) { string s; for (int i = 0; i < L; i++) s += "pbs"[arcs[path[i]].c]; example[key] = s + " start " + to_string(arcs[path[0]].from); }
}
static void go(int s, int a) {
    if (stop) return; if ((++nodes & 65535) == 0 && chrono::duration<double>(chrono::steady_clock::now() - t0).count() > limit) { stop = true; return; }
    if ((int)path.size() == L) { if (s == arcs[path[0]].from) { report(a); if (maxfound && found >= maxfound) stop = true; } return; }
    for (int i : from_[s]) { Arc &x = arcs[i]; if ((x.rows & have).any()) continue; have |= x.rows; path.push_back(i); elt.push_back(a); go(x.to, mul_[a][x.g]); path.pop_back(); elt.pop_back(); have &= ~x.rows; }
}
int main(int argc, char **argv) {
    FILE *f = fopen(argv[1], "r"); if (!f || fscanf(f, "%d%d%d%d", &G, &N, &R, &A) != 4) return 1; limit = atof(argv[2]); maxfound = argc > 3 ? atol(argv[3]) : 0; mul_.assign(G, vector<int>(G)); for (auto &v : mul_) for (int &x : v) if (fscanf(f, "%d", &x) != 1) return 1;
    type_.resize(G); char buf[64]; for (auto &s : type_) { if (fscanf(f, "%63s", buf) != 1) return 1; s = buf; } mate.assign(N, vector<int>(10)); for (auto &v : mate) for (int &x : v) if (fscanf(f, "%d", &x) != 1) return 1;
    for (int g = 0; g < G; g++) if (mul_[g][g] == g) id_ = g; inv.resize(G); for (int g = 0; g < G; g++) for (int h = 0; h < G; h++) if (mul_[g][h] == id_) inv[g] = h;
    from_.resize(N); byrow.resize(R); for (int i = 0; i < A; i++) { Arc a; if (fscanf(f, "%d%d%d%d", &a.from, &a.to, &a.g, &a.c) != 4) return 1; for (int k = 0; k < 14; k++) { int r; if (fscanf(f, "%d", &r) != 1) return 1; a.rows[r] = 1; byrow[r].push_back(i); } arcs.push_back(a); from_[a.from].push_back(i); }
    L = 360 / G; if (R != 14 * L) return 2; t0 = chrono::steady_clock::now(); size_t best = 0; for (int r = 0; r < R; r++) if (byrow[r].size() < byrow[best].size()) best = r;
    for (int i : byrow[best]) { Arc &x = arcs[i]; have = x.rows; path = {i}; elt = {id_}; go(x.to, x.g); }   // every complete part has exactly one lead with this row: so each is found once
    printf("%s: %d parts of %d leads: %ld complete parts%s, %ld steps, %.1f s\n", argv[1], G, L, found, stop ? " SO FAR (stopped)" : ", ALL", nodes, chrono::duration<double>(chrono::steady_clock::now() - t0).count());
    for (auto &p : hist) printf("   %8ld  %s   e.g. %s\n", p.second, p.first.c_str(), example[p.first].c_str());
}
