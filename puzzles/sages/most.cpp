// most.cpp: how many seatings on a circle are no problem for a rule drawn by chance?
// ./most S n THREE SEED RULES
//   S sages on a circle, n symbols. THREE=1: the symbol depends on left, own and right name.
//   THREE=0: only on left and own name. THREE=2: the rule of the paper, one symbol for each pair (n is ignored).
// For each rule all (S-1)! seatings are gone through. Printed:
//   outsider: share of seatings whose bag no other seating has
//   all sure: share of seatings in which every sage can tell the seating from the own view and the bag
//   one sage: share of (seating, sage) in which that sage can
// Two bags are compared by their full content, not by a hash: the counts are packed into 128 bits.
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <random>
#include <vector>
#include <array>
#include <numeric>
#include <cassert>
typedef unsigned __int128 Bag;
struct Item { Bag bag; uint32_t view; uint32_t seat; };
int main(int argc, char** argv) {
  assert(argc == 6);
  int S = atoi(argv[1]), n = atoi(argv[2]), three = atoi(argv[3]), rules = atoi(argv[5]);
  std::mt19937_64 rng(strtoull(argv[4], 0, 10));
  assert(S >= 4 && S <= 11 && n >= 1);
  if (three == 2) n = S * (S - 1) / 2;
  uint64_t F = 1; for (int i = 2; i < S; i++) F *= i;
  std::vector<Item> items(F * S);
  std::vector<char> bad(F);
  double sumOut = 0, sumAll = 0, sumOne = 0;
  for (int r = 0; r < rules; r++) {
    std::vector<int> f(S * S * S);
    std::vector<int> two(S * S);
    for (int a = 0; a < S * S; a++) two[a] = rng() % n;
    if (three == 2) { int c = 0; for (int a = 0; a < S; a++) for (int b = a + 1; b < S; b++) two[a * S + b] = two[b * S + a] = c++; }
    for (int l = 0; l < S; l++) for (int x = 0; x < S; x++) for (int y = 0; y < S; y++)
      f[(l * S + x) * S + y] = three == 1 ? int(rng() % n) : two[l * S + x];
    std::vector<int> p(S); std::iota(p.begin(), p.end(), 0);
    uint64_t m = 0;
    do { // name 0 stays on seat 0
      std::array<uint8_t, 12> s{};
      for (int i = 0; i < S; i++) s[i] = f[(p[(i + S - 1) % S] * S + p[i]) * S + p[(i + 1) % S]] + 1;
      std::sort(s.begin(), s.begin() + S);
      Bag b = 0; for (int i = 0; i < S; i++) b = (b << 8) | s[i];
      for (int i = 0; i < S; i++)
        items[m * S + i] = {b, uint32_t((p[(i + S - 1) % S] * S + p[i]) * S + p[(i + 1) % S]), uint32_t(m)};
      m++;
    } while (std::next_permutation(p.begin() + 1, p.end()));
    assert(m == F);
    std::sort(items.begin(), items.end(), [](const Item& a, const Item& b) { return a.bag != b.bag ? a.bag < b.bag : a.view != b.view ? a.view < b.view : a.seat < b.seat; });
    std::fill(bad.begin(), bad.end(), 0);
    uint64_t out = 0, one = 0, all = 0;
    for (size_t i = 0; i < items.size();) {
      size_t j = i; while (j < items.size() && items[j].bag == items[i].bag) j++;
      if (j - i == (size_t)S) out++;
      for (size_t a = i; a < j;) {
        size_t b = a; while (b < j && items[b].view == items[a].view) b++;
        if (b - a == 1) one++; else for (size_t c = a; c < b; c++) bad[items[c].seat] = 1;
        a = b;
      }
      i = j;
    }
    for (char c : bad) all += !c;
    sumOut += double(out) / F; sumAll += double(all) / F; sumOne += double(one) / (F * S);
  }
  printf("S %d n %d kind %d rules %d outsider %.5f all sure %.5f one sage %.5f\n", S, n, three, rules, sumOut / rules, sumAll / rules, sumOne / rules);
}
