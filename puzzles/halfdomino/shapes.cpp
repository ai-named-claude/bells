// shapes.cpp : half-domino motifs of order n and their shapes, from one automaton. ./shapes N KIND WHAT [SEED NUMBER]
// KIND 0: all motifs; 1: single tendrils that do not branch; 2: any number of tendrils, none of which branches (what that means: tendril.cpp, brute.cpp).
// WHAT count: motifs and shapes. A shape is the word of n*n colours (0: the square itself is used, 1: the one opposite it), and the automaton that builds the motifs square by square reads this word; made deterministic it counts words, not ways.
// WHAT draw: NUMBER motifs, each equally likely among all; shapedraw: the same with each SHAPE equally likely; list: every shape once, with one motif drawn for it. Written as steps R L U D from the lower left square. By Claude, an AI. CC0.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <unordered_map>
#include <map>
#include <vector>
#include <string>
#include <algorithm>
#include <random>
typedef unsigned __int128 u; typedef std::vector<int> V;
struct K { uint8_t p[18], f[18]; bool operator==(const K &o) const { return !memcmp(this, &o, sizeof(K)); } };
struct H { size_t operator()(const K &k) const { uint64_t h = 1469598103934665603ull; const uint8_t *b = (const uint8_t *)&k; for (size_t i = 0; i < sizeof(K); i++) h = (h ^ b[i]) * 1099511628211ull; return h ^ h >> 29; } };
struct HV { size_t operator()(const V &v) const { uint64_t h = v.size(); for (int x : v) { h = (h ^ (uint64_t)x) * 0x9E3779B97F4A7C15ull; h ^= h >> 29; } return h; } };
static int n, kind;
static std::string str(u x) { std::string r; do r += char('0' + int(x % 10)); while (x /= 10); std::reverse(r.begin(), r.end()); return r; }
static inline bool opens(int v) { return v & 1; }
static int mate(const K &s, int i) { int d = opens(s.p[i]) ? 1 : -1, k = 0; for (int j = i;; j += d) { if (s.p[j]) k += opens(s.p[j]) ? 1 : -1; if (!k) return j; } }
static inline int inside(const K &s, int upto) { int a = 0, b = 0; for (int i = 0; i <= upto; i++) if (s.p[i]) (s.p[i] > 2 ? b : a) ^= 1; return a ? (b ? 9 : 1) : (b ? 3 : 0); }
static bool face(K &s, int x, int y, bool right) {
    if (x + 1 >= n) return true;
    int in = inside(s, x), old = s.f[x + 1], low = 0; if (in == 9) return false;
    if (y == 0) { if (!right) { if (kind == 1 && s.f[0]++) return false; if (in != 1) return false; low = 1; } }
    else if (in && old && (old + 1) / 2 == (in + 1) / 2) { if (old % 2 == 0) return false; low = 1; }
    int deg = low; if (in && x > 0 && !s.p[x] && (s.f[x] & 7) == in) { deg++; s.f[x] += 16; }
    s.f[x + 1] = in ? in + 8 * low + 16 * deg : 0; return true;
}
struct T { K k; int col; };
static void expand(const K &s, int x, int y, std::vector<T> &out) {
    out.clear(); int l = s.p[x], d = s.p[x + 1];
    auto add = [&](K t, int col) {
        if (kind) { bool right = x + 1 < n && t.p[x + 1]; if (!face(t, x, y, right)) return; if (x > 0) { int q = t.f[x]; if (q) { int deg = q >> 4, c = q & 7; if (deg > 2) return; t.f[x] = y == n - 1 ? (q & 15) : deg == 2 ? c + 1 : c; } } }
        if (x == n - 1) { if (t.p[n]) return; memmove(t.p + 1, t.p, n); t.p[0] = 0; if (y == 0 && kind == 1) { if (t.f[0] != 1) return; t.f[0] = 0; } }
        out.push_back({t, col}); };
    K t = s; t.p[x] = t.p[x + 1] = 0; int col = (l | d) > 2 ? 1 : 0;
    if (!l && !d) { if (x + 1 < n) for (int c = 0; c < (y ? 2 : 1); c++) { K q = t; q.p[x] = 1 + 2 * c; q.p[x + 1] = 2 + 2 * c; add(q, c); } }
    else if (!l || !d) { int w = l + d; K q = t; q.p[x] = w; add(q, w > 2); if (x + 1 < n) { q = t; q.p[x + 1] = w; add(q, w > 2); } }
    else if ((l > 2) != (d > 2)) return;
    else if (!opens(l) && opens(d)) add(t, col = l > 2);
    else if (opens(l) == opens(d)) { int m = opens(l) ? mate(s, x + 1) : mate(s, x); K q = t; q.p[m] = l; add(q, l > 2); }
    else if (x == n - 1 && y == n - 1) { bool none = true; for (int i = 0; i <= n; i++) none &= !t.p[i]; if (none) add(t, 0); }
}
static bool ends(const K &s) {
    int k = 0; for (int i = 1; i <= n; i++) { int p = s.p[i], q = s.p[n + 1 - i]; if (!p != !q || (p && (p > 2) == (q > 2))) return false; k += !!p; }
    if (k) { int i = 1; while (!s.p[i]) i++; int p = i, m = 0; do { p = mate(s, p); p = n + 1 - p; m += 2; } while (p != i); if (m != k) return false; }
    if (kind) for (int x = 1; x < n; x++) {
        int f = s.f[x], g = s.f[n - x]; if ((f & 7) == 1 ? (g & 7) != 3 : (f & 7) == 3 ? (g & 7) != 1 : g != 0) return false;
        if ((f & 7) == 1 && (f >> 3) + (g >> 3) + (x > 1 && (s.f[x - 1] & 7) == 1 && !s.p[x]) + (x + 1 < n && (s.f[x + 1] & 7) == 1 && !s.p[x + 1]) > 2) return false;
    }
    return true;
}
struct Arc { int to; uint8_t col, how; };       // how: 1 line goes up, 2 line goes to the right, 4 came from the left, 8 from below
int main(int c, char **v) {
    n = atoi(v[1]); kind = atoi(v[2]); std::string what = v[3]; int N = n * n; std::vector<std::vector<int>> first(N); std::vector<std::vector<Arc>> arcs(N); std::vector<size_t> size(N + 1);
    std::vector<K> now(1); memset(&now[0], 0, sizeof(K)); now[0].p[1] = 1; now[0].p[n] = 2; size[0] = 1; std::vector<T> out;
    for (int i = 0; i < N; i++) {
        std::unordered_map<K, int, H> id; std::vector<K> next; first[i].push_back(0);
        for (auto &s : now) { int x = i % n; expand(s, x, i / n, out); for (auto &t : out) { auto r = id.emplace(t.k, (int)next.size()); if (r.second) next.push_back(t.k);
                int sh = x == n - 1; uint8_t how = (t.k.p[x + sh] ? 1 : 0) | (!sh && t.k.p[x + 1] ? 2 : 0) | (s.p[x] ? 4 : 0) | (s.p[x + 1] ? 8 : 0); arcs[i].push_back({r.first->second, (uint8_t)t.col, how}); } first[i].push_back(arcs[i].size()); }
        now.swap(next); size[i + 1] = now.size();
    }
    std::vector<std::vector<u>> w(N + 1); w[N].resize(size[N]); for (size_t a = 0; a < now.size(); a++) w[N][a] = ends(now[a]);
    for (int i = N - 1; i >= 0; i--) { w[i].assign(size[i], 0); for (size_t a = 0; a < size[i]; a++) for (int j = first[i][a]; j < first[i][a + 1]; j++) w[i][a] += w[i + 1][arcs[i][j].to]; }
    size_t big = 0, live = 0; for (int i = 0; i <= N; i++) { big = std::max(big, size[i]); size_t l = 0; for (auto z : w[i]) l += z > 0; live = std::max(live, l); }
    printf("order %d kind %d: motifs %s (states %zu, alive %zu)\n", n, kind, str(w[0][0]).c_str(), big, live); fflush(stdout);
    std::mt19937_64 rnd(c > 4 ? atoll(v[4]) : 1); auto below = [&](u m) { u r; int bits = 0; for (u z = m; z; z >>= 1) bits++; do { r = (u(rnd()) << 64 | rnd()); if (bits < 128) r &= (u(1) << bits) - 1; } while (r >= m); return r; };
    auto write = [&](const std::vector<uint8_t> &col, const std::vector<uint8_t> &how) {     // unfold: the piece of colour 1 is turned into the upper half
        std::map<std::pair<int, int>, std::vector<std::pair<int, int>>> e; auto at = [&](int x, int y, int k) { return k ? std::make_pair(n - 1 - x, 2 * n - 1 - y) : std::make_pair(x, y); }; auto tie = [&](std::pair<int, int> a, std::pair<int, int> b) { e[a].push_back(b); e[b].push_back(a); };
        for (int i = 0; i < N; i++) { int x = i % n, y = i / n, k = col[i]; if (how[i] & 2) tie(at(x, y, k), at(x + 1, y, k)); if (how[i] & 1) { if (y + 1 < n) tie(at(x, y, k), at(x, y + 1, k)); else if (k == 0) tie(at(x, y, 0), at(n - 1 - x, y, 1)); } }
        std::string r; std::pair<int, int> a(0, 0), b(-1, -1); while (true) { auto &L = e[a]; std::pair<int, int> z(-1, -1); for (auto &q : L) if (q != b) z = q; if (z.first < 0) break; r += z.first > a.first ? 'R' : z.first < a.first ? 'L' : z.second > a.second ? 'U' : 'D'; b = a; a = z; }
        puts(r.c_str()); };
    if (what == "draw") for (int k = 0, m = atoi(v[5]); k < m; k++) { std::vector<uint8_t> col, how; int a = 0; for (int i = 0; i < N; i++) { u r = below(w[i][a]); for (int j = first[i][a];; j++) { u z = w[i + 1][arcs[i][j].to]; if (r < z) { col.push_back(arcs[i][j].col); how.push_back(arcs[i][j].how); a = arcs[i][j].to; break; } r -= z; } } write(col, how); }
    if (what == "draw") return 0;
    // deterministic: sets of states that the same word can lead to
    std::vector<std::vector<V>> sets(N + 1); std::vector<std::vector<int>> go[2]; go[0].resize(N); go[1].resize(N); sets[0] = {V{0}}; size_t most = 1;
    for (int i = 0; i < N; i++) { std::unordered_map<V, int, HV> id; for (auto &s : sets[i]) for (int k = 0; k < 2; k++) { V t; for (int a : s) for (int j = first[i][a]; j < first[i][a + 1]; j++) if (arcs[i][j].col == k && w[i + 1][arcs[i][j].to]) t.push_back(arcs[i][j].to); if (t.empty()) { go[k][i].push_back(-1); continue; } std::sort(t.begin(), t.end()); t.erase(std::unique(t.begin(), t.end()), t.end()); auto r = id.emplace(t, (int)sets[i + 1].size()); if (r.second) sets[i + 1].push_back(t); go[k][i].push_back(r.first->second); }
        most = std::max(most, sets[i + 1].size()); if (what == "count") std::vector<V>().swap(sets[i]); }
    std::vector<std::vector<u>> z(N + 1); z[N].assign(sets[N].size(), 1); for (int i = N - 1; i >= 0; i--) { size_t m = go[0][i].size(); z[i].assign(m, 0); for (size_t a = 0; a < m; a++) for (int k = 0; k < 2; k++) if (go[k][i][a] >= 0) z[i][a] += z[i + 1][go[k][i][a]]; }
    printf("order %d kind %d: shapes %s (sets %zu)\n", n, kind, str(z[0][0]).c_str(), most); fflush(stdout);
    bool all = what == "list"; if (all && z[0][0] > 5000000) return puts("too many to list"), 1;
    if (all || what == "shapedraw") for (int q = 0, m = all ? (int)z[0][0] : atoi(v[5]); q < m; q++) { u pos = q;
        std::vector<uint8_t> word; int a = 0; for (int i = 0; i < N; i++) { u r = all ? pos : below(z[i][a]); u z0 = go[0][i][a] >= 0 ? z[i + 1][go[0][i][a]] : 0; int k = r < z0 ? 0 : 1; if (k) pos -= all ? z0 : 0; word.push_back(k); a = go[k][i][a]; }
        // one motif of this shape, equally likely among those of the shape
        std::vector<std::unordered_map<int, u>> W(N + 1); for (size_t b = 0; b < size[N]; b++) if (w[N][b]) W[N][b] = 1;
        std::vector<V> reach(N + 1); reach[0] = {0}; for (int i = 0; i < N; i++) { V t; for (int b : reach[i]) for (int j = first[i][b]; j < first[i][b + 1]; j++) if (arcs[i][j].col == word[i] && w[i + 1][arcs[i][j].to]) t.push_back(arcs[i][j].to); std::sort(t.begin(), t.end()); t.erase(std::unique(t.begin(), t.end()), t.end()); reach[i + 1] = t; }
        for (int i = N - 1; i >= 0; i--) for (int b : reach[i]) { u s = 0; for (int j = first[i][b]; j < first[i][b + 1]; j++) if (arcs[i][j].col == word[i]) { auto it = W[i + 1].find(arcs[i][j].to); if (it != W[i + 1].end()) s += it->second; } if (s) W[i][b] = s; }
        std::vector<uint8_t> how; int b = 0; for (int i = 0; i < N; i++) { u r = below(W[i][b]); for (int j = first[i][b];; j++) { if (arcs[i][j].col != word[i]) continue; auto it = W[i + 1].find(arcs[i][j].to); if (it == W[i + 1].end()) continue; if (r < it->second) { how.push_back(arcs[i][j].how); b = arcs[i][j].to; break; } r -= it->second; } }
        write(word, how); }
}
