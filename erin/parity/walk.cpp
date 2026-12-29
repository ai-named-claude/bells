// walk SECONDS THREADS HASHFILE SEED < problems : asymmetric complete sets. Each thread: draws a set with a small random symmetry group, then walks: lets go of the M sixes nearest to a random one (M 150 to 520),
// keeps the others, asks the solver for a different filling, and goes on from a random set of its pool. HASHFILE gets for every new kind: d P, number, k, forced plain courses, forced bob courses, symmetries.
// Odd sets without a forced pure course go to odd.sets (or ODD=name) as numbers of starts.
// ALL=file: every kind goes there, with k and the starting set (thread.number) it came from.
// FRESH=ms: a new starting set after so long (12 s otherwise). The sets of one walk are relatives of each other: many starts count for more than many sets.
// PURE is not asked: both sorts are kept. FREE=1: only sets without a forced pure course.
#include <cadical/cadical.hpp>
#include <algorithm>
#include <array>
#include <atomic>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <map>
#include <mutex>
#include <random>
#include <set>
#include <string>
#include <thread>
#include <vector>
using namespace std; typedef chrono::steady_clock Cl;
struct Pr { string name; int n; vector<array<int,6>> ring; };
struct Stop : CaDiCaL::Terminator { Cl::time_point end; bool terminate() override { return Cl::now() > end; } };
int main(int c, char **a) { double secs = atof(a[1]); int th = atoi(a[2]); ofstream hash(a[3], ios::app); int seed = atoi(a[4]); bool FREE = getenv("FREE"); vector<Pr> L; string w; while (cin >> w) { Pr p; string d, P; int m; cin >> d >> P >> m; p.name = d + " " + P; p.n = m; p.ring.resize(m); for (auto &r : p.ring) for (int &x : r) cin >> x; L.push_back(p); }
  bool ok[64], fpl[64][3], fbo[64][3]; int first[64]; for (int m = 0; m < 64; m++) { int o = m & 7, i = m >> 3, ways = 0; bool canp[3] = {0,0,0}, canb[3] = {0,0,0}; first[m] = 0; for (int call = 0; call < 8; call++) { if (call & ~o) continue; int got = 0; bool good = true; for (int j = 0; j < 3; j++) if (o >> j & 1) { int t = call >> j & 1 ? (j+2)%3 : j; if (got >> t & 1) good = false; got |= 1 << t; } if (good && got == i) { if (!ways++) first[m] = call; for (int j = 0; j < 3; j++) if (o >> j & 1) (call >> j & 1 ? canb : canp)[j] = true; } } ok[m] = ways; for (int j = 0; j < 3; j++) fpl[m][j] = canp[j] && !canb[j], fbo[m][j] = canb[j] && !canp[j]; }
  mutex mu; vector<thread> W; map<string, set<uint64_t>> K; auto end = Cl::now() + chrono::milliseconds((long)(secs*1000)); map<string, array<long,6>> stat;
  for (int t = 0; t < th; t++) W.emplace_back([&, t] { Pr &p = L[t % L.size()]; int n = p.n, V = 3*n, A = 3*V + 1; mt19937 rg(seed*1000 + t);
    vector<int> pl(V), bo(V); for (auto &r : p.ring) for (int j = 0; j < 3; j++) pl[r[j]] = r[3+j], bo[r[j]] = r[3+(j+2)%3];
    vector<vector<int>> G; { auto turn = [](int x) { return x/3*3 + (x%3+1)%3; }; for (int x = 0; x < V; x++) { vector<int> f(V, -1), q{0}; f[0] = x; for (size_t h = 0; h < q.size(); h++) { int y = q[h], g = f[y]; int AA[3] = {turn(y), pl[y], bo[y]}, B[3] = {turn(g), pl[g], bo[g]}; for (int i = 0; i < 3; i++) if (f[AA[i]] < 0) f[AA[i]] = B[i], q.push_back(AA[i]); else if (f[AA[i]] != B[i]) { cerr << "no relabelling\n"; exit(1); } } G.push_back(f); } }
    vector<uint64_t> rnd(V); mt19937_64 r64(99); for (auto &x : rnd) x = r64(); vector<vector<int>> nb(n); for (auto &r : p.ring) for (int x : r) for (int y : r) if (x/3 != y/3) nb[x/3].push_back(y/3);
    CaDiCaL::Solver S; S.set("quiet", 1); S.set("seed", seed*1000 + t); Stop st; S.connect_terminator(&st); int nact = A;
    for (int z = 0; z < n; z++) { S.clause(3*z+1, 3*z+2, 3*z+3); S.clause(-(3*z+1), -(3*z+2)); S.clause(-(3*z+1), -(3*z+3)); S.clause(-(3*z+2), -(3*z+3)); }
    for (auto &r : p.ring) for (int m = 0; m < 64; m++) { auto lits = [&] { for (int j = 0; j < 6; j++) S.add(m >> j & 1 ? -(r[j]+1) : r[j]+1); }; if (!ok[m]) { lits(); S.add(0); } else if (FREE) for (int j = 0; j < 3; j++) { if (fpl[m][j]) { S.add(-(V + r[j] + 1)); lits(); S.add(0); } if (fbo[m][j]) { S.add(-(2*V + r[j] + 1)); lits(); S.add(0); } } }
    if (FREE) for (int b = 0; b < 2; b++) { auto &f = b ? bo : pl; vector<char> s(V, 0); for (int x = 0; x < V; x++) if (!s[x]) { for (int y = x; !s[y]; y = f[y]) s[y] = 1, S.add((b+1)*V + y + 1); S.add(0); } }
    vector<vector<char>> pool; vector<int> from; int origin = 0, nstart = 0; vector<char> u(V), fr(V); vector<int> to(V), call(V), seen(V, 0); int stamp = 0; set<uint64_t> mine;
    auto take = [&](bool blank) { for (int x = 0; x < V; x++) u[x] = S.val(x+1) > 0; uint64_t canon = ~0ull, h0 = 0; int stab = 0; vector<int> on; for (int x = 0; x < V; x++) if (u[x]) on.push_back(x), h0 += rnd[x]; for (auto &f : G) { uint64_t h = 0; for (int x : on) h += rnd[f[x]]; canon = min(canon, h); stab += h == h0; } (void)blank; if (!mine.insert(canon).second) return false; pool.push_back(u); from.push_back(origin);
      for (auto &r : p.ring) { int m = 0; for (int j = 0; j < 6; j++) m |= u[r[j]] << j; if (!ok[m]) { cerr << "false set\n"; exit(1); } for (int j = 0; j < 3; j++) if (m >> j & 1) { bool b = first[m] >> j & 1; call[r[j]] = b; to[r[j]] = b ? bo[r[j]] : pl[r[j]]; fr[r[j]] = (m & 7) == 7; } }
      int l = 0, hp = 0, hb = 0; stamp++; for (int x : on) if (seen[x] != stamp) { l++; int s = 0, b = 0; bool f = false; for (int y = x; seen[y] != stamp; y = to[y]) seen[y] = stamp, s++, b += call[y], f |= fr[y]; if (!f) hp += b == 0, hb += b == s; }
      lock_guard<mutex> g(mu); if (K[p.name].insert(canon).second) { hash << p.name << ' ' << canon << ' ' << l << ' ' << hp << ' ' << hb << ' ' << stab << '\n'; auto &q = stat[p.name]; int z = hp + hb > 0; if (getenv("ALL")) { static ofstream all(getenv("ALL"), ios::app); all << p.name; for (int x : on) all << ' ' << x; all << " k" << l << " s" << t << "." << origin << '\n'; } if (!z && l % 2) { ofstream d(string(getenv("ODD") ? getenv("ODD") : "odd") + ".sets", ios::app); d << p.name; for (int x : on) d << ' ' << x; d << '\n'; } q[2*z]++; q[2*z+1] += l % 2; } return true; };
    auto order = [&](int x) { int o = 1, cur = x; while (cur) cur = G[x][cur], o++; return o; }; int lastseed = -1; auto t0 = Cl::now(); double wait = 1.0;
    while (Cl::now() < end) { if (pool.empty() || (Cl::now() - t0 > chrono::milliseconds(getenv("FRESH") ? atoi(getenv("FRESH")) : 12000))) { t0 = Cl::now();      // a new seed set with a small group
          int act = ++nact; for (int tr = 0; tr < 3000; tr++) { int x = 1 + rg() % (V-1), y = 1 + rg() % (V-1); vector<char> in(V, 0); vector<int> q{0}; in[0] = 1; for (size_t h = 0; h < q.size() && q.size() <= 24; h++) for (int g : {x, y}) { int z = G[g][q[h]]; if (!in[z]) in[z] = 1, q.push_back(z); } if (q.size() > 24 || q.size() < 6) continue; for (int g : {x, y}) for (int v = 0; v < V; v++) if (G[g][v] != v) S.clause(-act, -(v+1), G[g][v]+1); break; }
          for (int x = 0; x < V; x++) S.phase(rg() % 3 ? -(x+1) : x+1); S.assume(act); st.end = min(end, Cl::now() + chrono::milliseconds((long)(wait*1000))); int r = S.solve(); if (r == 10) origin = ++nstart, take(true), lastseed = pool.size() - 1; else wait = min(4.0, wait*1.2); S.clause(-act); if (pool.empty()) continue; if (r != 10) t0 = Cl::now(); }
      size_t at = (rg() % 3 && lastseed >= 0) ? lastseed + rg() % (pool.size() - lastseed) : rg() % pool.size(); auto cur = pool[at]; origin = from[at]; int M = 150 + rg() % 370, z0 = rg() % n; vector<char> in(n, 0); vector<int> q{z0}; in[z0] = 1; for (size_t h = 0; h < q.size() && (int)q.size() < M*n/840; h++) for (int y : nb[q[h]]) if (!in[y]) in[y] = 1, q.push_back(y);
      for (int x = 0; x < V; x++) if (cur[x] && !in[x/3]) S.assume(x+1); for (int x = 0; x < V; x++) if (cur[x] && in[x/3]) S.constrain(-(x+1)); S.constrain(0); for (int z : q) for (int j = 0; j < 3; j++) S.phase(rg() % 3 ? -(3*z+j+1) : 3*z+j+1);
      st.end = min(end, Cl::now() + chrono::milliseconds(300)); if (S.solve() == 10) take(false); } (void)lastseed; });
  for (auto &x : W) x.join(); hash.close(); for (auto &s : stat) cout << s.first << " | free of pure courses: kinds " << s.second[0] << " odd " << s.second[1] << " | with: kinds " << s.second[2] << " odd " << s.second[3] << "\n"; }
