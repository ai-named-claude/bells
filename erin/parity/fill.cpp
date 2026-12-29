// fill SECONDS THREADS SEED < one problem, then lines "TABLE numbers of 840 starts": for each table, many other fillings.
// Table = how many starts are chosen at each of the 840 joints (three starts each, one from each of three sixes). Keeps the numbers, draws the starts anew: one per six, balance and legality at every joint,
// and says of each filling whether a pure course is forced. Prints per table: fillings that differ, how many have no forced pure course (free), how many of the free ones an odd number of round blocks, solver answers "none left" (then the list is COMPLETE).
// FREE=both, plain or bob: only fillings without a forced pure course of that sort (then COMPLETE with 0 fillings means that every filling has one).
#include <cadical/cadical.hpp>
#include <array>
#include <atomic>
#include <chrono>
#include <cstdlib>
#include <iostream>
#include <random>
#include <set>
#include <sstream>
#include <string>
#include <thread>
#include <mutex>
#include <vector>
using namespace std; typedef chrono::steady_clock Cl;
struct Stop : CaDiCaL::Terminator { Cl::time_point end; bool terminate() override { return Cl::now() > end; } };
int main(int c, char **a) {
  double secs = atof(a[1]); int th = atoi(a[2]), seed = atoi(a[3]); string w, d, P; int n; cin >> w >> d >> P >> n; vector<array<int,6>> ring(n); for (auto &r : ring) for (int &x : r) cin >> x;
  vector<vector<int>> tabs; string l; getline(cin, l); while (getline(cin, l)) { istringstream s(l); s >> w; if (w != "TABLE") { cerr << "bad line\n"; return 1; } vector<int> v; int x; while (s >> x) v.push_back(x); if ((int)v.size() != n) { cerr << "bad table\n"; return 1; } tabs.push_back(v); }
  if (getenv("FREE") && string(getenv("FREE")) != "both" && string(getenv("FREE")) != "plain" && string(getenv("FREE")) != "bob") { cerr << "FREE=both, plain or bob\n"; return 1; }
  int V = 3*n; string mode = getenv("FREE") ? getenv("FREE") : ""; bool FREE = !mode.empty(); vector<int> pl(V), bo(V); for (auto &r : ring) for (int j = 0; j < 3; j++) pl[r[j]] = r[3+j], bo[r[j]] = r[3+(j+2)%3];
  atomic<int> next{0}; mutex mu; vector<thread> W;
  for (int t = 0; t < th; t++) W.emplace_back([&, t] { for (int q; (q = next++) < (int)tabs.size();) { mt19937 rg(seed*1000 + q); CaDiCaL::Solver S; S.set("quiet", 1); S.set("seed", seed*1000 + q); Stop st; S.connect_terminator(&st); st.end = Cl::now() + chrono::milliseconds((long)(secs*1000));
    vector<char> on(V, 0); for (int x : tabs[q]) on[x] = 1;
    for (int z = 0; z < n; z++) { S.clause(3*z+1, 3*z+2, 3*z+3); for (int i = 1; i < 4; i++) for (int j = i+1; j < 4; j++) S.clause(-(3*z+i), -(3*z+j)); }
    for (auto &r : ring) { int m = 0; for (int j = 0; j < 3; j++) m += on[r[3+j]]; int m2 = 0; for (int j = 0; j < 3; j++) m2 += on[r[j]]; if (m != m2) { cerr << "table not balanced\n"; exit(1); }
      for (int o = 0; o < 64; o++) { int in = __builtin_popcount(o & 7), out = __builtin_popcount(o >> 3); bool good = in == m && out == m;
        if (good && m == 1) { int s = 0, g = 0; for (int j = 0; j < 3; j++) { if (o >> j & 1) s = r[j]; if (o >> (3+j) & 1) g = r[3+j]; } good = pl[s] == g || bo[s] == g; }
        auto lits = [&] { for (int j = 0; j < 6; j++) S.add(o >> j & 1 ? -(r[j]+1) : r[j]+1); };
        if (!good) { lits(); S.add(0); } else if (FREE) { int canp = 0, canb = 0; for (int call = 0; call < 8; call++) if (!(call & ~(o & 7))) { int got = 0; bool ok = true; for (int j = 0; j < 3; j++) if (o >> j & 1) { int y = call >> j & 1 ? (j+2)%3 : j; ok &= !(got >> y & 1); got |= 1 << y; } if (ok && got == o >> 3) canb |= call, canp |= ~call & o & 7; }
          for (int j = 0; j < 3; j++) if (o >> j & 1) { if (!(canb >> j & 1)) { S.add(-(V + r[j] + 1)); lits(); S.add(0); } if (!(canp >> j & 1)) { S.add(-(2*V + r[j] + 1)); lits(); S.add(0); } } } } }
    // FREE: variable V+x+1 = "x is not chosen or can be bobbed", 2V+x+1 the same with plained; every unwanted pure course needs one.
    if (FREE) { for (int x = 0; x < V; x++) S.clause(x+1, V+x+1), S.clause(x+1, 2*V+x+1); for (int b = 0; b < 2; b++) if (mode != (b ? "plain" : "bob")) { auto &f = b ? bo : pl; vector<char> z(V, 0); for (int x = 0; x < V; x++) if (!z[x]) { for (int y = x; !z[y]; y = f[y]) z[y] = 1, S.add((b+1)*V + y + 1); S.add(0); } } }
    // Forced courses are looked for in each filling after it is drawn (every pairing at every joint is tried).
    set<vector<char>> seen; long odd = 0, unforced = 0, drawn = 0; bool all = false;
    while (true) { for (int x = 0; x < V; x++) S.phase(rg() % 3 ? -(x+1) : x+1); int r = S.solve(); if (r == 20) { all = true; break; } if (r != 10) break; drawn++;
      vector<char> u(V); vector<int> ch; for (int x = 0; x < V; x++) if ((u[x] = S.val(x+1) > 0)) ch.push_back(x); for (int x : ch) S.add(-(x+1)); S.add(0); if (!seen.insert(u).second) { cerr << "twice\n"; exit(1); }
      vector<int> to(V, -1); vector<char> fp(V, 0), fb(V, 0);   // fp: this start must be plained in every setting
      for (auto &rr : ring) { vector<int> s; for (int j = 0; j < 3; j++) if (u[rr[j]]) s.push_back(rr[j]); if (s.empty()) continue; int found = 0; vector<int> g; for (int j = 0; j < 3; j++) if (u[rr[3+j]]) g.push_back(rr[3+j]);
        vector<int> canp(s.size(), 0), canb(s.size(), 0); for (int o = 0; o < (1 << s.size()); o++) { set<int> h; bool ok = true; for (size_t i = 0; i < s.size(); i++) { int y = o >> i & 1 ? bo[s[i]] : pl[s[i]]; ok &= u[y] && h.insert(y).second; } if (!ok) continue; for (size_t i = 0; i < s.size(); i++) { (o >> i & 1 ? canb : canp)[i] = 1; if (!found) to[s[i]] = o >> i & 1 ? bo[s[i]] : pl[s[i]]; } found = 1; }
        if (!found) { cerr << "joint without a legal pairing\n"; exit(1); } for (size_t i = 0; i < s.size(); i++) fp[s[i]] = !canb[i], fb[s[i]] = !canp[i]; }
      bool forced = false; for (int b = 0; b < 2; b++) if (mode != (b ? "plain" : "bob")) { auto &f = b ? bo : pl; auto &must = b ? fb : fp; vector<char> z(V, 0); for (int x : ch) if (!z[x]) { bool ok = true; int y = x; do { z[y] = 1; ok &= u[y] && must[y]; y = f[y]; } while (y != x && ok); if (ok) forced = true; } }
      int k = 0; vector<char> z(V, 0); for (int x : ch) if (!z[x]) { k++; for (int y = x; !z[y]; y = to[y]) z[y] = 1; }
      if (!forced) { unforced++; if (k % 2) odd++; } }
    lock_guard<mutex> g(mu); cout << d << ' ' << P << " table " << q << " fillings " << drawn << " free " << unforced << " odd " << odd << (all ? " COMPLETE" : "") << endl; } });
  for (auto &x : W) x.join(); }
