// region FAMILIES PAIRS PLACES THREADS SECONDS OUT FREE : complete sets with two ordinary singles that agree with one family (family.cpp) except in a region round the singles.
// PAIRS: lines "A 0" or "A 1", family A forwards or backwards. PLACES: lines "v" (start of the six before the second single, when the first leads into 1234567 forwards and 2143567 backwards). Every place in all names,
// places that a symmetry of the family takes into each other once. The FREE sixes nearest to the four at the singles may begin in any way, the others only as somewhere in the family.
// OUT: "A back name - v pieces starts...", renamed so that the first single leads into 1234567.
#include <cadical/cadical.hpp>
#include <algorithm>
#include <array>
#include <atomic>
#include <bitset>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <mutex>
#include <random>
#include <set>
#include <sstream>
#include <string>
#include <thread>
#include <vector>
using namespace std; typedef chrono::steady_clock Cl; typedef string R; typedef bitset<840> Bs;
struct Stop : CaDiCaL::Terminator { Cl::time_point end; bool terminate() override { return Cl::now() > end; } };
R pl(const R &s) { return {s[2],s[0],s[4],s[1],s[6],s[3],s[5]}; } R bo(const R &s) { return {s[2],s[0],s[4],s[1],s[3],s[5],s[6]}; } R sw(const R &s) { return {s[1],s[0],s[3],s[2],s[4],s[5],s[6]}; }
int main(int c, char **a) {
  int th = atoi(a[4]); double secs = atof(a[5]); ofstream out(a[6], ios::app); int R0 = atoi(a[7]), seed = 1;
  vector<R> ev; map<R,int> ix; R p = "1234567"; do { int k = 0; for (int i = 0; i < 7; i++) for (int j = i+1; j < 7; j++) k += p[i] > p[j]; if (k % 2 == 0) ix[p] = ev.size(), ev.push_back(p); } while (next_permutation(p.begin(), p.end()));
  int V = ev.size(); auto name = [&](const R &s, const R &g) { R r = s; for (char &x : r) x = g[x-'1']; return r; };     // bell i becomes g[i]
  vector<vector<int>> mv(V, vector<int>(V)); { map<int,int> num; for (int x = 0; x < V; x++) num[stoi(ev[x])] = x; for (int g = 0; g < V; g++) for (int x = 0; x < V; x++) { int n = 0; for (char ch : ev[x]) n = 10*n + (ev[g][ch-'1'] - '0'); mv[g][x] = num[n]; } }
  vector<int> P(V), B(V), six(V), inP(V), inB(V); map<R,int> sx; for (int x = 0; x < V; x++) { P[x] = ix[pl(ev[x])]; B[x] = ix[bo(ev[x])]; six[x] = sx.emplace(ev[x].substr(3), sx.size()).first->second; } for (int x = 0; x < V; x++) inP[P[x]] = x, inB[B[x]] = x;
  vector<vector<int>> in6(840); for (int x = 0; x < V; x++) in6[six[x]].push_back(x);
  vector<array<int,6>> J; vector<char> done(V, 0); for (int x = 0; x < V; x++) if (!done[x]) { array<int,6> j; int y = x; for (int i = 0; i < 3; i++) { j[i] = y; done[y] = 1; j[3+i] = P[y]; y = inP[B[y]]; } if (y != x) return 1; J.push_back(j); } if (J.size() != 840) return 1;
  vector<int> js(V), jt(V); for (int j = 0; j < 840; j++) for (int i = 0; i < 3; i++) js[J[j][i]] = j, jt[J[j][3+i]] = j;
  vector<vector<array<int,3>>> way(64); for (int m = 0; m < 64; m++) for (int call = 0; call < 8; call++) if (!(call & ~(m & 7))) { int got = 0; bool ok = true; array<int,3> t{-1,-1,-1}; for (int i = 0; i < 3; i++) if (m >> i & 1) { int y = 0, w = call >> i & 1 ? B[J[0][i]] : P[J[0][i]]; for (int k = 0; k < 3; k++) if (J[0][3+k] == w) y = k; ok &= !(got >> y & 1); got |= 1 << y; t[i] = y; } if (ok && got == m >> 3) way[m].push_back(t); }
  vector<vector<int>> K, KB; { ifstream f(a[1]); string l; while (getline(f, l)) { istringstream s(l); R w; vector<int> o, b; while (s >> w) { o.push_back(ix.at(w)); R r = {w[0],w[2],w[1],w[4],w[3],w[6],w[5]}; b.push_back(ix.at(name(r, "2134567"))); } if (o.size() < 840) return 1; K.push_back(o); KB.push_back(b); } }
  vector<array<int,2>> prs; { ifstream f(a[2]); int x, y; while (f >> x >> y) { if (x < 1 || x > (int)K.size() || y < 0 || y > 1) return 1; prs.push_back({x, y}); } } if (prs.empty()) return 1;
  struct Pl { int u, uu, v, vv, t; }; vector<Pl> L; vector<R> vs; { ifstream f(a[3]); R v; while (f >> v) vs.push_back(v); } if (vs.empty()) return 1;
  for (size_t t = 0; t < vs.size(); t++) { int v = ix.at(vs[t]), vv = inB[ix.at(sw(bo(vs[t])))], u0 = ix["1234567"], u1 = ix["2143567"]; set<array<int,4>> seen; for (int g = 0; g < V; g++) { int u = mv[g][u0], uu = mv[g][u1], x = mv[g][v], y = mv[g][vv]; if (set<int>{six[u], six[uu], six[x], six[y]}.size() == 4 && seen.insert({min(u,uu), max(u,uu), min(x,y), max(x,y)}).second) L.push_back({u, uu, x, y, (int)t}); } }
  int n = L.size(); cerr << "places " << vs.size() << ", with names " << n << ", pairs " << prs.size() << "\n";
  vector<set<int>> nb(840); for (auto &j : J) for (int x : j) for (int y : j) if (six[x] != six[y]) nb[six[x]].insert(six[y]);
  // the work: (family, direction, place), one of each class under the symmetries of the family
  vector<array<int,2>> work; for (size_t r = 0; r < prs.size(); r++) { auto &F = prs[r][1] ? KB[prs[r][0]-1] : K[prs[r][0]-1]; vector<char> f(V, 0); for (int x : F) f[x] = 1; vector<int> st; for (int g = 0; g < V; g++) { bool ok = true; for (int x : F) if (!f[mv[g][x]]) { ok = false; break; } if (ok) st.push_back(g); }
    map<array<int,5>,int> id; auto key = [](int t, int u, int uu, int v, int vv) { return array<int,5>{t, min(u,uu), max(u,uu), min(v,vv), max(v,vv)}; }; for (int k = 0; k < n; k++) id[key(L[k].t, L[k].u, L[k].uu, L[k].v, L[k].vv)] = k;
    long w0 = work.size(); for (int k = 0; k < n; k++) { bool least = true; for (int g : st) { auto it = id.find(key(L[k].t, mv[g][L[k].u], mv[g][L[k].uu], mv[g][L[k].v], mv[g][L[k].vv])); if (it != id.end() && it->second < k) { least = false; break; } } if (least) work.push_back({(int)r, k}); } cerr << "family " << prs[r][0] << (prs[r][1] ? " back" : "") << " symmetries " << st.size() << " places " << work.size() - w0 << "\n"; }
  { mt19937 rg(5); shuffle(work.begin(), work.end(), rg); } long total = work.size(); atomic<long> next{0}; mutex mu; long asked = 0, late = 0, no = 0; map<array<int,4>,int> found; vector<thread> W; auto end = Cl::now() + chrono::milliseconds((long)(secs*1000));
  // variables: x+1 chosen; V+x+1 goes on to the next six; 2V+x+1 is entered from the six before; 3V+x+1 ends at a single; 4V+x+1 begins at a single
  for (int t = 0; t < th; t++) W.emplace_back([&, t] { CaDiCaL::Solver S; S.set("quiet", 1); S.set("seed", seed*100 + t); Stop st; S.connect_terminator(&st);
    for (auto &z : in6) { for (int x : z) S.add(x+1); S.add(0); for (int i = 0; i < 3; i++) for (int j = i+1; j < 3; j++) S.clause(-(z[i]+1), -(z[j]+1)); }
    for (int x = 0; x < V; x++) for (int w : {1, 2}) { int e = (2+w)*V+x+1, s = w*V+x+1; S.clause(-e, x+1); S.clause(-s, x+1); S.clause(-s, -e); S.clause(s, -(x+1), e); }
    for (auto &j : J) for (int m = 0; m < 64; m++) if (way[m].empty()) { for (int i = 0; i < 6; i++) { int w = (i < 3 ? V : 2*V) + j[i] + 1; S.add(m >> i & 1 ? -w : w); } S.add(0); }
    vector<char> in(V); for (long i; (i = next++) < total && Cl::now() < end;) { auto pr = prs[work[i][0]]; int g = 0; auto &z = L[work[i][1]]; fill(in.begin(), in.end(), 0); for (int x : pr[1] ? KB[pr[0]-1] : K[pr[0]-1]) in[x] = 1;
      // the FREE nearest sixes: step by step, first those that touch most of the region
      vector<char> fr(840, 0); int nf = 0; vector<int> near(840, 0); vector<int> last; for (int x : {z.u, z.uu, z.v, z.vv}) fr[six[x]] = 1, nf++, last.push_back(six[x]);
      while (nf < R0 && !last.empty()) { for (int y : last) for (int w : nb[y]) near[w]++; vector<int> ring; for (int y = 0; y < 840; y++) if (!fr[y] && near[y]) ring.push_back(y); stable_sort(ring.begin(), ring.end(), [&](int p, int q) { return near[p] > near[q]; }); last.clear(); for (int y : ring) if (nf < R0) fr[y] = 1, nf++, last.push_back(y); }
      for (int x = 0; x < V; x++) if (fr[six[x]]) in[x] = 1;
      { for (int x : {z.u, z.uu}) S.assume(4*V+x+1); for (int x : {z.v, z.vv}) S.assume(3*V+x+1);
        for (int x = 0; x < V; x++) { if (!in[x]) S.assume(-(x+1)); if (x != z.u && x != z.uu) S.assume(-(4*V+x+1)); if (x != z.v && x != z.vv) S.assume(-(3*V+x+1)); }
        st.end = min(end, Cl::now() + chrono::milliseconds(3000)); int r = S.solve(); if (r != 10) { lock_guard<mutex> k(mu); asked++; no += r == 20; late += r == 0; continue; }
        vector<char> o(V); for (int x = 0; x < V; x++) o[x] = S.val(x+1) > 0; vector<int> par(V); for (int x = 0; x < V; x++) par[x] = x; auto f = [&](int x) { while (par[x] != x) x = par[x] = par[par[x]]; return x; };
        for (auto &j : J) { int m = 0; for (int i = 0; i < 3; i++) m |= (o[j[i]] && j[i] != z.v && j[i] != z.vv) << i | (o[j[3+i]] && j[3+i] != z.u && j[3+i] != z.uu) << (3+i); if (way[m].empty()) { cerr << "false set\n"; exit(1); } for (auto &t : way[m]) for (int i = 0; i < 3; i++) if (t[i] >= 0) par[f(j[i])] = f(j[3+t[i]]); }
        par[f(z.v)] = f(z.u); par[f(z.vv)] = f(z.u); par[f(z.uu)] = f(z.u); int k2 = 0; for (int x = 0; x < V; x++) k2 += o[x] && f(x) == x; R inv(7, '0'); for (int i = 0; i < 7; i++) inv[ev[z.u][i]-'1'] = '1' + i;
        lock_guard<mutex> k(mu); asked++; found[{pr[0], pr[1], z.t, k2}]++; out << pr[0] << ' ' << pr[1] << ' ' << ev[g] << " - " << vs[z.t] << ' ' << k2; for (int x = 0; x < V; x++) if (o[x]) out << ' ' << name(ev[x], inv); out << endl; } } });
  for (auto &x : W) x.join(); cout << "asked " << asked << " of " << total << (asked < total ? "  STOPPED BY THE CLOCK" : "  COMPLETE") << " | none " << no << ", out of time " << late << "\n"; for (auto &x : found) cout << "  family " << x.first[0] << (x.first[1] ? " back" : "") << " place " << vs[x.first[2]] << " pieces " << x.first[3] << ": " << x.second << "\n"; }
