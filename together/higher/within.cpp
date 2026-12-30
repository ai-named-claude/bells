// within.cpp N [THREADS] : higher or lower with N bells. How many of the N! orders can be found within 1, 2, 3 rings at best, and can one plan do all that and be done after 4?
// Within 2: one order for every different answer to the first ring (the first ring may be the home order: places can be renamed). Within 3: for each of these answers the second ring that splits it into the most different answers.
// These two can be at odds: a second ring that can't be right itself may split better than any that can. For the average only the sum of both counts, as long as everything is found within 4:
// average * N! = sum over r >= 0 of (orders not found within r rings). So for each group: the most of (1 if the second ring is possible) + (different answers to it), and then see whether a third ring that may be right itself can take the rest apart completely.
// Where it can't (two groups for 9 bells), the third ring is chosen by the same count, and the cost is compared with what any other second ring would lose at once.
#include <algorithm>
#include <atomic>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <thread>
#include <vector>
using namespace std; int n; using Row = vector<int8_t>;
struct Group { vector<Row> w; };
struct Try {                                                                  // all guesses for one group, codes built up place by place
  const vector<Row>& w; int m; vector<vector<uint32_t>> at; vector<uint32_t> tmp; vector<uint32_t> stamp; uint32_t now = 0, same = 0; int8_t g[10]; int most = 0, both = 0, second = 0; bool list; vector<Row> best; int stop;
  Try(const vector<Row>& w, bool list, int stop) : w(w), m(w.size()), at(n + 1, vector<uint32_t>(w.size())), list(list), stop(stop) { uint32_t p = 1; for (int i = 0; i < n; i++) p *= 3, same = same * 3 + 1; stamp.assign(p, 0); go(0, 0); }
  bool go(int i, int used) {
    if (i == n) { now++; int d = 0; for (int k = 0; k < m; k++) { auto& s = stamp[at[n][k]]; if (s != now) s = now, d++; } if (d > most) most = d; int in = 0; if (list) for (int k = 0; k < m && !in; k++) in = at[n][k] == same; if (d + in > both) second = both, both = d + in, best.clear(); else if (d + in < both && d + in > second) second = d + in; if (list && d + in == both) best.push_back(Row(g, g + n)); return stop && most >= stop; }
    for (int b = 0; b < n; b++) if (!(used >> b & 1)) { g[i] = b; for (int k = 0; k < m; k++) at[i + 1][k] = at[i][k] * 3 + (w[k][i] > b) * 2 + (w[k][i] == b); if (go(i + 1, used | 1 << b)) return true; } return false;
  }
};
static map<uint32_t, vector<Row>> split(const vector<Row>& w, const Row& g) { map<uint32_t, vector<Row>> r; for (auto& x : w) { uint32_t c = 0; for (int i = 0; i < n; i++) c = c * 3 + (x[i] > g[i]) * 2 + (x[i] == g[i]); r[c].push_back(x); } return r; }
// Can the orders in x be told apart by one guess that may be right itself? Then the rest costs as little as can be: one order with this guess, all others with the next.
static bool done(const vector<Row>& x) { if (x.size() <= 2) return true; for (auto& h : x) if (split(x, h).size() == x.size()) return true; return false; }
static bool alldone(const vector<Row>& x, const Row& h) { for (auto& [k, y] : split(x, h)) if (y != vector<Row>{h} && !done(y)) return false; return true; }
int main(int c, char** v) {
  n = atoi(v[1]); int T = c > 2 ? atoi(v[2]) : 8; Row p(n); for (int i = 0; i < n; i++) p[i] = i; Row home = p; vector<Row> all; do all.push_back(p); while (next_permutation(p.begin(), p.end()));
  auto first = split(all, home); vector<vector<Row>> gs; size_t big = 0; for (auto& [k, w] : first) if (w[0] != home || w.size() > 1) gs.push_back(w), big = max(big, w.size()); sort(gs.begin(), gs.end(), [](auto& a, auto& b) { return a.size() > b.size(); });
  atomic<size_t> next{0}; atomic<long> found{1}, sum{0}; atomic<int> notfour{0}, odds{0}, open{0}, margin{1 << 30}; atomic<long> later{0}; vector<thread> ts;
  for (int t = 0; t < T; t++) ts.emplace_back([&] { for (size_t i; (i = next++) < gs.size();) { auto& w = gs[i]; if (w.size() <= 2) { found += w.size(); sum += w.size() + 1; continue; } Try a(w, true, 0); found += a.most; sum += a.both; if (a.both < a.most + 1) odds++; bool four = false;
      for (auto& g : a.best) { if (alldone(w, g)) { four = true; break; } }
      if (!four) {                                                            // the best second guesses are not enough: what do they cost more, and could another second guess cost less?
        notfour++; int least = 1 << 30; for (auto& g : a.best) { int more = 0; for (auto& [k, x] : split(w, g)) if (x != vector<Row>{g} && !done(x)) { Try b(x, true, 0); bool ok = false; for (auto& h : b.best) if (alldone(x, h)) { ok = true; break; } more = ok ? more + (int)x.size() + 1 - b.both : 1 << 29; } least = min(least, more); }
        if (least <= a.both - a.second) later += least; else open++; margin = min((int)margin, a.both - a.second); } } });
  for (auto& t : ts) t.join();
  long N = all.size(), two = gs.size() + 1, three = found, pw = 1; for (int i = 0; i < n; i++) pw *= 3;
  printf("%d bells, %ld orders: at best 1 within 1 ring, %ld within 2 (formula %ld), %ld within 3; largest group after the first ring %zu; groups that then need more than 4: %d\n", n, N, two, (pw - 2 * n + 3) / 4, three, big, (int)notfour);
  long low = N + (N - 1) + 2 * N - 2 - sum + later;                         // everything found within 4 except the "later" ones, which need a fifth ring
  printf("   sum of rings %s%ld, average %.4f; found within 4 by such a plan: %ld; groups in which the ring that splits best can't be right: %d\n", open ? "at least " : "", low, (double)low / N, N - (long)later, (int)odds);
  if (notfour) printf("   in the %d groups that need more than 4 with the best second ring, any other second ring costs at least %d rings more in all, the best one %.0f\n", (int)notfour, (int)margin, (double)later / notfour);
}
