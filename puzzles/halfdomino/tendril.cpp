// tendril.cpp : counts the half-domino motifs whose tendrils do not branch, by the number of tendrils, with a transfer matrix on the folded board. ./tendril N1 N2 [ONE]   (ONE=1: only single tendrils)
// As count.cpp, but every line also knows on which half of the board it lies (colour 0: the motif itself; 1: a piece of it that lies in the upper half and is seen turned round), and every small square between four square
// centres knows whether it lies inside the closed line, and of which colour, and whether it already has two neighbours inside. A third neighbour is forbidden. By Claude, an AI. CC0.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <unordered_map>
#include <vector>
#include <string>
#include <algorithm>
typedef unsigned __int128 u;
struct K { uint8_t p[18], f[18]; uint8_t g; bool operator==(const K &o) const { return !memcmp(this, &o, sizeof(K)); } };   // p[0..n]: lines (0 none, else 1 + colour*2 + (0 opens, 1 closes)); f[1..n-1]: small squares: 0 outside, 1/2 inside colour 0 with room / full, 3/4 colour 1; g: missing steps in the bottom row
struct H { size_t operator()(const K &k) const { uint64_t h = 1469598103934665603ull; const uint8_t *b = (const uint8_t *)&k; for (size_t i = 0; i < sizeof(K); i++) h = (h ^ b[i]) * 1099511628211ull; return h ^ h >> 29; } };
typedef std::unordered_map<K, u, H> M;
static int n, one;
static inline bool opens(int v) { return v & 1; }
static int mate(const K &s, int i) { int d = opens(s.p[i]) ? 1 : -1, k = 0; for (int j = i;; j += d) { if (s.p[j]) k += opens(s.p[j]) ? 1 : -1; if (!k) return j; } }
static std::string str(u x) { std::string r; do r += char('0' + int(x % 10)); while (x /= 10); std::reverse(r.begin(), r.end()); return r; }
static inline int inside(const K &s, int upto) { int a = 0, b = 0; for (int i = 0; i <= upto; i++) if (s.p[i]) (s.p[i] > 2 ? b : a) ^= 1; return a ? (b ? 9 : 1) : (b ? 3 : 0); }
// square x (from 0) of row y is done, its line up stands at place x: settle the small square between columns x and x+1 above this row. false: forbidden.
// While a row is worked on, the newest small square is kept as colour (1 or 3) + 8 * (neighbour below) + 16 * (number of neighbours so far); after that as 1/2 or 3/4 (with room / full), in the top row as colour + 8 * (neighbour below)
static bool face(K &s, int x, int y, bool right) {
    if (x + 1 >= n) return true;
    int in = inside(s, x), old = s.f[x + 1], deg = 0, low = 0; if (in == 9) return false;
    if (y == 0) { if (!right) { if (++s.g > (one ? 1 : 200)) return false; if (in != 1) return false; low = 1; } }
    else if (in && old && (old + 1) / 2 == (in + 1) / 2) { if (old % 2 == 0) return false; low = 1; }
    deg = low; if (in && x > 0 && !s.p[x] && (s.f[x] & 7) == in) { deg++; s.f[x] += 16; }          // the one to the left is inside too, and nothing is between them
    s.f[x + 1] = in ? in + 8 * low + 16 * deg : 0; return true;
}
int main(int c, char **v) {
    one = c > 3 ? atoi(v[3]) : 0;
    for (n = atoi(v[1]); n <= atoi(v[c > 2 ? 2 : 1]); n++) {
        K z; memset(&z, 0, sizeof z); z.p[1] = 1; z.p[n] = 2; M a; a[z] = 1; size_t top = 0;
        for (int y = 0; y < n; y++) {
            for (int x = 0; x < n; x++) {
                M b; b.reserve(a.size() * 2);
                for (auto &e : a) {
                    const K &s = e.first; int l = s.p[x], d = s.p[x + 1];
                    auto add = [&](K t) {
                        // small squares: f[i] with i <= x are new ones (level y), i > x old ones (level y-1). While a row is worked on, the newest one keeps its number of neighbours in the high bits
                        bool right = x + 1 < n && t.p[x + 1]; if (x + 1 < n && !face(t, x, y, right)) return;
                        if (x > 0) {      // the one to the left is finished now as far as this row goes
                            int q = t.f[x]; if (q) { int deg = q >> 4, col = q & 7; if (deg > 2) return; t.f[x] = y == n - 1 ? (q & 15) : deg == 2 ? col + 1 : col; }
                        }
                        b[t] += e.second; };
                    K t = s; t.p[x] = t.p[x + 1] = 0;
                    if (!l && !d) { if (x + 1 < n) for (int col = 0; col < (y ? 2 : 1); col++) { K q = t; q.p[x] = 1 + 2 * col; q.p[x + 1] = 2 + 2 * col; add(q); } }
                    else if (!l || !d) { int w = l + d; K q = t; q.p[x] = w; add(q); if (x + 1 < n) { q = t; q.p[x + 1] = w; add(q); } }
                    else if ((l > 2) != (d > 2)) continue;
                    else if (!opens(l) && opens(d)) add(t);
                    else if (opens(l) == opens(d)) { int m = opens(l) ? mate(s, x + 1) : mate(s, x); K q = t; q.p[m] = l; add(q); }
                    else if (x == n - 1 && y == n - 1) { bool none = true; for (int i = 0; i <= n; i++) none &= !t.p[i]; if (none) add(t); }       // the line closes in the last square: a motif that stays in the plain square
                }
                a.swap(b); top = std::max(top, a.size());
            }
            M b; for (auto &e : a) if (!e.first.p[n]) { K t = e.first; if (y + 1 < n) { memmove(t.p + 1, t.p, n); t.p[0] = 0; } else { memmove(t.p + 1, t.p, n); t.p[0] = 0; } b[t] += e.second; }
            a.swap(b);
        }
        std::vector<u> by(n + 1, 0); 
        for (auto &e : a) {
            const K &s = e.first; bool ok = true; int k = 0;      // lines up from the top row at places 1..n; f: level n-1 (between the last two rows)?  see below
            for (int i = 1; i <= n; i++) { int p = s.p[i], q = s.p[n + 1 - i]; if (!p != !q || (p && (p > 2) == (q > 2))) ok = false; k += !!p; }
            if (!ok) continue;
            if (k) { int i = 1; while (!s.p[i]) i++; int p = i, m = 0; do { p = mate(s, p); p = n + 1 - p; m += 2; } while (p != i); if (m != k) continue; }
            // the small squares on the glued edge: the one between columns x-1 and x in colour 0 is, seen from the other half, the one between n-x-1 and n-x in colour 1. Its neighbour above is the neighbour below seen from there
            for (int x = 1; x < n && ok; x++) {
                int f = s.f[x], g = s.f[n - x]; if ((f & 7) == 1 ? (g & 7) != 3 : (f & 7) == 3 ? (g & 7) != 1 : g != 0) { ok = false; break; }
                if ((f & 7) == 1) { int d = (f >> 3) + (g >> 3) + (x > 1 && (s.f[x - 1] & 7) == 1 && !s.p[x]) + (x + 1 < n && (s.f[x + 1] & 7) == 1 && !s.p[x + 1]); if (d > 2) ok = false; }
            }
            if (ok) by[s.g] += e.second;
        }
        printf("order %d:", n); for (int i = 0; i <= n; i++) if (by[i]) printf("  %d tendrils: %s", i, str(by[i]).c_str()); printf("  (states %zu)\n", top); fflush(stdout);
    }
}
