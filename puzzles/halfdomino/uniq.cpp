// uniq.cpp : ./uniq N [PART OF] : all half-domino walks of order N by a plain search, sorted by outline; prints the outlines that have one walk only, one of each mirror pair, as steps R L U D. The same as unique.js, but it turns back as soon as a pair of free squares has fewer than two ways in (seconds for order 7).
// PART OF: only the walks whose steps 1 to 9 have a number that leaves PART when divided by OF; then every outline is printed with its number of walks, for uniq_join.py. By Claude, an AI. CC0.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <string>
#include <map>
static int n; static bool use_[8][16]; static uint64_t col; static char way[80]; static long all, part, of = 1, seen; struct O { long k; std::string w; }; static std::map<uint64_t, O> S;
static void put(int x, int y, bool v) { use_[x][y] = use_[n - 1 - x][2 * n - 1 - y] = v; if (y >= n) { uint64_t b = 1ull << ((2 * n - 1 - y) * n + n - 1 - x); if (v) col |= b; else col &= ~b; } }
static bool in(int a, int b) { return a >= 0 && b >= 0 && a < n && b < 2 * n; }
static bool dead(int x, int y, int hx, int hy) {                                 // (x, y) was left for (hx, hy): has a free square beside (x, y) now fewer than two ways in? A way in is a free square, the walker, or the twin
    static const int dx[] = {1, -1, 0, 0}, dy[] = {0, 0, 1, -1};
    for (int d = 0; d < 4; d++) { int a = x + dx[d], b = y + dy[d], k = 0; if (!in(a, b) || use_[a][b] || (a == n - 1 && !b) || (!a && b == 2 * n - 1)) continue;
        for (int e = 0; e < 4; e++) { int p = a + dx[e], q = b + dy[e]; if (in(p, q) && (!use_[p][q] || (p == hx && q == hy) || (p == n - 1 - hx && q == 2 * n - 1 - hy))) k++; }
        if (k < 2) return true; }
    return false; }
static void step(int x, int y, int k) {
    if (k == 10 && seen++ % of != part) return;
    if (x == n - 1 && !y) { if (k == n * n) { all++; way[k - 1] = 0; O &o = S[col]; if (!o.k++) o.w = way; } return; }
    static const int dx[] = {1, -1, 0, 0}, dy[] = {0, 0, 1, -1};
    for (int d = 0; d < 4; d++) { int a = x + dx[d], b = y + dy[d]; if (a < 0 || b < 0 || a >= n || b >= 2 * n || use_[a][b]) continue; put(a, b, true); way[k - 1] = "RLUD"[d]; if (!dead(x, y, a, b)) step(a, b, k + 1); put(a, b, false); } }
static uint64_t mirror(uint64_t c) { uint64_t r = 0; for (int y = 0; y < n; y++) for (int x = 0; x < n; x++) if (c >> (y * n + x) & 1) r |= 1ull << (y * n + n - 1 - x); return r; }
int main(int c, char **v) { n = c > 1 ? atoi(v[1]) : 6; if (c > 3) part = atol(v[2]), of = atol(v[3]); if (n < 2 || n > 8) return 1; put(0, 0, true); step(0, 0, 1); if (of > 1) { printf("walks %ld\n", all); for (auto &[k, o] : S) printf("%llu %llu %ld %s\n", (unsigned long long)k, (unsigned long long)mirror(k), o.k, o.w.c_str()); return 0; } long one = 0; std::string out; for (auto &[k, o] : S) if (o.k == 1) { one++; if (k <= mirror(k)) out += o.w + "\n"; }
    printf("order %d walks %ld outlines %zu with one walk only %ld\n%s", n, all, S.size(), one, out.c_str()); }
