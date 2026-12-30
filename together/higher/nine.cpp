// nine.cpp [THREADS] [EVERY] [ANSWER] : can every order of nine numbers be found within 4 guesses?
// within.cpp says: after the first guess 1 2 ... 9 all answers but two (>>>>><<<< and its mirror image) can be finished with three more guesses. So only one of these two has to be looked at: 11581 orders.
// A plan that ends within 4 needs a second guess, and after each answer to it a third guess that tells all orders apart that are left (then the fourth is right). Here all 9! second guesses are tried.
// For each class that is left a third guess is looked for place by place, going back as soon as a part of the class can't be taken apart any more by the places that are left.
// With a fourth argument, the second guess, the plan is written down (nine-plan.txt; nine.py plays it).
// EVERY = 100 tries only every hundredth second guess. TEST: for other answers, which can be finished, like >>>>><<=< and >>>><><<<, the program must find a plan. All third guesses it finds are tried out.
#include <algorithm>
#include <atomic>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <mutex>
#include <string>
#include <thread>
#include <vector>
using namespace std; const int n = 9; struct R { signed char v[n]; }; static vector<R> P;
// in codes: 0 = smaller, 1 = right, 2 = larger
static int code(const R& g, const R& h) { int c = 0; for (int i = 0; i < n; i++) c = 3 * c + (h.v[i] > g.v[i] ? 2 : h.v[i] == g.v[i]); return c; }
struct Apart {                                                                 // is there an order g such that all orders of x give different answers to it?
  R g; long nodes = 0; int at[n];
  bool go(int d, int used, vector<R>& x, const vector<pair<int, int>>& parts) {
    if (parts.empty()) { int u = used; for (int k = d; k < n; k++) for (int b = 0; b < n; b++) if (!(u >> b & 1)) { u |= 1 << b; g.v[at[k]] = b; break; } return true; }
    if (d == n) return false; nodes++; int free = ~used & 511;
    for (auto [a, e] : parts) { long most = 1; for (int k = d; k < n && most < e - a; k++) { int m = 0; for (int q = a; q < e; q++) m |= 1 << x[q].v[at[k]]; if (m & (m - 1)) { int lo = __builtin_ctz(m), hi = 31 - __builtin_clz(m), in = 0; for (int b = lo; b <= hi; b++) if (free >> b & 1) in = max(in, (m & ((1 << b) - 1) ? 1 : 0) + (m >> b & 1) + (m >> (b + 1) ? 1 : 0)); most *= max(in, 1); } } if (most < e - a) return false; }
    int i = at[d]; for (int b = 0; b < n; b++) if (free >> b & 1) {
      vector<R> y = x; vector<pair<int, int>> np; for (auto [a, e] : parts) { auto lo = y.begin() + a, end = y.begin() + e; auto m1 = partition(lo, end, [&](const R& r) { return r.v[i] < b; }); auto m2 = partition(m1, end, [&](const R& r) { return r.v[i] == b; }); int p1 = m1 - y.begin(), p2 = m2 - y.begin(); if (p1 - a > 1) np.push_back({a, p1}); if (p2 - p1 > 1) np.push_back({p1, p2}); if (e - p2 > 1) np.push_back({p2, e}); }
      g.v[i] = b; if (go(d + 1, used | 1 << b, y, np)) return true; }
    return false;
  }
  bool find(const vector<R>& x) { if (x.size() < 2) return true; int w[n]; for (int i = 0; i < n; i++) { int m = 0; for (auto& r : x) m |= 1 << r.v[i]; at[i] = i; w[i] = __builtin_popcount(m); } stable_sort(at, at + n, [&](int a, int b) { return w[a] > w[b]; }); vector<R> y = x; return go(0, 0, y, {{0, (int)x.size()}}); }
};
static vector<R> group(const string& a) { vector<R> s; for (auto& p : P) { bool ok = true; for (int i = 0; i < n; i++) ok &= a[i] == '>' ? p.v[i] > i : a[i] == '<' ? p.v[i] < i : p.v[i] == i; if (ok) s.push_back(p); } return s; }
static void all(const string& a, int T, int every) {
  auto S = group(a); atomic<size_t> next{0}; atomic<long> tried{0}, good{0}, nodes{0}; atomic<int> sizebad[600]; mutex m; vector<size_t> which; for (auto& s : sizebad) s = 0; vector<thread> ts;
  for (int t = 0; t < T; t++) ts.emplace_back([&] { size_t i; while ((i = next++) * every < P.size()) { size_t j = i * every; tried++; vector<pair<int, int>> c; for (int k = 0; k < (int)S.size(); k++) c.push_back({code(P[j], S[k]), k}); sort(c.begin(), c.end());
      vector<vector<R>> cl; int last = -1; for (auto [z, k] : c) { if (z != last) cl.push_back({}), last = z; cl.back().push_back(S[k]); } sort(cl.begin(), cl.end(), [](auto& x, auto& y) { return x.size() > y.size(); });
      bool ok = true; for (auto& x : cl) { if (x.size() < 2) break; Apart p; bool f = p.find(x); nodes += p.nodes; if (f) { vector<int> z; for (auto& r : x) z.push_back(code(p.g, r)); sort(z.begin(), z.end()); if (unique(z.begin(), z.end()) != z.end()) { puts("WRONG: third guess doesn't tell them apart"); exit(1); } } else { ok = false; sizebad[min<size_t>(599, x.size())]++; break; } }
      if (ok) { good++; lock_guard<mutex> l(m); which.push_back(j); } } });
  for (auto& t : ts) t.join(); sort(which.begin(), which.end()); printf("%s: %zu orders, %ld second guesses tried, %ld of them can be finished within 4", a.c_str(), S.size(), (long)tried, (long)good); if (good) { printf(": "); for (size_t j : which) { for (int v : P[j].v) printf("%d", v + 1); printf(" "); if (&j - &which[0] == 5) { printf("..."); break; } } }
  int lo = 600; for (int s = 599; s > 1; s--) if (sizebad[s]) lo = s; if (lo < 600) printf("; the smallest class that couldn't be told apart has %d orders", lo); printf("; %ld steps\n", (long)nodes); fflush(stdout);
}
static void plan(const string& a, const string& second) {                        // writes the plan down: answer to the second guess, third guess
  auto S = group(a); R g; for (int i = 0; i < n; i++) g.v[i] = second[i] - '1'; map<int, vector<R>> cl; for (auto& s : S) cl[code(g, s)].push_back(s);
  printf("# after the first guess 123456789 and the answer %s: second guess %s; then for each answer the third guess, which tells apart all orders that are left\n", a.c_str(), second.c_str());
  for (auto& [z, x] : cl) { Apart p; if (x.size() == 1) p.g = x[0]; else if (!p.find(x)) { puts("no third guess"); exit(1); } string w(n, ' '); int y = z; for (int i = n - 1; i >= 0; i--) w[i] = "<=>"[y % 3], y /= 3; printf("%s ", w.c_str()); for (int b : p.g.v) printf("%d", b + 1); puts(""); }
}
int main(int c, char** v) {
  int T = c > 1 ? atoi(v[1]) : 8, every = c > 2 ? atoi(v[2]) : 1; R p; for (int i = 0; i < n; i++) p.v[i] = i; do P.push_back(p); while (next_permutation(p.v, p.v + n));
  if (c > 4) { plan(v[3], v[4]); return 0; }
  if (c > 3) { all(v[3], T, every); return 0; }
  all(">>>>><<=<", T, max(every, 40)); all(">>>>><<<<", T, every);
}
