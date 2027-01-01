// repeat M THREADS : stranded cellular automata (Holden and Holden, Bridges 2016, pages 127 to 134) on a ring of M cells.
// For EVERY turning rule, EVERY crossing rule and EVERY starting row: the longest repeat, that is the least number of rows after which the same row comes again.
// A cell: 0 empty, 1 left strand upright, 2 right upright, 3 both upright, 4 left strand slanted, 5 right slanted, 6 both slanted with / on top, 7 both slanted with \ on top.
// Rule bits as in the figures 4 and 5 of the paper: bit 3a+b, a for the cell below on the left, b for the one on the right;
//   turning: the strand that comes from there is slanted 2, absent 1, upright 0; output 1 = slanted.   crossing: on top 2, no crossing 1, below 0; output 1 = / on top.
// The rows are staggered, so a repeat is always an even number of rows: one step here is two rows.
#include <algorithm>
#include <array>
#include <atomic>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <mutex>
#include <set>
#include <thread>
#include <vector>
using namespace std; typedef uint32_t u;
struct Best { u len = 0; int t = 0, c = 0; u row = 0; };
static const int TURN_R[8] = {1, 1, 0, 0, 2, 1, 2, 2}, TURN_L[8] = {1, 0, 1, 0, 1, 2, 2, 2};       // what a cell sends up to the right, up to the left
static const int TOP_R[8] = {1, 1, 1, 1, 1, 1, 2, 0}, TOP_L[8] = {1, 1, 1, 1, 1, 1, 0, 2};
static int cellof(int p, int q, int t, int c) { int a = TURN_R[p], b = TURN_L[q]; bool L = a != 1, R = b != 1; if (!L && !R) return 0; bool s = t >> (3 * a + b) & 1;
  if (L && R) return !s ? 3 : (c >> (3 * TOP_R[p] + TOP_L[q]) & 1) ? 6 : 7; return L ? (s ? 4 : 1) : (s ? 5 : 2); }
static pair<int,int> mirror(int t, int c) { int x = 0, y = 0; for (int a = 0; a < 3; a++) for (int b = 0; b < 3; b++) { if (t >> (3*a+b) & 1) x |= 1 << (3*b+a); if (!(c >> (3*a+b) & 1)) y |= 1 << (3*b+a); } return {x, y}; }
static pair<int,int> under(int t, int c) { int y = 0; for (int a = 0; a < 3; a++) for (int b = 0; b < 3; b++) if (!(c >> (3*a+b) & 1)) y |= 1 << (3*(2-a) + 2-b); return {t, y}; }
static int strands(u r, int m) { int n = 0; for (int i = 0; i < m; i++) { int s = r >> 3*i & 7; n += s == 0 ? 0 : (s == 3 || s > 5) ? 2 : 1; } return n; }
static bool slanted(u r, int m) { for (int i = 0; i < m; i++) { int s = r >> 3*i & 7; if (s == 1 || s == 2 || s == 3) return false; } return true; }
int main(int n, char**v) { int m = atoi(v[1]), T = atoi(v[2]); u N = 1u << 3*m; vector<pair<int,int>> rules;
  for (int t = 0; t < 512; t++) if (!(t >> 4 & 1)) for (int c = 0; c < 512; c++) { auto p = make_pair(t, c), q = mirror(t, c), r = under(t, c), s = mirror(r.first, r.second); q.first &= ~16; s.first &= ~16; if (p <= q && p <= r && p <= s) rules.push_back(p); }
  // the largest repeat by number of strands; and of those whose strands are all slanted in every row of the repeat; and the sum of something to compare programs
  vector<Best> all(2*m + 1), sl(2*m + 1); mutex mu; atomic<size_t> nx{0}; vector<thread> th; vector<unsigned char> cnt(N), isl(N); for (u r = 0; r < N; r++) { cnt[r] = strands(r, m); isl[r] = slanted(r, m); }
  vector<u> perT(512, 0); unsigned long long cycles = 0;
  for (int k = 0; k < T; k++) th.emplace_back([&] { vector<u> seen(N); vector<Best> A(2*m + 1), S(2*m + 1); vector<u> pt(512, 0); unsigned long long cy = 0;
    // half step by pieces: three cells of the old row give two new ones
    vector<unsigned char> two(512); for (size_t i; (i = nx++) < rules.size();) { auto [t, c] = rules[i]; unsigned char cell[64]; for (int p = 0; p < 8; p++) for (int q = 0; q < 8; q++) cell[p | q << 3] = cellof(p, q, t, c);
      for (int w = 0; w < 512; w++) two[w] = cell[w & 63] | cell[w >> 3] << 3;
      auto half = [&](u r, int turn) { // turn 0: new cell j has old j on its left, old j+1 on its right; turn 1: old j-1 and j
        uint64_t x = turn ? ((uint64_t)r << 3 | r >> 3*(m-1)) : ((uint64_t)r | (uint64_t)(r & 7) << 3*m); u o = 0; int j = 0; for (; j + 1 < m; j += 2) o |= (u)two[x >> 3*j & 511] << 3*j; if (j < m) o |= (u)cell[x >> 3*j & 63] << 3*j; return o; };
      fill(seen.begin(), seen.end(), 0u); u stamp = 0;
      for (u r0 = 0; r0 < N; r0++) if (!seen[r0]) { u from = stamp + 1, r = r0; while (!seen[r]) { seen[r] = ++stamp; r = half(half(r, 0), 1); }
          if (seen[r] >= from) { u len = 2 * (stamp - seen[r] + 1); cy++; int s = cnt[r]; if (len > A[s].len) A[s] = {len, t, c, r}; pt[t] = max(pt[t], len);
            if (len > S[s].len && isl[r]) { bool ok = true; u x = r; do { ok = isl[x] && isl[half(x, 0)]; x = half(half(x, 0), 1); } while (ok && x != r); if (ok) S[s] = {len, t, c, r}; } } } }
    lock_guard<mutex> g(mu); cycles += cy; for (int s = 0; s <= 2*m; s++) { if (A[s].len > all[s].len) all[s] = A[s]; if (S[s].len > sl[s].len) sl[s] = S[s]; } for (int t = 0; t < 512; t++) perT[t] = max(perT[t], pt[t]); });
  for (auto&x : th) x.join();
  auto show = [&](const char*w, vector<Best>&B) { u b = 0; for (auto&x : B) b = max(b, x.len); printf("m %d %s: longest repeat %u rows\n", m, w, b); for (int s = 0; s <= 2*m; s++) { printf("  %2d strands: %6u  turning %3d crossing %3d start ", s, B[s].len, B[s].t, B[s].c); for (int i = 0; i < m; i++) printf("%d", B[s].row >> 3*i & 7); puts(B[s].len == b ? "  *" : ""); } };
  printf("%zu rule pairs up to mirror and over/under, %llu cycles\n", rules.size(), cycles); show("any", all); show("all slanted", sl); }
