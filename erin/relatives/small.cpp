// small CAP THREADS < problems : for every problem of small.py all complete sets (starts, one for each six, every ring right), up to CAP; for each the loops, with every setting of the Q-sets (all 2^q if q <= 14, else 20000 random ones).
// Prints: d P | sets (+ if cut off at CAP) | with an odd number of loops | fewest loops | sets that become a peal | one peal as calls.
#include <cadical/cadical.hpp>
#include <array>
#include <atomic>
#include <iostream>
#include <mutex>
#include <random>
#include <sstream>
#include <string>
#include <thread>
#include <vector>
using namespace std;
struct Pr { string name; int n; vector<array<int, 6>> ring; };
int main(int c, char **a) {
  long cap = atol(a[1]); int th = atoi(a[2]); vector<Pr> L; string w; while (cin >> w) { Pr p; string d, P; int m; cin >> d >> P >> m; p.name = d + " " + P; p.n = m; p.ring.resize(m); for (auto &r : p.ring) for (int &x : r) cin >> x; L.push_back(p); }
  bool ok[64]; for (int m = 0; m < 64; m++) { ok[m] = false; int o = m & 7, i = m >> 3; for (int call = 0; call < 8; call++) { int got = 0; bool good = true; for (int j = 0; j < 3; j++) if (o >> j & 1) { int t = call >> j & 1 ? (j + 2) % 3 : j; if (got >> t & 1) good = false; got |= 1 << t; } if (good && got == i) ok[m] = true; } }
  int cnt = 0; for (bool b : ok) cnt += b; cerr << "allowed patterns " << cnt << endl;                 // 17 is right
  atomic<size_t> nx{0}; mutex mu; vector<thread> W;
  for (int t = 0; t < th; t++) W.emplace_back([&] { size_t k; while ((k = nx++) < L.size()) { Pr &p = L[k]; int n = p.n, V = 3 * n; CaDiCaL::Solver S; S.set("quiet", 1);
      for (int z = 0; z < n; z++) { S.clause(3 * z + 1, 3 * z + 2, 3 * z + 3); S.clause(-(3 * z + 1), -(3 * z + 2)); S.clause(-(3 * z + 1), -(3 * z + 3)); S.clause(-(3 * z + 2), -(3 * z + 3)); }
      for (auto &r : p.ring) for (int m = 0; m < 64; m++) if (!ok[m]) { for (int j = 0; j < 6; j++) S.add(m >> j & 1 ? -(r[j] + 1) : r[j] + 1); S.add(0); }
      long sets = 0, odd = 0, peals = 0; int low = 1 << 30; string one; mt19937 rg(1); vector<char> u(V); vector<int> to(V), call(V), seen(V, 0); int stamp = 0; bool more = false;
      while (S.solve() == 10) { if (sets == cap) { more = true; break; } sets++; for (int x = 0; x < V; x++) u[x] = S.val(x + 1) > 0; for (int x = 0; x < V; x++) if (u[x]) S.add(-(x + 1)); S.add(0);
        vector<int> q; for (int t = 0; t < n; t++) { auto &r = p.ring[t]; int o = 0, i = 0; for (int j = 0; j < 3; j++) { o |= u[r[j]] << j; i |= u[r[3 + j]] << j; } if (o == 7) q.push_back(t);
          for (int cc = 0; cc < 8; cc++) { int got = 0; bool good = !(cc & ~o); for (int j = 0; j < 3; j++) if (o >> j & 1) { int y = cc >> j & 1 ? (j + 2) % 3 : j; if (got >> y & 1) good = false; got |= 1 << y; } if (good && got == i) { for (int j = 0; j < 3; j++) if (o >> j & 1) { bool b = cc >> j & 1; call[r[j]] = b; to[r[j]] = r[3 + (b ? (j + 2) % 3 : j)]; } break; } } }
        auto loops = [&] { stamp++; int l = 0; for (int x = 0; x < V; x++) if (u[x] && seen[x] != stamp) { l++; for (int y = x; seen[y] != stamp; y = to[y]) seen[y] = stamp; } return l; };
        auto turn = [&](int t, bool b) { auto &r = p.ring[t]; for (int j = 0; j < 3; j++) { call[r[j]] = b; to[r[j]] = r[3 + (b ? (j + 2) % 3 : j)]; } };
        int l = loops(), best = l; if (l % 2) odd++; long N = q.size() <= 14 ? 1L << q.size() : 20000; if (l % 2 || best < low) for (long s = 0; s < N && best > 1; s++) { for (size_t j = 0; j < q.size(); j++) turn(q[j], q.size() <= 14 ? s >> j & 1 : rg() >> 9 & 1); best = min(best, loops()); }
        low = min(low, best); if (best == 1) { peals++; if (one.empty()) { int x = 0; while (!u[x]) x++; for (int i = 0, y = x; i < n; i++, y = to[y]) one += "pb"[call[y]]; } } }
      ostringstream o; o << p.name << " | sets " << sets << (more ? "+" : "") << " | odd " << odd << " | fewest " << (sets ? to_string(low) : "-") << " | PEALS " << peals << " | " << one << "\n"; lock_guard<mutex> g(mu); cout << o.str() << flush; } });
  for (auto &x : W) x.join(); }
