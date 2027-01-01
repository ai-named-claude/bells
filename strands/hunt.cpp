// hunt M THREADS SECONDS [SEED] : looks for long repeats on a ring of M cells (up to 20) by changing one or two things at a time and keeping what is not shorter. No proof that there is nothing longer.
// Cells and rules are numbered as in repeat.cpp. Needs a compiler with __uint128 (gcc, clang).
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <mutex>
#include <random>
#include <thread>
#include <vector>
using namespace std; typedef uint64_t u;
static const int TR[8] = {1,1,0,0,2,1,2,2}, TL[8] = {1,0,1,0,1,2,2,2}, OR_[8] = {1,1,1,1,1,1,2,0}, OL[8] = {1,1,1,1,1,1,0,2};
static int cell(int p, int q, int t, int c) { int a = TR[p], b = TL[q]; bool L = a != 1, R = b != 1; if (!L && !R) return 0; bool s = t >> (3*a+b) & 1; if (L && R) return !s ? 3 : (c >> (3*OR_[p]+OL[q]) & 1) ? 6 : 7; return L ? (s ? 4 : 1) : (s ? 5 : 2); }
struct Rule { int m; vector<unsigned char> four; unsigned char two[64];
  void set(int t, int c) { for (int w = 0; w < 64; w++) two[w] = cell(w & 7, w >> 3, t, c); four.resize(1 << 15); for (int w = 0; w < 1 << 15; w++) { int o = 0; for (int i = 0; i < 2; i++) o |= two[w >> 3*i & 63] << 3*i; four[w] = o; } }
  u half(u r, int turn) const { unsigned __int128 x = turn ? ((unsigned __int128)r << 3 | r >> 3*(m-1)) : ((unsigned __int128)r | (unsigned __int128)(r & 7) << 3*m); u o = 0; int j = 0; for (; j + 1 < m; j += 2) o |= (u)four[(unsigned)(x >> 3*j) & 511] << 3*j; if (j < m) o |= (u)two[(unsigned)(x >> 3*j) & 63] << 3*j; return o; }
  u step(u r) const { return half(half(r, 0), 1); } };
static u cycle(const Rule&R, u r, u cap) { u p = 1, l = 1, s = r, q = R.step(r); while (s != q) { if (p == l) { s = q; p *= 2; l = 0; if (p > cap) return 0; } q = R.step(q); l++; } return 2*l; }
int main(int n, char**v) { int m = atoi(v[1]), T = atoi(v[2]); double sec = atof(v[3]); int seed = n > 4 ? atoi(v[4]) : 1; mutex mu; u top = 0; int hits = 0, bt = 0, bc = 0; u br = 0, all = 0; auto t0 = chrono::steady_clock::now(); vector<thread> th;
  for (int k = 0; k < T; k++) th.emplace_back([&, k] { mt19937_64 g(seed * 1000 + k); Rule R; R.m = m; u full = (1ull << 3*m) - 1; int t = g() & 511, c = g() & 511; u r = g() & full; R.set(t, c); u len = cycle(R, r, 1ull << 32), still = 0, mine = 0; 
    while (chrono::duration<double>(chrono::steady_clock::now() - t0).count() < sec) { int t2 = t, c2 = c; u r2 = r; for (int i = 1 + (g() & 1); i--;) { int w = g() % 3; if (w == 0) { int b = g() % 8; t2 ^= 1 << (b < 4 ? b : b + 1); } else if (w == 1) c2 ^= 1 << g() % 9; else { int i2 = g() % m; r2 = (r2 & ~(7ull << 3*i2)) | (u)(g() & 7) << 3*i2; } }
      if (t2 != t || c2 != c) R.set(t2, c2); u l = cycle(R, r2, 1ull << 32); mine++;
      if (l >= len) { if (l > len) still = 0; t = t2; c = c2; r = r2; len = l; lock_guard<mutex> q(mu); if (l > top) { top = l; hits = 1; bt = t & ~16; bc = c; br = r; } else if (l == top && still == 0) hits++; }
      else { if (++still > 400) { t = g() & 511; c = g() & 511; r = g() & full; R.set(t, c); len = cycle(R, r, 1ull << 32); still = 0; } else if (t2 != t || c2 != c) R.set(t, c); } }
    lock_guard<mutex> q(mu); all += mine; });
  for (auto&x : th) x.join(); printf("m %2d longest found %llu (reached %d times, %llu tries) turning %d crossing %d row ", m, (unsigned long long)top, hits, (unsigned long long)all, bt, bc); for (int i = 0; i < m; i++) printf("%d", (int)(br >> 3*i & 7)); puts(""); }
