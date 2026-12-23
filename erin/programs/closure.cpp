// closure BALL SECONDS THREADS SECONDS_PER_CASE OUT FILES... : is the pool of kinds closed under changes inside a ball?
// For every kind S and every clump z (one per orbit of the symmetries of S): free the BALL clumps nearest to z (steps along the moves, ties by
// number), keep all other choices of S, and list every completion with CaDiCaL (whole exchange classes are blocked at once, after the same
// soundness check as in allkinds.cpp). Completions of a kind not in the pool join it and are treated in the same way. If every case is
// Environment FROM=k: kinds before number k are in the pool but not treated (when they were done before).
// finished and nothing new appears: each solution that differs from a pool member only inside such a ball is itself in the pool.
#include "kinds.h"
struct Clk : CaDiCaL::Terminator {
  chrono::steady_clock::time_point t0 = chrono::steady_clock::now(); double lim;
  double el() { return chrono::duration<double>(chrono::steady_clock::now() - t0).count(); }
  bool terminate() override { return el() > lim; }
};
static vector<vector<int>> CL, nbr(NC);
static vector<int> ball(int z, int n) {
  vector<int> d(NC, -1), o = {z}; d[z] = 0;
  for (size_t h = 0; h < o.size(); h++) { vector<int> v; for (int y : nbr[o[h]]) if (d[y] < 0) { d[y] = d[o[h]] + 1; v.push_back(y); } sort(v.begin(), v.end()); o.insert(o.end(), v.begin(), v.end()); }
  stable_sort(o.begin(), o.end(), [&](int x, int y) { return d[x] < d[y] || (d[x] == d[y] && x < y); }); o.resize(min<size_t>(n, o.size())); return o;
}
// Blocks the class of v; first asks whether something else than exchanges agrees with v outside its exchange clumps (and the kept part).
static bool sound(const vector<char> &v, const vector<int> &F, const vector<char> &mask) {
  if (F.empty()) return true;
  CaDiCaL::Solver C; C.set("quiet", 1); for (auto &k : CL) { for (int x : k) C.add(x); C.add(0); }
  for (int s = 0; s < NS; s++) if (v[s] && !mask[cl[s]]) { C.add(s + 1); C.add(0); }
  int y = NS + 1; vector<int> some;
  for (int x : F) { auto &e = EX[x % 100000]; for (int h = 0; h < 8; h += 4) { C.add(-y); for (int i = 0; i < 4; i++) C.add(-e[h + i] - 1); C.add(0); } some.push_back(y++); }
  for (int l : some) C.add(l); C.add(0); return C.solve() == 20;
}
int main(int c, char **a) {
  int N = atoi(a[1]); double secs = atof(a[2]); int nt = atoi(a[3]); double per = atof(a[4]); out = fopen(a[5], "w"); build(); setup(); CL = clauses();
  for (int s = 0; s < NS; s++) for (int f = 0; f < 2; f++) { nbr[cl[s]].push_back(cl[suc[s][f]]); nbr[cl[suc[s][f]]].push_back(cl[s]); }
  for (auto &x : nbr) { sort(x.begin(), x.end()); x.erase(unique(x.begin(), x.end()), x.end()); }
  for (int i = 6; i < c; i++) for (auto &v : readsets(a[i])) { auto w = v; normal(w); add(pack(w), true, ""); }
  size_t p0 = pool.size(); printf("%zu kinds, ball %d\n", p0, N); fflush(stdout); Clk all; all.lim = secs;
  struct Case { int k, z; }; vector<Case> todo; size_t nx = 0, made = getenv("FROM") ? atoi(getenv("FROM")) - 1 : 0; mutex mq; atomic<long> open_{0}, uns{0}, done{0}, comp{0}, busy{0}; set<int> openk;
  auto fill = [&]() { // called with mq held
    while (true) { St S; { lock_guard<mutex> g(mu); if (made >= pool.size()) return; S = pool[made]; } int k = made++; auto in = unpack(S); vector<int> sy; for (int g = 0; g < NS; g++) { bool e = true; for (int x : S) if (!in[mulg[g][x]]) { e = false; break; } if (e) sy.push_back(g); }
      vector<char> hit(NC, 0); for (int z = 0; z < NC; z++) if (!hit[z]) { for (int g : sy) hit[cl[mulg[g][mem_[z][0]]]] = 1; todo.push_back({k, z}); } } };
  auto work = [&]() { while (all.el() < secs) { Case q; { lock_guard<mutex> g(mq); fill(); if (nx >= todo.size()) { if (!busy) return; q.k = -1; } else { q = todo[nx++]; busy++; } }
      if (q.k < 0) { this_thread::sleep_for(chrono::milliseconds(50)); continue; }
      St S; { lock_guard<mutex> g(mu); S = pool[q.k]; } auto in = unpack(S); vector<char> fr(NC, 0); for (int x : ball(q.z, N)) fr[x] = 1;
      CaDiCaL::Solver C; C.set("quiet", 1); for (auto &k : CL) { for (int x : k) C.add(x); C.add(0); } for (int s : S) if (!fr[cl[s]]) { C.add(s + 1); C.add(0); }
      auto block = [&](vector<char> &v) { vector<char> m(NC, 0); auto F = freeex(v, &m); if (!sound(v, F, m)) { uns++; ::fill(m.begin(), m.end(), 0); } for (int s = 0; s < NS; s++) if (v[s] && !m[cl[s]]) C.add(-s - 1); C.add(0); };
      block(in); Clk ck; ck.lim = min(per, secs - all.el() + 1); C.connect_terminator(&ck); int r;
      while ((r = C.solve()) == 10) { comp++; vector<char> v(NS); for (int s = 0; s < NS; s++) v[s] = C.val(s + 1) > 0; block(v); normal(v); Sol y; if (!solve_arcs(v, y)) { puts("ERROR"); exit(1); } add(pack(v), false, "from kind " + to_string(q.k + 1)); }
      if (r == 20) done++; else { open_++; lock_guard<mutex> g(mq); openk.insert(q.k + 1); } busy--; } };
  vector<thread> T; for (int t = 0; t < nt; t++) T.emplace_back(work); for (auto &t : T) t.join();
  printf("ball %d: cases %zu, finished %ld, given up %ld, not started %zu, completions %ld, blocked singly %ld, kinds %zu -> %zu, odd %zu, %.0fs\n", N, todo.size(), done.load(), open_.load(), todo.size() - nx, comp.load(), uns.load(), p0, pool.size(), odds.size(), all.el());
  if (!openk.empty()) { printf("given up in kinds:"); for (int k : openk) printf(" %d", k); puts(""); }
}
