// family KINDS OUT THREADS : for each of the 60 kinds, all starts that occur in ANY complete set with the same table (how many sixes begin with each order of four bells in front). One line per kind, starts as rows.
#include <cadical/cadical.hpp>
#include <algorithm>
#include <array>
#include <atomic>
#include <fstream>
#include <iostream>
#include <map>
#include <sstream>
#include <string>
#include <thread>
#include <vector>
using namespace std; typedef string R;
R pl(const R &s) { return {s[2],s[0],s[4],s[1],s[6],s[3],s[5]}; } R bo(const R &s) { return {s[2],s[0],s[4],s[1],s[3],s[5],s[6]}; }
int main(int, char **a) {
  vector<R> ev; map<R,int> ix; R p = "1234567"; do { int k = 0; for (int i = 0; i < 7; i++) for (int j = i+1; j < 7; j++) k += p[i] > p[j]; if (k % 2 == 0) ix[p] = ev.size(), ev.push_back(p); } while (next_permutation(p.begin(), p.end()));
  int V = ev.size(); vector<int> P(V), B(V), inP(V); map<R,vector<int>> in6; for (int x = 0; x < V; x++) P[x] = ix[pl(ev[x])], B[x] = ix[bo(ev[x])], in6[ev[x].substr(3)].push_back(x); for (int x = 0; x < V; x++) inP[P[x]] = x;
  vector<array<int,6>> J; vector<char> done(V, 0); for (int x = 0; x < V; x++) if (!done[x]) { array<int,6> j; int y = x; for (int i = 0; i < 3; i++) { j[i] = y; done[y] = 1; j[3+i] = P[y]; y = inP[B[y]]; } J.push_back(j); } if (J.size() != 840) return 1;
  vector<vector<int>> K; ifstream f(a[1]); string l; while (getline(f, l)) { istringstream s(l); R w; vector<int> o; while (s >> w) o.push_back(ix.at(w)); if (o.size() != 840) return 1; K.push_back(o); } vector<string> out(K.size()); atomic<int> next{0}; vector<thread> W;
  for (int t = 0; t < atoi(a[3]); t++) W.emplace_back([&] { for (int q; (q = next++) < (int)K.size();) { vector<char> on(V, 0); for (int x : K[q]) on[x] = 1; CaDiCaL::Solver S; S.set("quiet", 1);
    for (auto &z : in6) { for (int x : z.second) S.add(x+1); S.add(0); for (int i = 0; i < 3; i++) for (int j = i+1; j < 3; j++) S.clause(-(z.second[i]+1), -(z.second[j]+1)); }
    for (auto &r : J) { int m = 0; for (int i = 3; i < 6; i++) m += on[r[i]]; for (int o = 0; o < 64; o++) { bool good = __builtin_popcount(o & 7) == m && __builtin_popcount(o >> 3) == m; if (good && m == 1) { int s = 0, g = 0; for (int i = 0; i < 3; i++) { if (o >> i & 1) s = r[i]; if (o >> (3+i) & 1) g = r[3+i]; } good = P[s] == g || B[s] == g; } if (!good) { for (int i = 0; i < 6; i++) S.add(o >> i & 1 ? -(r[i]+1) : r[i]+1); S.add(0); } } }
    vector<char> can(V, 0); for (int x : K[q]) can[x] = 1; int n = 840; for (int x = 0; x < V; x++) if (!can[x]) { S.assume(x+1); if (S.solve() == 10) for (int y = 0; y < V; y++) if (S.val(y+1) > 0 && !can[y]) can[y] = 1, n++; } ostringstream s; for (int x = 0; x < V; x++) if (can[x]) s << ev[x] << ' '; out[q] = s.str(); } });
  for (auto &x : W) x.join(); ofstream o(a[2]); for (auto &s : out) o << s << '\n'; }
