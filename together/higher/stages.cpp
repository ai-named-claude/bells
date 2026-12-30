// stages.cpp : finds orders that are bad for the rule to remember (or for a plan that guesses some order that is still possible).
// A stage begins with L places whose hidden numbers are the L numbers of a block, in any order, and nothing more is known.
// The opponent protects m = L/RATIO numbers in the middle of the block (B). For J guesses every place that has never been given a number
// of B is told where B lies. A place that does get a number of B is given a hidden number outside, as far away as possible.
// After J guesses the numbers of B and the places that never met them are the block of the next stage. The last few numbers: all orders are tried.
// For J = 3 and RATIO = 4 this is the opponent of the proof (opponent.py). More than that is an experiment: it may fail, and then it says so.
//   g++ -O2 -std=c++17 -o stages stages.cpp
//   [TAIL=12] ./stages N RULE J [RATIO] [FILE]     RULE: mid (the rule to remember) or rand (an order that is still possible, partly by chance)
//                                                  RATIO: at least J+1. Blocks smaller than TAIL are halved. FILE: the hidden order, one line
// Prints the sizes of the blocks and the length of the game. Every order is played again from the start.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <numeric>
#include <queue>
#include <random>
#include <string>
#include <vector>
using namespace std; typedef vector<int> VI;
int n; string rule; VI lo, hi; mt19937_64 rng;                          // what the guesser knows: lo < hidden < hi
VI guess() {
  VI ord(n), g(n); iota(ord.begin(), ord.end(), 0); stable_sort(ord.begin(), ord.end(), [&](int i, int j) { return lo[i] + hi[i] < lo[j] + hi[j]; });
  for (int k = 0; k < n; k++) g[ord[k]] = k; 
  if (rule == "rand") {                                                 // the place that ends first gets the number, equal ones by chance
    vector<vector<int>> at(n); for (int i = 0; i < n; i++) at[lo[i] + 1].push_back(i); priority_queue<pair<long, int>, vector<pair<long, int>>, greater<pair<long, int>>> q;
    for (int y = 0; y < n; y++) { for (int i : at[y]) q.push({(long)hi[i] * 1000000 + rng() % 1000000, i}); if (q.empty() || hi[q.top().second] <= y) { puts("no order left"); exit(1); } g[q.top().second] = y; q.pop(); } }
  return g; }
