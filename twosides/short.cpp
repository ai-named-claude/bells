// The shortest closed thread, found blindly: breadth first over (hole, side, set of stitches sewn). For all pairs of patterns on a loop.
//   g++ -O2 -o short short.cpp && ./short n m maxcells part parts     prints: front back length (0 = no thread)
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
using namespace std; typedef unsigned U;
int main(int c, char **a) {
  int n = atoi(a[1]), m = atoi(a[2]), most = atoi(a[3]), part = atoi(a[4]), parts = atoi(a[5]), N = n*m, H = n*(m+1); vector<unsigned char> seen; vector<unsigned long long> now, nxt;
  for (long F = 0; F < 1l << N; F++) for (long B = 0; B < 1l << N; B++) {
    int cells = __builtin_popcountl(F)+__builtin_popcountl(B); if (!cells || cells > most || (F*(1l << N)+B) % parts != part) continue;
    struct E { int k, v; }; vector<E> at[200]; int k = 0, u0 = 0;
    for (int s = 0; s < 2; s++) for (int y = 0; y < m; y++) for (int x = 0; x < n; x++) if ((s ? B : F) >> (x+n*y) & 1) for (int d = 0; d < 2; d++, k++) { int u = x+n*(y+d), v = (x+1)%n+n*(y+1-d); at[2*u+s].push_back({k, v}); at[2*v+s].push_back({k, u}); if (!k) u0 = 2*u+s; }
    unsigned long long full = (1ull << k)-1, states = (1ull << k)*2*H; seen.assign(states/8+1, 0); now.assign(1, u0); int len = 0; bool found = false;     // state = set*2H + (hole, side of the next stitch); the closed thread sews stitch 0, begin there
    while (!now.empty() && !found) { len++; nxt.clear(); for (auto w : now) { int h = w % (2*H); unsigned long long D = w/(2*H); for (auto &e : at[h]) { unsigned long long z = (D | 1ull << e.k)*2*H+(2*e.v+(1-(h&1))); if (seen[z >> 3] >> (z & 7) & 1) continue; seen[z >> 3] |= 1 << (z & 7); if (z == full*2*H+u0) { found = true; break; } nxt.push_back(z); } if (found) break; } now.swap(nxt); }
    printf("%ld %ld %d\n", F, B, found ? len : 0);
  }
}
