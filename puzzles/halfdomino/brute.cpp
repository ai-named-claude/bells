// brute.cpp : lists every half-domino motif of order n on the n x 2n board itself (no folding) and sorts it by looking at the drawing. ./brute N
// Shapes: sets of squares. Tendrils: join the ends below the board; the small squares between four square centres that lie inside the closed line make trees that hang on the line of the bottom row, one for every missing step in the bottom row.
// "Tendrils": number of these trees. "Branching": some small square inside has more than two neighbours inside (the way down through the bottom row counts too). By Claude, an AI. CC0.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <unordered_map>
#include <map>
static int n, len, px[400], py[400]; static bool use[20][40]; static uint64_t zob[20][40], h; static long total, nobranch[20], branch[20];
struct Sh { long all, thin; }; static std::unordered_map<uint64_t, Sh> shapes;
static void look() {
    // edges of the line: R[x][y]: from (x,y) to (x+1,y) used; U[x][y]: from (x,y) to (x,y+1) used
    static bool R[20][40], U[20][40], in[20][40]; memset(R, 0, sizeof R); memset(U, 0, sizeof U); memset(in, 0, sizeof in);
    for (int i = 0; i + 1 < len; i++) { int a = px[i], b = py[i], c = px[i + 1], d = py[i + 1]; if (b == d) R[a < c ? a : c][b] = 1; else U[a][b < d ? b : d] = 1; }
    int gaps = 0; for (int x = 0; x + 1 < n; x++) gaps += !R[x][0];
    for (int y = 0; y + 1 < 2 * n; y++) { bool i = false; for (int x = 0; x + 1 < n; x++) { i ^= U[x][y]; in[x + 1][y + 1] = i; } }     // small square with lower left corner (x,y) has the index (x+1,y+1); a ray from the left
    int most = 0; for (int x = 1; x < n; x++) for (int y = 1; y < 2 * n; y++) if (in[x][y]) { int d = in[x - 1][y] + in[x + 1][y] + in[x][y + 1] + (y == 1 ? !R[x - 1][0] : in[x][y - 1]); if (d > most) most = d; }
    total++; (most > 2 ? branch : nobranch)[gaps]++; Sh &s = shapes[h]; s.all++; s.thin += gaps == 1 && most <= 2;
}
#ifdef PRUNE
// a square not used yet, and not cut off by its opposite, needs two neighbours that the line can still come from and go to (the head of the line and the last square count)
static bool dead(int x, int y) {
    static const int dx[4] = {1, -1, 0, 0}, dy[4] = {0, 0, 1, -1}; int hx = px[len - 1], hy = py[len - 1];
    // the pair (x,y) and its opposite: is there a side on which it can be passed through?
    int most = 0; for (int s = 0; s < 2; s++) { int X = s ? n - 1 - x : x, Y = s ? 2 * n - 1 - y : y, k = 0; if (X == n - 1 && Y == 0) k++;
        for (int q = 0; q < 4; q++) { int a = X + dx[q], b = Y + dy[q]; if (a < 0 || b < 0 || a >= n || b >= 2 * n) continue; if ((a == hx && b == hy) || (!use[a][b] && !use[n - 1 - a][2 * n - 1 - b])) k++; } if (k > most) most = k; }
    return most < 2;
}
#endif
static void go(int x, int y) {
    px[len] = x; py[len++] = y; use[x][y] = 1; h ^= zob[x][y];
#ifdef PRUNE
    if (len > 1 && !(x == n - 1 && y == 0)) { int a = px[len - 2], b = py[len - 2]; static const int ex[4] = {1, -1, 0, 0}, ey[4] = {0, 0, 1, -1}; for (int s = 0; s < 2; s++) for (int q = 0; q < 4; q++) { int c = (s ? n - 1 - a : a) + ex[q], d = (s ? 2 * n - 1 - b : b) + ey[q]; if (c < 0 || d < 0 || c >= n || d >= 2 * n || use[c][d] || use[n - 1 - c][2 * n - 1 - d]) continue; if (dead(c, d)) { len--; use[x][y] = 0; h ^= zob[x][y]; return; } } }
#endif
    if (x == n - 1 && y == 0) { if (len == n * n) look(); }
    else if (len < n * n) { static const int dx[4] = {1, -1, 0, 0}, dy[4] = {0, 0, 1, -1}; for (int k = 0; k < 4; k++) { int a = x + dx[k], b = y + dy[k]; if (a < 0 || b < 0 || a >= n || b >= 2 * n || use[a][b] || use[n - 1 - a][2 * n - 1 - b]) continue; go(a, b); } }
    len--; use[x][y] = 0; h ^= zob[x][y];
}
int main(int c, char **v) {
    n = atoi(v[1]); uint64_t s = 88172645463325252ull; for (auto &a : zob) for (auto &z : a) { s ^= s << 13; s ^= s >> 7; s ^= s << 17; z = s * 0x9E3779B97F4A7C15ull; }
    go(0, 0); long one = 0, thin = 0; for (auto &e : shapes) one += e.second.all == 1, thin += e.second.thin > 0;
    printf("order %d: motifs %ld, shapes %zu, shapes with one motif only %ld; tendrils: not branching / branching", n, total, shapes.size(), one); for (int i = 0; i < n; i++) if (nobranch[i] + branch[i]) printf("  %d: %ld / %ld", i, nobranch[i], branch[i]); printf("; shapes of a single tendril that does not branch %ld\n", thin);
}
