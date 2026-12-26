// nofifteen CELLS : why Dudeney's frame does not hold fifteen halfpennies (see no-fifteen.md).
// 15 points in a rectangle 4 by 2, any two at least 1 apart; every bound is a whole number of 1/2000 and is rounded down, so that the true x of a point is never smaller than the number here.
// Sorted by x, a point pushes a later one: if their heights differ by d < 1, the later one stands at least sqrt(1-d*d) further right.  Heights are put into CELLS equal closed cells; for two cells the greatest possible difference counts.
// State after k points: g[c], the least x that a later point in cell c can have.  If one state is nowhere greater than another, everything that can follow the other can follow it too, and the other is dropped.
// A state carries a mark if some point so far lies in a cell that is not near 0, 1 or 2 (the two lowest, the two middle, the two highest cells); a marked state is never dropped in favour of an unmarked one.
#include <algorithm>
#include <array>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <vector>
int main(int ac, char** av) {
  const int H = ac > 1 ? atoi(av[1]) : 20, R = H/2, U = 2000, WIDTH = 4*U, N = 15; if (H % 2 || H < 8 || H > 64) return 1;
  typedef std::array<int, 64> G; std::vector<int> push(H, -1);
  for (int d = 0; d+1 < R; d++) { int s = 0; while ((long long)(s+1)*(s+1)*R*R <= (long long)U*U*(R*R-(d+1)*(d+1))) s++; push[d] = s; }
  auto near = [&](int c) { return c < 2 || c >= H-2 || c == R-1 || c == R; };
  std::map<G, bool> level; level[G{}] = false;
  for (int k = 1; k <= N; k++) {
    std::map<G, bool> all;
    for (auto& [g, mark] : level) for (int c = 0; c < H; c++) {
      int x = g[c]; if (x > WIDTH) continue;
      G t{}; for (int d = 0; d < H; d++) { t[d] = std::max(g[d], x); int p = push[abs(c-d)]; if (p >= 0) t[d] = std::max(t[d], x+p); }
      G m{}; for (int d = 0; d < H; d++) m[d] = t[H-1-d];                      // upside down: the same question
      bool& b = all[std::min(t, m)]; b = b || mark || !near(c);
    }
    std::vector<std::pair<long, const std::pair<const G, bool>*>> order; for (auto& s : all) { long sum = 0; for (int v : s.first) sum += v; order.push_back({2*sum-s.second, &s}); }
    std::sort(order.begin(), order.end(), [](auto& a, auto& b) { return a.first != b.first ? a.first < b.first : a.second->first < b.second->first; });
    level.clear(); std::vector<const std::pair<const G, bool>*> kept; int marked = 0;
    for (auto& [_, s] : order) {
      bool drop = false; for (auto q : kept) { if (s->second && !q->second) continue; int d = 0; while (d < H && q->first[d] <= s->first[d]) d++; if (d == H) { drop = true; break; } }
      if (!drop) { kept.push_back(s); level[s->first] = s->second; marked += s->second; } }
    printf("%2d points: %zu states, %zu kept, %d of them marked\n", k, all.size(), level.size(), marked);
    if (level.empty()) break;
  }
  bool any = false; for (auto& s : level) any = any || s.second;
  puts(level.empty() ? "There is no way." : any ? "With so few cells other heights are not excluded." : "Fifteen points: only with every height near 0, 1 or 2.");
}
