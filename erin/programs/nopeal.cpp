// nopeal FILES... : for each kind of weak solution (kinds.h) a strict reason why no setting of its exchanges and Q-sets is a peal.
// (a) connectivity: join two sixes whenever ANY setting could lead from one to the other (all states that any exchange setting can use, both calls).
//     If the 840 sixes do not hang together even so, no setting has one loop.
// (b) parity: turning a complete Q-set changes the number of loops by an even number (it multiplies the walk by a 3-cycle). For exchanges: those that
//     touch a common triple form a zone; every setting of every zone is tried with the others at rest. Changes in different zones move disjoint sets of
//     sixes, so the signs multiply. If no setting of any zone changes the parity and the parity is even, no setting has one loop.
#include <functional>
#include "kinds.h"
int main(int c, char **a) {
  build(); setup(); vector<St> K; for (int i = 1; i < c; i++) for (auto &v : readsets(a[i])) { auto w = v; normal(w); auto s = pack(w); if (keys.insert(canon(s)).second) K.push_back(s); }
  map<string, int> sum; int sym5 = 0;
  for (size_t k = 0; k < K.size(); k++) {
    auto in = unpack(K[k]); bool odd; string inf = info(K[k], odd); auto F = freeex(in, 0); int n = F.size(); int sy = atoi(inf.c_str() + inf.find("sym") + 4); sym5 += sy >= 5;
    vector<char> may = in; for (int x : F) for (int s : EX[x % 100000]) may[s] = 1;
    vector<int> uf(NC); for (int i = 0; i < NC; i++) uf[i] = i; function<int(int)> fnd = [&](int x) { return uf[x] == x ? x : uf[x] = fnd(uf[x]); };
    for (int s = 0; s < NS; s++) if (may[s]) for (int f = 0; f < 2; f++) if (may[suc[s][f]]) uf[fnd(cl[s])] = fnd(cl[suc[s][f]]);
    int comp = 0; for (int i = 0; i < NC; i++) comp += fnd(i) == i;
    vector<int> z(n); for (int i = 0; i < n; i++) z[i] = i; function<int(int)> fz = [&](int x) { return z[x] == x ? x : z[x] = fz(z[x]); };
    map<int, int> at; for (int i = 0; i < n; i++) for (int s : EX[F[i] % 100000]) for (int m : mem_[cl[s]]) for (int t : {tOut[m], tIn[m]}) { if (at.count(t)) z[fz(i)] = fz(at[t]); else at[t] = i; }
    map<int, vector<int>> Z; for (int i = 0; i < n; i++) Z[fz(i)].push_back(i);
    long settings = 0, bad = 0, change = 0; size_t big = 0;
    for (auto &g : Z) { auto &e = g.second; big = max(big, e.size()); if (e.size() > 20) { bad = -1; break; }
      auto v = in; vector<char> pos(n, 0); Sol y;
      for (long m = 0; m < 1l << e.size(); m++) { if (m) { int i = e[__builtin_ctzl(m)]; flipex(v, EX[F[i] % 100000], (F[i] >= 100000) != (bool)pos[i] ? 4 : 0); pos[i] ^= 1; } settings++; if (!solve_arcs(v, y)) { bad++; continue; } if ((y.loops0 & 1) != odd) change++; } }
    string why = comp > 1 ? "not connected" : !odd && !change && bad >= 0 ? "even in every setting" : "OPEN"; sum[why]++;
    printf("kind %2zu: %s | sixes hang together in %d parts | exchanges %d in %zu zones (largest %zu), settings %ld, not solutions %ld, parity changed %ld | %s\n", k + 1, inf.c_str(), comp, n, Z.size(), big, settings, bad, change, why.c_str()); fflush(stdout);
  }
  printf("%zu kinds, %d with a symmetry of order 5 or more;", K.size(), sym5); for (auto &x : sum) printf(" %s: %d", x.first.c_str(), x.second); puts("");
}
