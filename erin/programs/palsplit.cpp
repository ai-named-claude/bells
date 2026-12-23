// palsplit MAPFILE KINDSFILE SECONDS THREADS CONFLICTS OUT [ROW...] : like palkinds, but the search is split into cases that run side by side, so that a
// larger group can be finished, and one sees how far it is. Each ROW is a start that is taken to be chosen (allowed when a relabelling that keeps
// the symmetry turns every solution into one with that start).
// A case is a set of chosen or forbidden classes. A solver works on it for CONFLICTS conflicts; if it is not settled, the case is split at the six whose
// starts fix most (unit propagation). Finished = every case refuted after all its solutions were blocked. "covered" adds up the shares of the finished cases,
// where a split gives each branch the share 2^(-fixed/12), scaled to the share of the whole.
#include <condition_variable>
#include "kinds.h"
struct Clk : CaDiCaL::Terminator {
  chrono::steady_clock::time_point t0 = chrono::steady_clock::now(); double lim = 1e9;
  double el() { return chrono::duration<double>(chrono::steady_clock::now() - t0).count(); }
  bool terminate() override { return el() > lim; }
};
static vector<vector<int>> CL, L, occ, M; static int n; static vector<int> cls(NS, -2);
static int ix(int l) { return l > 0 ? 2 * l : -2 * l + 1; }
struct P { // unit propagation with counters, as in probe.cpp
  vector<signed char> v; vector<int> nf, ns, tr, q;
  P() : v(n + 1, 0), nf(L.size()), ns(L.size(), 0) { for (size_t i = 0; i < L.size(); i++) nf[i] = L[i].size(); }
  bool set(int l) { int x = abs(l); if (v[x]) return v[x] == (l > 0 ? 1 : -1); v[x] = l > 0 ? 1 : -1; tr.push_back(l); q.push_back(l); return true; }
  bool prop() {
    bool ok = true;
    while (!q.empty()) { int l = q.back(); q.pop_back(); for (int c : occ[ix(l)]) ns[c]++;
      for (int c : occ[ix(-l)]) { nf[c]--; if (!ok || ns[c] || nf[c] > 1) continue; int u = 0; bool tru = false;
        for (int y : L[c]) { int w = v[abs(y)]; if (!w) u = y; else if ((w > 0) == (y > 0)) tru = true; } if (tru) continue; if (!u || !set(u)) ok = false; } }
    return ok;
  }
  void undo(size_t k) { while (tr.size() > k) { int l = tr.back(); tr.pop_back(); v[abs(l)] = 0; for (int c : occ[ix(l)]) ns[c]--; for (int c : occ[ix(-l)]) nf[c]++; } }
};
struct Case { vector<int> lit; double share; };
// false: the case is dead by propagation alone
static bool split(const Case &k, vector<Case> &out) {
  P p; for (int l : k.lit) if (!p.set(l)) return false;
  for (auto &c : L) if (c.size() == 1 && !p.set(c[0])) return false;
  if (!p.prop()) return false;
  vector<int> best; vector<double> bg; double bs = 1e9;
  for (auto &m : M) { vector<int> al; bool on = false; for (int x : m) { on |= p.v[x] > 0; if (!p.v[x]) al.push_back(x); } if (on || al.size() < 2) continue;
    vector<int> good; vector<double> g; double sc = 0; for (int x : al) { size_t t = p.tr.size(); bool ok = p.set(x) && p.prop(); double gain = p.tr.size() - t; p.undo(t); if (ok) { good.push_back(x); g.push_back(pow(2.0, -gain / 12)); sc += g.back(); } }
    if (good.empty()) return false; if (sc < bs) { bs = sc; best = good; bg = g; } }
  if (best.empty()) return true; // nothing left to split
  for (size_t i = 0; i < best.size(); i++) { Case c = k; c.lit.push_back(best[i]); c.share = k.share * bg[i] / bs; out.push_back(c); }
  return true;
}
static bool zones(const vector<char> &in, const vector<int> &F, const vector<char> &mask) {
  if (F.empty()) return true;
  CaDiCaL::Solver C; C.set("quiet", 1); for (auto &k : CL) { for (int x : k) C.add(x); C.add(0); }
  for (int s = 0; s < NS; s++) if (in[s] && !mask[cl[s]]) { C.add(s + 1); C.add(0); }
  int y = NS + 1; vector<int> some;
  for (int x : F) { auto &e = EX[x % 100000]; for (int h = 0; h < 8; h += 4) { C.add(-y); for (int i = 0; i < 4; i++) C.add(-e[h + i] - 1); C.add(0); } some.push_back(y++); }
  for (int l : some) C.add(l); C.add(0); return C.solve() == 20;
}
int main(int c, char **a) {
  if (c < 7) return 1; double secs = atof(a[3]); int nt = atoi(a[4]), lim = atoi(a[5]); build(); setup(); CL = clauses(); Clk all;
  { ifstream g(a[1]); string r; int k; while (g >> r >> k) { cls[id.at(r)] = k; n = max(n, k + 1); } } for (int s = 0; s < NS; s++) if (cls[s] == -2) { puts("map incomplete"); return 1; }
  map<unsigned long long, int> num; { int i = 0; for (auto &w : readsets(a[2])) { auto v = w; normal(v); num.emplace(canon(pack(v)), ++i); } } size_t known = num.size();
  set<vector<int>> S0; auto lit = [&](int s) { return cls[s] + 1; };
  for (auto &k : CL) { vector<int> q; bool t = false; for (int x : k) { int s = abs(x) - 1; if (cls[s] < 0) { if (x < 0) t = true; continue; } q.push_back(x > 0 ? lit(s) : -lit(s)); }
    sort(q.begin(), q.end()); q.erase(unique(q.begin(), q.end()), q.end()); for (int x : q) if (x > 0 && binary_search(q.begin(), q.end(), -x)) t = true; if (!t) S0.insert(q); }
  if (getenv("TWIST")) { // symmetric up to exchanges (twist.cpp): MAPFILE must give every start its own class; TWIST = generators, separated by blanks
    istringstream gi(getenv("TWIST")); string g; int nv = n; for (int s = 0; s < NS; s++) if (cls[s] < 0) return 1; if (n != NS) { puts("MAPFILE must be the trivial one"); return 1; }
    while (gi >> g) { int inv = 0; for (int x = 0; x < 7; x++) for (int y = x + 1; y < 7; y++) inv += g[x] > g[y]; bool odd = inv & 1; vector<int> back(NS); vector<vector<int>> why(NS);
      for (int s = 0; s < NS; s++) { string x = nm[s]; if (odd) { x = nm[rev_[s]]; for (char &h : x) h = h == '1' ? '2' : h == '2' ? '1' : h; } string y; for (char h : x) y += g[h - '1']; back[id.at(y)] = s; }
      for (size_t e = 0; e < EX.size(); e++) for (int p = 0; p < 8; p += 4) { int y = ++nv; for (int j = 0; j < 4; j++) { S0.insert({-y, lit(EX[e][p + j])}); S0.insert({-y, lit(back[EX[e][4 - p + j]])}); why[EX[e][p + j]].push_back(y); } }
      for (int s = 0; s < NS; s++) if (back[s] != s) { vector<int> k = {-lit(s), lit(back[s])}; for (int y : why[s]) k.push_back(y); S0.insert(k); } }
    n = nv; }
  L.assign(S0.begin(), S0.end()); for (auto &k : L) if (k.empty()) { puts("no solution"); return 0; }
  occ.resize(2 * n + 2); for (size_t i = 0; i < L.size(); i++) for (int x : L[i]) occ[ix(x)].push_back(i);
  { set<vector<int>> q; for (int i = 0; i < NC; i++) { set<int> z; for (int s : mem_[i]) if (cls[s] >= 0) z.insert(lit(s)); q.insert(vector<int>(z.begin(), z.end())); } M.assign(q.begin(), q.end()); }
  Case root; root.share = 1; for (int i = 7; i < c; i++) { int s = id.at(a[i]); if (cls[s] < 0) { puts("ROW can never be chosen"); return 1; } root.lit.push_back(lit(s)); }
  vector<Case> todo; if (!split(root, todo)) { puts("COMPLETE: dead at once"); return 0; }
  for (int i = 0; i < 4 && (int)todo.size() < 4 * nt; i++) { vector<Case> nx; for (auto &k : todo) { vector<Case> o; if (split(k, o)) for (auto &x : o) nx.push_back(x); } todo = nx; }
  double lost = 1; for (auto &k : todo) lost -= k.share; // shares of branches that died at once
  mutex mq, mk; int busy = 0; double cov = lost, tprint = 10; long done = 0, splits = 0, sols = 0; set<St> seen; map<int, long> hist; FILE *o = fopen(a[6], "w"); condition_variable cv;
  sort(todo.begin(), todo.end(), [](const Case &x, const Case &y) { return x.share < y.share; });
  auto work = [&](int me) {
    CaDiCaL::Solver S; S.set("quiet", 1); S.set("seed", me + 1); for (auto &k : L) { for (int x : k) S.add(x); S.add(0); } Clk ck; ck.lim = secs; S.connect_terminator(&ck);
    while (true) {
      Case k; { unique_lock<mutex> g(mq); cv.wait_for(g, chrono::milliseconds(200), [&] { return !todo.empty() || !busy; }); if (all.el() > secs) return; if (todo.empty()) { if (!busy) return; continue; } k = todo.back(); todo.pop_back(); busy++; }
      int r; while (true) {
        for (int l : k.lit) S.assume(l); S.limit("conflicts", lim); r = S.solve(); if (r != 10) break;
        vector<char> in(NS, 0); for (int s = 0; s < NS; s++) in[s] = cls[s] >= 0 && S.val(lit(s)) > 0; Sol q; if (!solve_arcs(in, q)) { puts("ERROR"); exit(1); }
        vector<char> mask(NC, 0); auto F = freeex(in, &mask); if (!zones(in, F, mask)) fill(mask.begin(), mask.end(), 0);
        set<int> b; for (int s = 0; s < NS; s++) if (in[s] && !mask[cl[s]]) b.insert(cls[s]); for (int s : b) S.add(-s - 1); S.add(0);
        auto w = in; normal(w); auto p = pack(w); auto key = canon(p); lock_guard<mutex> g(mk); sols++; if (!seen.insert(p).second) continue; auto it = num.find(key);
        if (it == num.end()) { it = num.emplace(key, num.size() + 1).first; bool od; string i = info(p, od); printf("  NEW kind %d at %.1fs: %s\n", it->second, all.el(), i.c_str()); fflush(stdout); for (int s = 0; s < NS; s++) if (in[s]) fprintf(o, "%s ", nm[s].c_str()); fprintf(o, "\n"); fflush(o); }
        hist[it->second]++;
      }
      vector<Case> ch; bool dead = r == 20; if (!dead && all.el() < secs) dead = !split(k, ch);
      { lock_guard<mutex> g(mq); busy--; if (dead) { done++; cov += k.share; } else if (ch.empty()) todo.insert(todo.begin(), k); else { splits++; double s = 0; for (auto &x : ch) { todo.push_back(x); s += x.share; } cov += k.share - s; }
        if (all.el() > tprint) { printf("  %.0fs covered %.5f, cases done %ld, split %ld, waiting %zu\n", all.el(), cov, done, splits, todo.size()); fflush(stdout); tprint *= 1.6; } } cv.notify_all();
    }
  };
  vector<thread> T; for (int t = 0; t < nt; t++) T.emplace_back(work, t); for (auto &t : T) t.join();
  string b = a[1]; b = b.substr(b.rfind('/') + 1); bool fin = todo.empty() && all.el() < secs;
  printf("%s: %s, covered %.5f, cases done %ld, split %ld, waiting %zu, different solutions (exchanges put to rest) %zu of %ld, new kinds %zu, %.1fs\n   kind:solutions", b.c_str(), fin ? "COMPLETE" : "cut off", cov, done, splits, todo.size(), seen.size(), sols, num.size() - known, all.el());
  for (auto &x : hist) printf(" %d%s:%ld", x.first, x.first > (int)known ? "*" : "", x.second); puts("");
}
