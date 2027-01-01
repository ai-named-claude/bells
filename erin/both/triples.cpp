// triples THREADS MOST : families F of threes of places. Is there S in the even rows with exactly one row in each class "the same bells in the same places outside the three",
// for every three of the family at once? Equations modulo 3. Prints the SMALLEST impossible families up to renumbering of the places, up to MOST threes.
#include <algorithm>
#include <array>
#include <atomic>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <set>
#include <string>
#include <thread>
#include <vector>
using namespace std; typedef array<int,7> R; typedef unsigned long long u;
static const int N = 2521, M = (N + 63) / 64; struct V { u a[M], b[M]; };
static vector<R> ALL; static map<R,int> col; static vector<array<int,3>> TR; static vector<vector<V>> EQ; static vector<array<int,35>> ACT;
static int par(const R&x) { int s = 0; for (int i = 0; i < 7; i++) for (int j = i + 1; j < 7; j++) s ^= x[i] > x[j]; return s; }
struct Sys { vector<V> row; vector<int> at; bool dead = false; Sys() : at(N, -1) {}
  void add(V v) { for (int w = M - 1; w >= 0; w--) while (u m = (v.a[w] | v.b[w]) & (w ? ~0ull : ~1ull)) { int c = 63 - __builtin_clzll(m), h = w * 64 + c; bool two = v.b[w] >> c & 1;
        if (at[h] < 0) { if (two) for (int i = 0; i < M; i++) swap(v.a[i], v.b[i]); at[h] = row.size(); row.push_back(v); return; }
        const V&p = row[at[h]]; for (int i = 0; i <= w; i++) { u a = v.a[i], b = v.b[i], c1 = two ? p.a[i] : p.b[i], d = two ? p.b[i] : p.a[i], n = ~(a | b), k = ~(c1 | d); v.a[i] = (a & k) | (n & c1) | (b & d); v.b[i] = (b & k) | (n & d) | (a & c1); } }
    if ((v.a[0] | v.b[0]) & 1) dead = true; } };
static u canon(u f) { u best = ~0ull; for (auto&p : ACT) { u g = 0; for (u m = f; m; m &= m - 1) g |= 1ull << p[__builtin_ctzll(m)]; best = min(best, g); } return best; }
static string show(u f) { string s; for (u m = f; m; m &= m - 1) { for (int x : TR[__builtin_ctzll(m)]) s += char('1' + x); s += ' '; } return s; }
static pair<bool,int> dead(u f) { Sys y; for (u m = f; m && !y.dead; m &= m - 1) for (auto&v : EQ[__builtin_ctzll(m)]) { y.add(v); if (y.dead) break; } return {y.dead, (int)y.row.size()}; }
int main(int c, char**a) { R p{0,1,2,3,4,5,6}; do { ALL.push_back(p); if (!par(p)) { int n = col.size() + 1; col[p] = n; } } while (next_permutation(p.begin(), p.end()));
  for (int i = 0; i < 7; i++) for (int j = i + 1; j < 7; j++) for (int k = j + 1; k < 7; k++) TR.push_back({i, j, k});
  for (auto&t : TR) { vector<V> e; for (auto&r : ALL) if (!par(r)) { R x = r, y = r; x[t[0]] = r[t[1]]; x[t[1]] = r[t[2]]; x[t[2]] = r[t[0]]; y[t[0]] = r[t[2]]; y[t[1]] = r[t[0]]; y[t[2]] = r[t[1]]; if (r < x && r < y) { V v{}; for (auto&z : {r, x, y}) { int k = col.at(z); v.a[k/64] |= 1ull << (k%64); } v.b[0] |= 1; e.push_back(v); } } EQ.push_back(e); }
  for (auto&q : ALL) { array<int,35> m; for (int i = 0; i < 35; i++) { array<int,3> t{q[TR[i][0]], q[TR[i][1]], q[TR[i][2]]}; sort(t.begin(), t.end()); m[i] = find(TR.begin(), TR.end(), t) - TR.begin(); } ACT.push_back(m); }
  vector<u> level{0}; vector<u> bad; int T = atoi(a[1]);
  auto holds = [&](u f) { for (u b : bad) for (auto&p : ACT) { u g = 0; for (u m = b; m; m &= m - 1) g |= 1ull << p[__builtin_ctzll(m)]; if ((g & f) == g) return true; } return false; };
  for (int n = 1; n <= atoi(a[2]); n++) { set<u> cand; for (u f : level) for (int i = 0; i < 35; i++) if (!(f >> i & 1)) cand.insert(canon(f | 1ull << i));
    vector<u> cs; for (u f : cand) if (!holds(f)) cs.push_back(f); vector<pair<bool,int>> res(cs.size()); atomic<size_t> nx{0}; vector<thread> th;
    for (int t = 0; t < T; t++) th.emplace_back([&] { for (size_t i; (i = nx++) < cs.size();) res[i] = dead(cs[i]); }); for (auto&t : th) t.join();
    level.clear(); int d = 0; for (size_t i = 0; i < cs.size(); i++) if (res[i].first) { bad.push_back(cs[i]); d++; printf("  impossible: %s\n", show(cs[i]).c_str()); } else { level.push_back(cs[i]); if (n <= 3) printf("  passes:     %s rank %d\n", show(cs[i]).c_str(), res[i].second); }
    printf("%d threes: %zu families in all, %zu without a smaller impossible one, %d of them impossible\n", n, cand.size(), cs.size(), d); fflush(stdout); } }
