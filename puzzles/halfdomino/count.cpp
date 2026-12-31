// count.cpp : counts the half-domino motifs of order n by a transfer matrix. ./count N1 N2
// A motif uses exactly one of any two squares opposite each other through the centre of the n x 2n board. Folded together by the half turn, the board becomes an n x n square whose top edge is glued to itself back to front:
// the square in column x of the top row is a neighbour of the one in column n+1-x. A motif is then a path from the lower left to the lower right square through every square; it ends in the right one of the two
// lower right squares exactly if it goes over the glued edge an even number of times. The two ends are joined below the board, so all we need is one closed line.
// State: which lines cross the border between done and not done squares, 2 bits each (0 none, 1 opens, 2 closes). By Claude, an AI. CC0.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <unordered_map>
#include <vector>
#include <string>
#include <algorithm>
typedef unsigned __int128 u; typedef uint64_t S;
struct H { size_t operator()(S x) const { x ^= x >> 31; x *= 0x9E3779B97F4A7C15ull; x ^= x >> 29; return x; } };
typedef std::unordered_map<S, u, H> M;
static int n;
static inline int get(S s, int i) { return s >> 2 * i & 3; }
static inline S put(S s, int i, int v) { return (s & ~(S(3) << 2 * i)) | S(v) << 2 * i; }
static int mate(S s, int i) { int d = get(s, i) == 1 ? 1 : -1, k = 0; for (int j = i;; j += d) { int v = get(s, j); if (v == 1) k++; else if (v == 2) k--; if (!k) return j; } }
static std::string str(u x) { std::string r; do r += char('0' + int(x % 10)); while (x /= 10); std::reverse(r.begin(), r.end()); return r; }
int main(int c, char **v) {
    for (n = atoi(v[1]); n <= atoi(v[c > 2 ? 2 : 1]); n++) {
        // places 0..n: place x+1.. are the lines going up from the squares, place of the line to the right moves along
        M a; a[put(put(0, 1, 1), n, 2)] = 1; size_t top = 0;          // before square x the line to the right stands at place x, the lines up at x+1..n; done columns at 0..x-1
        for (int y = 0; y < n; y++) {
            for (int x = 0; x < n; x++) {
                M b; b.reserve(a.size() * 2);
                for (auto &e : a) {
                    S s = e.first; int l = get(s, x), d = get(s, x + 1); S z = put(put(s, x, 0), x + 1, 0);       // l from the left, d from below; afterwards place x is the line up, x+1 the line to the right
                    if (!l && !d) { if (x + 1 < n) b[put(put(z, x, 1), x + 1, 2)] += e.second; }                 // up and right
                    else if (!l || !d) { int w = l + d; b[put(z, x, w)] += e.second; if (x + 1 < n) b[put(z, x + 1, w)] += e.second; }
                    else if (l == 2 && d == 1) b[z] += e.second;
                    else if (l == d) { int m = l == 1 ? mate(s, x + 1) : mate(s, x); b[put(z, m, l)] += e.second; }        // two openings: the mate of the inner one now opens; two closings the other way round
                    // l = 1, d = 2 would close the line: never, the glued edge or the end is still to come (except as below)
                    else if (x == n - 1 && y == n - 1 && !z) b[~S(0)] += e.second;
                }
                a.swap(b); top = std::max(top, a.size());
            }
            M b; for (auto &e : a) if (e.first == ~S(0)) b[e.first] += e.second; else if (!get(e.first, n)) b[e.first << 2] += e.second;      // next row: the lines up move from places 0..n-1 to 1..n
            a.swap(b);
        }
        u even = 0, odd = 0, plain = 0; std::vector<u> by(n + 1, 0);
        for (auto &e : a) {
            if (e.first == ~S(0)) { plain += e.second; even += e.second; by[0] += e.second; continue; }
            S s = e.first; bool ok = true; int k = 0; for (int i = 1; i <= n; i++) { if (!!get(s, i) != !!get(s, n + 1 - i)) ok = false; k += !!get(s, i); }
            if (!ok || !k || (n % 2 && get(s, (n + 1) / 2))) continue;
            int i = 1; while (!get(s, i)) i++; int p = i, m = 0; do { p = mate(s, p); p = n + 1 - p; m += 2; } while (p != i); if (m != k) continue;
            (k / 2 % 2 ? odd : even) += e.second; by[k / 2] += e.second;
        }
        printf("order %d: motifs %s, in the plain square %s; ending at the upper left instead %s; by crossings of the glued edge:", n, str(even).c_str(), str(plain).c_str(), str(odd).c_str());
        for (int i = 0; i <= n; i++) if (by[i]) printf(" %d:%s", i, str(by[i]).c_str()); printf("  (states %zu)\n", top); fflush(stdout);
    }
}
