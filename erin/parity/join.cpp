// join PROBLEMS THREADS TRIES OUT < sets of walk.cpp (d P, 840 starts, k.., s..) : how few round blocks, when every joint with a choice is set in the best way?
// pieces = what no choice joins (a lower bound). Where that is 1: TRIES random orders of going through the choices and keeping what joins. Peals go to OUT: d P, 840 starts, and c followed by the call at each of them (P or B).
#include <algorithm>
#include <array>
#include <atomic>
#include <fstream>
#include <iostream>
#include <map>
#include <mutex>
#include <numeric>
#include <random>
#include <sstream>
#include <string>
#include <thread>
#include <vector>
using namespace std;
int main(int, char **a) {
  map<string, vector<array<int,6>>> R; { ifstream f(a[1]); string w, d, P; int n; while (f >> w >> d >> P >> n) { auto &r = R[d + ' ' + P]; r.resize(n); for (auto &x : r) for (int &y : x) f >> y; } } if (R.size() != 261) return 1;
  int th = atoi(a[2]), tries = atoi(a[3]); ofstream out(a[4], ios::app); mutex mi, mo; struct St { map<int, array<long,2>> by; long sets = 0, one = 0, peals = 0; int pieces = 9999, k = 9999; }; map<string, St> T; vector<thread> W;
  for (int t = 0; t < th; t++) W.emplace_back([&, t] { mt19937 rg(t + 1); vector<string> L; while (true) { L.clear(); { lock_guard<mutex> g(mi); string l; while (L.size() < 200 && getline(cin, l)) L.push_back(l); } if (L.empty()) break;
    for (auto &l : L) { istringstream s(l); string d, P, w; s >> d >> P; auto &ring = R.at(d + ' ' + P); vector<char> u(2520, 0); vector<int> on; while (s >> w) if (isdigit(w[0])) { int x = stoi(w); u[x] = 1; on.push_back(x); } if (on.size() != 840) { cerr << "bad line\n"; exit(1); }
      vector<int> to(2520, -1), par(2520); iota(par.begin(), par.end(), 0); auto f = [&](int x) { while (par[x] != x) x = par[x] = par[par[x]]; return x; }; vector<array<int,6>> Q;   // the six numbers of the ring: plain takes q0 q1 q2 to q3 q4 q5, bob to q5 q3 q4
      for (auto &r : ring) { int o = 0, i = 0; for (int j = 0; j < 3; j++) o |= u[r[j]] << j, i |= u[r[3+j]] << j; int ways = 0; for (int call = 0; call < 8; call++) if (!(call & ~o)) { int got = 0; bool ok = true; for (int j = 0; j < 3; j++) if (o >> j & 1) { int y = call >> j & 1 ? (j+2)%3 : j; ok &= !(got >> y & 1); got |= 1 << y; } if (!ok || got != i) continue; for (int j = 0; j < 3; j++) if (o >> j & 1) { int y = r[3 + (call >> j & 1 ? (j+2)%3 : j)]; if (!ways) to[r[j]] = y; par[f(r[j])] = f(y); } ways++; } if (!ways) { cerr << "false set\n"; exit(1); } if (ways > 1) { if (o != 7) { cerr << "a choice that is no Q-set\n"; exit(1); } Q.push_back(r); } }
      int pieces = 0; for (int x : on) pieces += f(x) == x; auto count = [&](const vector<int> &to) { vector<char> z(2520, 0); int k = 0; for (int x : on) if (!z[x]) { k++; for (int y = x; !z[y]; y = to[y]) z[y] = 1; } return k; };
      auto flip = [](vector<int> &t, const array<int,6> &q) { bool p = t[q[0]] == q[3]; t[q[0]] = p ? q[5] : q[3]; t[q[1]] = p ? q[3] : q[4]; t[q[2]] = p ? q[4] : q[5]; };
      int best = count(to); auto bestto = to; if (pieces == 1 && best > 1) for (int tr = 0; tr < tries && best > 1; tr++) { auto t2 = to; int k = best; for (auto &q : Q) if (rg() & 1) flip(t2, q); k = count(t2); bool more = true; while (more && k > 1) { more = false; shuffle(Q.begin(), Q.end(), rg); for (auto &q : Q) { auto t3 = t2; flip(t3, q); int k3 = count(t3); if (k3 < k) { t2 = t3; k = k3; more = true; } } } if (k < best) best = k, bestto = t2; }
      lock_guard<mutex> g(mo); auto &z = T[d + ' ' + P]; z.sets++; z.by[min(pieces, 12)][count(to) % 2]++; z.one += pieces == 1; z.pieces = min(z.pieces, pieces); z.k = min(z.k, best); if (best == 1) { z.peals++; out << d << ' ' << P; for (int x : on) out << ' ' << x; out << " c"; vector<int> plain(2520); for (auto &r : ring) for (int j = 0; j < 3; j++) plain[r[j]] = r[3+j]; for (int x : on) out << (bestto[x] == plain[x] ? 'P' : 'B'); out << '\n'; } } } });
  for (auto &x : W) x.join(); for (auto &x : T) { cout << x.first << " sets " << x.second.sets << " | fewest pieces " << x.second.pieces << ", sets in one piece " << x.second.one << " | fewest blocks " << x.second.k << " | sets with a peal " << x.second.peals << " | pieces (12 = 12 and more): even/odd"; for (auto &y : x.second.by) cout << " " << y.first << ":" << y.second[0] << "/" << y.second[1]; cout << "\n"; } }
