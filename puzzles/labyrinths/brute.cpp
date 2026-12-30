// brute.cpp : the same counts as fold.cpp on small boards, without folding and without states: every path is walked square by square and scored from the finished picture.
//   brute path M N r1 c1 r2 c2        brute loop M N   (loops: every way to fill a quarter, unfolded, then followed round)                        By Claude, an AI, 30 December 2026. CC0.
#include <cstdio>
#include <cstdlib>
#include <string>
#include <map>
#include <vector>
using namespace std;
int M, N; int T[20][20]; bool seen[20][20]; map<int, long long> H; int r2, c2;                  // T: bits 1 up, 2 down, 4 left, 8 right; 0 for the two ends
const int DR[4] = {-1, 1, 0, 0}, DC[4] = {0, 0, -1, 1}, OP[4] = {1, 0, 3, 2};
int flipv(int t) { return (t & 12) | (t & 1) << 1 | (t & 2) >> 1; } int fliph(int t) { return (t & 3) | (t & 4) << 1 | (t & 8) >> 1; }
int turn(int t) { return (t & 1) << 3 | (t & 8) >> 2 | (t & 2) << 1 | (t & 4) >> 2; }     // a quarter turn clockwise: up, right, down, left
int ALL = getenv("SCORE") ? atoi(getenv("SCORE")) : 1;       // 1: mirrors, 2: quarter turns, 3: both together
void score() { int s = 0; for (int i = 0; i < M; i++) for (int j = 0; j < N; j++) if (T[i][j]) { s += T[M - 1 - i][j] == flipv(T[i][j]); s += T[i][N - 1 - j] == fliph(T[i][j]); } if (ALL != 1) { int u = 0; if (M == N) for (int i = 0; i < M; i++) for (int j = 0; j < N; j++) { int t = T[i][j]; bool ok = t; for (int k = 0, x = i, y = j; ok && k < 3; k++) { int p = y, q = N - 1 - x; x = p; y = q; t = turn(t); ok = T[x][y] == t; } u += ok; } s = ALL == 2 ? u : s + u; } H[s]++; }
bool alive(int r, int c, int left) {                            // can all empty squares still be reached from here?
  static int st[400]; bool v[20][20] = {}; int n = 0, k = 0; st[n++] = r * 20 + c; v[r][c] = true; while (n) { int q = st[--n], a = q / 20, b = q % 20; for (int d = 0; d < 4; d++) { int x = a + DR[d], y = b + DC[d]; if (x < 0 || y < 0 || x >= M || y >= N || v[x][y] || seen[x][y]) continue; v[x][y] = true; k++; st[n++] = x * 20 + y; } } return k == left; }
void walk(int r, int c, int from, int left) {                   // we stand on (r,c), came in from side `from`
  if (r == r2 && c == c2) { if (left == 0 && from == 0) { T[r][c] = 0; score(); } return; } if (!alive(r, c, left)) return;
  for (int d = 0; d < 4; d++) { int x = r + DR[d], y = c + DC[d]; if (d == from || x < 0 || y < 0 || x >= M || y >= N || seen[x][y]) continue; T[r][c] = 1 << from | 1 << d; seen[x][y] = true; walk(x, y, OP[d], left - 1); seen[x][y] = false; }
}
void quarter(int t) {                                           // loops
  int h = M / 2, w = N / 2; if (t == h * w) { vector<vector<int>> A(M, vector<int>(N)); int bends = 0; for (int i = 0; i < h; i++) for (int j = 0; j < w; j++) { int q = T[i][j]; A[i][j] = q; A[M - 1 - i][j] = flipv(q); A[i][N - 1 - j] = fliph(q); A[M - 1 - i][N - 1 - j] = fliph(flipv(q)); }
      for (auto &x : A) for (int q : x) bends += q != 3 && q != 12; int r = 0, c = 0, d = 1, n = 0; do { r += DR[d]; c += DC[d]; n++; int in = OP[d]; if (!(A[r][c] >> in & 1)) { puts("broken"); exit(1); } for (int e = 0; e < 4; e++) if (e != in && A[r][c] >> e & 1) { d = e; break; } } while (r || c); if (n == M * N) H[bends]++; return; }
  int i = t / w, j = t % w; for (int q = 3; q < 13; q++) { if (__builtin_popcount(q) != 2) continue; if ((q & 1) != (i ? T[i - 1][j] >> 1 & 1 : 0) || (q >> 2 & 1) != (j ? T[i][j - 1] >> 3 & 1 : 0)) continue; T[i][j] = q; quarter(t + 1); }
}
int main(int c, char **a) { M = atoi(a[2]); N = atoi(a[3]); if (string(a[1]) == "loop") { quarter(0); long long s = 0; for (auto &x : H) { printf("bends %d: %lld\n", x.first, x.second); s += x.second; } printf("together %lld\n", s); return 0; }
  int r = atoi(a[4]) - 1, s = atoi(a[5]) - 1; r2 = atoi(a[6]) - 1; c2 = atoi(a[7]) - 1; seen[r][s] = true; T[r][s] = 0; if (r) { seen[r - 1][s] = true; walk(r - 1, s, 1, M * N - 2); } for (auto i = H.rbegin(); i != H.rend(); ++i) printf("score %d: %lld\n", i->first, i->second); }
