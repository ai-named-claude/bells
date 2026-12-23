// allkinds GROUPFILE MAPFILE SECONDS SEED OUT : every weak solution with a given symmetry, up to four-state exchanges, with CaDiCaL.
// Like allsets.cpp, but the blocking clause leaves out the clumps where S has free exchanges, so a whole class of sets is blocked at once.
// Sound only if the sets that agree with S outside its exchange clumps are exactly the exchanged ones: checked for every S found (zones()).
// MAPFILE: "row class" for all 2520 states (classmap.py). OUT: full sets, 840 rows a line.
#include "kinds.h"
struct Clk : CaDiCaL::Terminator {
  chrono::steady_clock::time_point t0 = chrono::steady_clock::now(); double lim;
  double el() { return chrono::duration<double>(chrono::steady_clock::now() - t0).count(); }
  bool terminate() override { return el() > lim; }
};
// Is every set that agrees with S outside its exchange clumps a product of exchanges? One question to the solver: is there one in which
// some exchange is neither fully in its first nor fully in its second position? True if there is none.
static bool zones(const vector<char> &in, const vector<int> &F, const vector<char> &mask, const vector<vector<int>> &CL) {
  if (F.empty()) return true;
  CaDiCaL::Solver C; C.set("quiet", 1); for (auto &k : CL) { for (int x : k) C.add(x); C.add(0); }
  for (int s = 0; s < NS; s++) if (in[s] && !mask[cl[s]]) { C.add(s + 1); C.add(0); }
  int y = NS + 1; vector<int> some;
  for (int x : F) { auto &e = EX[x % 100000]; for (int h = 0; h < 8; h += 4) { C.add(-y); for (int i = 0; i < 4; i++) C.add(-e[h + i] - 1); C.add(0); } some.push_back(y++); }
  for (int l : some) C.add(l); C.add(0);
  return C.solve() == 20;
}
int main(int c, char **a) {
  FILE *f = fopen(a[1], "r"); Clk ck; ck.lim = atof(a[3]); mt19937_64 rng(atol(a[4])); int n, m; if (fscanf(f, "%d %d", &n, &m) != 2) return 1;
  build(); setup(); auto CL = clauses(); vector<int> cls(NS, -1); { ifstream g(a[2]); string r; int k; while (g >> r >> k) cls[id.at(r)] = k; }
  vector<vector<int>> C(n, vector<int>(3)), T(n, vector<int>(6)), N(3 * n, vector<int>(2)), P(3 * n);
  for (auto &x : C) for (int &y : x) if (fscanf(f, "%d", &y) != 1) return 1;
  for (auto &x : T) for (int &y : x) if (fscanf(f, "%d", &y) != 1) return 1;
  for (int s = 0; s < 3 * n; s++) { int l, k; if (fscanf(f, "%d %d %d %d", &N[s][0], &N[s][1], &l, &k) != 4) return 1; for (int t : N[s]) P[t].push_back(s); }
  for (int s = 0; s < NS; s++) if (cls[suc[s][0]] != N[cls[s]][0] || cls[suc[s][1]] != N[cls[s]][1]) { puts("map and group file do not fit"); return 1; }
  CaDiCaL::Solver S; S.set("quiet", 1); S.set("seed", (int)(rng() % 1000000)); vector<int> v(3 * n); for (int i = 0; i < 3 * n; i++) v[i] = i + 1; shuffle(v.begin(), v.end(), rng);
  vector<vector<int>> L;
  for (auto &x : C) { L.push_back({v[x[0]], v[x[1]], v[x[2]]}); for (int i = 0; i < 3; i++) for (int j = 0; j < i; j++) L.push_back({-v[x[i]], -v[x[j]]}); }
  for (auto &t : T) for (int side = 0; side < 2; side++) for (int y = 1; y < 8; y++) for (int z = 1; z < 8; z++) if (__builtin_popcount(y) + __builtin_popcount(z) == 4) {
    vector<int> k; for (int i = 0; i < 3; i++) { if (y >> i & 1) k.push_back(-v[t[3 * side + i]]); if (z >> i & 1) k.push_back(v[t[3 * (1 - side) + i]]); } L.push_back(k); }
  for (int s = 0; s < 3 * n; s++) { L.push_back({-v[s], v[N[s][0]], v[N[s][1]]}); L.push_back({-v[s], v[P[s][0]], v[P[s][1]]}); }
  shuffle(L.begin(), L.end(), rng); for (auto &k : L) { for (int x : k) S.add(x); S.add(0); } S.connect_terminator(&ck);
  FILE *o = fopen(a[5], "w"); int r; long found = 0, plainb = 0; double last = 0; map<string, int> kn;
  while ((r = S.solve()) == 10) {
    vector<char> on(3 * n), in(NS); for (int s = 0; s < 3 * n; s++) on[s] = S.val(v[s]) > 0; for (int s = 0; s < NS; s++) in[s] = on[cls[s]];
    Sol q; if (!solve_arcs(in, q)) { puts("ERROR"); return 1; }
    vector<char> mask(NC, 0); auto F = freeex(in, &mask); if (!zones(in, F, mask, CL)) { fill(mask.begin(), mask.end(), 0); plainb++; }
    set<int> k; for (int s = 0; s < NS; s++) if (in[s] && !mask[cl[s]]) k.insert(cls[s]);
    for (int s : k) S.add(-v[s]); S.add(0); found++; last = ck.el();
    auto w = in; normal(w); auto p = pack(w); if (keys.insert(canon(p)).second) { bool od; string i = info(p, od); printf("  %s order %d kind %zu at %.0fs: %s\n", a[1], m, keys.size(), last, i.c_str()); fflush(stdout); for (int s = 0; s < NS; s++) if (in[s]) fprintf(o, "%s ", nm[s].c_str()); fprintf(o, "\n"); fflush(o); }
  }
  S.disconnect_terminator(); printf("%s seed %s: %s classes %ld (%ld blocked singly), kinds %zu, time %.0fs, last class at %.0fs, conflicts %ld\n", a[1], a[4], r == 20 ? "COMPLETE" : "cut off", found, plainb, keys.size(), ck.el(), last, (long)S.get_statistic_value("conflicts"));
}