void tell(const VI& g, const VI& h) { for (int i = 0; i < n; i++) if (h[i] == g[i]) lo[i] = g[i] - 1, hi[i] = g[i] + 1; else if (h[i] > g[i]) lo[i] = max(lo[i], g[i]); else hi[i] = min(hi[i], g[i]); }
int play(const VI& h) { lo.assign(n, -1); hi.assign(n, n); rng.seed(12345); for (int r = 1;; r++) { VI g = guess(); if (g == h) return r; tell(g, h); if (r > 100000) return -1; } }
int main(int c, char** A) {
  n = atoi(A[1]); rule = A[2]; int J = atoi(A[3]); double ratio = c > 4 ? atof(A[4]) : J + 1; int tail = getenv("TAIL") ? atoi(getenv("TAIL")) : 2 * (J + 1); rng.seed(12345); lo.assign(n, -1); hi.assign(n, n); VI h(n, -1);
  VI U(n); iota(U.begin(), U.end(), 0); int b0 = 0, b1 = n, round = 0;   // U: places without a hidden number yet; block [b0, b1)
  printf("%s, %d numbers, stages of %d guesses. blocks: %d", rule.c_str(), n, J, n);
  while (b1 - b0 > 6) {
    int L = b1 - b0, j = J; if (L < tail) j = 1; int m = min(L / (j + 1), max(1, j == J ? (int)(L / ratio) : L / (j + 1)));
    // N: the numbers outside B that have no place yet, nearest first; ring of guess t: the farthest that are left
    int B0 = b0 + (L - m) / 2, B1 = B0 + m, l0 = b0, r1 = b1, f0 = B0, f1 = B1;           // free numbers: [l0, B0), B, [B1, r1)
    for (int t = 1; t <= j; t++) {
      VI g = guess(); round++; int out = (f0 - l0) + (r1 - f1), want = t == j ? out : min(out, (int)ceil((L - m) / (double)j)), nl = min(f0 - l0, (want + (t & 1)) / 2), nr = min(r1 - f1, want - nl); nl = min(f0 - l0, want - nr);
      VI R; for (int y = l0; y < l0 + nl; y++) R.push_back(y); for (int y = r1 - nr; y < r1; y++) R.push_back(y); int q = R.size(); l0 += nl; r1 -= nr;
      VI hit, rest; for (int i : U) (g[i] >= B0 && g[i] < B1 ? hit : rest).push_back(i);
      auto can = [&](int i, int y) { return lo[i] < y && y < hi[i]; }; VI at(q, -1), mine(n, -1);
      auto greedy = [&](const VI& S) { vector<VI> beg(q + 1); for (int i : S) { int k = upper_bound(R.begin(), R.end(), lo[i]) - R.begin(); beg[k].push_back(i); } priority_queue<pair<int, int>, vector<pair<int, int>>, greater<pair<int, int>>> pq;
        for (int k = 0; k < q; k++) { for (int i : beg[k]) pq.push({hi[i], i}); if (at[k] >= 0) continue; while (!pq.empty() && pq.top().first <= R[k]) pq.pop(); if (pq.empty()) continue; at[k] = pq.top().second; mine[at[k]] = k; pq.pop(); } };
      greedy(hit); greedy(rest); VI all = hit; all.insert(all.end(), rest.begin(), rest.end());
      for (int k = 0; k < q; k++) if (at[k] < 0) {                      // a way through, by exchange; a hit place that has a number keeps one
        VI from(q, -2), by(n, -1), Q{k}; from[k] = -1; int end = -1; for (size_t z = 0; z < Q.size() && end < 0; z++) for (int i : all) if (by[i] < 0 && can(i, R[Q[z]])) { by[i] = Q[z]; if (mine[i] < 0) { end = i; break; } if (from[mine[i]] == -2) { from[mine[i]] = i; Q.push_back(mine[i]); } }
        if (end < 0) { printf(" [number %d finds no place]\n", R[k]); return 1; }
        for (int i = end; i >= 0;) { int k2 = by[i]; int old = at[k2]; at[k2] = i; mine[i] = k2; i = old; if (k2 == k) break; } }
      for (int k = 0; k < q; k++) h[at[k]] = R[k];
      int left = 0; for (int i : hit) if (mine[i] < 0) { if (left++ & 1) h[i] = --B1; else h[i] = B0++; }     // hit places without a number outside take the ends of B
      VI U2; for (int i : U) if (h[i] < 0) U2.push_back(i); U = U2;
      if (left > 2) printf(" (-%d)", left);
      // the answers. A place without a number: towards B
      for (int i = 0; i < n; i++) if (h[i] >= 0) { if (h[i] == g[i]) lo[i] = g[i] - 1, hi[i] = g[i] + 1; else if (h[i] > g[i]) lo[i] = max(lo[i], g[i]); else hi[i] = min(hi[i], g[i]); }
        else if (g[i] < B0) lo[i] = max(lo[i], g[i]); else if (g[i] >= B1) hi[i] = min(hi[i], g[i]); else { puts("??"); return 1; }
    }
    b0 = B0; b1 = B1; if ((int)U.size() != b1 - b0) { printf("sizes %zu %d\n", U.size(), b1 - b0); return 1; } printf(" %d", b1 - b0);
    for (int i : U) if (lo[i] >= b0 || hi[i] < b1) { puts("not a block"); return 1; }
    if (b1 - b0 < 1) break; }
  // the last few: all orders
  int k = b1 - b0, best = -1; VI p(k), H; int tries = 0; iota(p.begin(), p.end(), 0); do { VI h2 = h; for (int x = 0; x < k; x++) h2[U[x]] = b0 + p[x]; int r = play(h2); if (r > best) best = r, H = h2; } while (next_permutation(p.begin(), p.end()) && ++tries < (n > 100000 ? 8 : 100000));
  printf(". Rounds in stages %d, game %d guesses, log2 n = %.2f\n", round, best, __builtin_log2(n));
  VI chk = H; sort(chk.begin(), chk.end()); for (int i = 0; i < n; i++) if (chk[i] != i) { puts("not an order"); return 1; }
  if (c > 5) { FILE* f = fopen(A[5], "w"); for (int x : H) fprintf(f, "%d ", x + 1); fclose(f); }
}
