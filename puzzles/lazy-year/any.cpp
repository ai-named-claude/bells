// moves.cpp for any pieces on the board of A-Puzzle-A-Day, for instance the seven of Figure 9 in Bruce Torrence, Bridges 2026: any 3 '##.|##.|###' '##|##|##|#.' '##|##|#.|#.' '##|##|##' '#.|#.|#.|##' '##|##|#.' '#..|#..|###'
// A-Puzzle-A-Day: all ways to lay the eight pieces on the board of 43 squares (two squares stay free), and how they hang together
// when 1, 2, 3, ... composites may be lifted at once and put back, each in one piece, turned, flipped or shifted (Bruce Torrence, Bridges 2024).
// A step with k composites from X to Y exists exactly when the pieces can be split into: pieces that lie still, and k sets, each connected along edges, each of
// which is the same rigid figure in X and in Y.  So every position gets a key for every such splitting (the places of the still ones, the figure of each set up to
// the eight symmetries and shifts), and positions with a common key are joined.
#include <bits/stdc++.h>
#include <cassert>
using namespace std; typedef unsigned long long u64; typedef unsigned __int128 u128;
static u64 mix(u64 x) { x += 0x9e3779b97f4a7c15ULL; x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL; x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL; return x ^ (x >> 31); }
typedef vector<pair<int,int>> Cells;
static int NP = 8; static string SHAPE[8];
int id[7][7]; vector<pair<int,int>> cell;
struct Place { u64 mask; Cells c; }; vector<Place> P[8];
vector<array<unsigned char, 8>> X;                                       // positions: the number of the place of each piece
static Cells turn(const Cells &c, int g) { Cells r; for (auto [y, x] : c) { int a = y, b = x; if (g & 4) b = -b; for (int i = 0; i < (g & 3); i++) { int t = a; a = b; b = -t; } r.push_back({a, b}); } return r; }
static Cells norm(Cells c) { int a = 99, b = 99; for (auto &p : c) a = min(a, p.first), b = min(b, p.second); for (auto &p : c) p.first -= a, p.second -= b; sort(c.begin(), c.end()); return c; }
int main(int argc, char **argv) { // any MOST PIECE PIECE ... (41 squares in all, at most eight pieces, no two alike)
  NP = argc - 2; for (int p = 0; p < NP; p++) SHAPE[p] = argv[p + 2];
  memset(id, -1, sizeof id); for (int y = 0; y < 7; y++) for (int x = 0; x < (y < 2 ? 6 : y < 6 ? 7 : 3); x++) { id[y][x] = cell.size(); cell.push_back({y, x}); }
  for (int p = 0; p < NP; p++) { Cells c; int y = 0, x = 0; for (const char *s = SHAPE[p].c_str(); *s; s++) if (*s == '|') y++, x = 0; else { if (*s == '#') c.push_back({y, x}); x++; }
    set<Cells> forms; for (int g = 0; g < 8; g++) forms.insert(norm(turn(c, g)));
    for (auto &f : forms) for (int a = 0; a < 7; a++) for (int b = 0; b < 7; b++) { u64 m = 0; Cells q; bool ok = true; for (auto [u, v] : f) { int k = a + u < 7 && b + v < 7 ? id[a+u][b+v] : -1; if (k < 0) { ok = false; break; } m |= 1ull << k; q.push_back({a + u, b + v}); } if (ok) P[p].push_back({m, q}); }
    assert(P[p].size() < 256); }
  // all positions: fill the first free square, or leave it free (at most two)
  vector<pair<int,int>> at[43]; for (int p = 0; p < NP; p++) for (int i = 0; i < (int)P[p].size(); i++) at[__builtin_ctzll(P[p][i].mask)].push_back({p, i});
  array<unsigned char, 8> now; function<void(u64, int, int)> fill = [&](u64 full, int used, int freeq) { if (used == (1 << NP) - 1) { X.push_back(now); return; } int k = __builtin_ctzll(~full); if (k >= 43) return; if (freeq < 2) fill(full | 1ull << k, used, freeq + 1);
    for (auto [p, i] : at[k]) if (!(used >> p & 1) && !(P[p][i].mask & full)) { now[p] = i; fill(full | P[p][i].mask, used | 1 << p, freeq); } };
  fill(0, 0, 0); int N = X.size(); long dates = 0; for (auto &x : X) { u64 m = 0; for (int p = 0; p < NP; p++) m |= P[p][x[p]].mask; u64 e = ~m & ((1ull << 43) - 1); int a = __builtin_ctzll(e), b = 63 - __builtin_clzll(e); if (a < 12 && b >= 12) { static const int len[12] = {31,29,31,30,31,30,31,31,30,31,30,31}; dates += b - 11 <= len[a]; } }
  printf("positions %d, with a date %ld\n", N, dates); fflush(stdout);
  // for every place its eight pictures: least row, least column, and the squares
  struct Pic { int a, b; int n; int y[12], x[12]; }; vector<array<Pic, 8>> pic[8]; for (int p = 0; p < NP; p++) for (auto &q : P[p]) { array<Pic, 8> r; for (int g = 0; g < 8; g++) { Cells t = turn(q.c, g); Pic &z = r[g]; z.a = z.b = 99; z.n = t.size(); for (int i = 0; i < z.n; i++) { z.y[i] = t[i].first; z.x[i] = t[i].second; z.a = min(z.a, z.y[i]); z.b = min(z.b, z.x[i]); } } pic[p].push_back(r); }
  vector<vector<vector<char>>> touch[8]; for (int p = 0; p < NP; p++) { touch[p].resize(8); for (int q = 0; q < NP; q++) { touch[p][q].assign(P[p].size(), vector<char>(P[q].size(), 0)); for (int i = 0; i < (int)P[p].size(); i++) for (int j = 0; j < (int)P[q].size(); j++) for (auto [a, b] : P[p][i].c) for (auto [c, d] : P[q][j].c) if (abs(a - c) + abs(b - d) == 1) touch[p][q][i][j] = 1; } }
  static u64 Z[8][16][16]; for (int p = 0; p < NP; p++) for (int a = 0; a < 16; a++) for (int b = 0; b < 16; b++) Z[p][a][b] = mix(mix(p * 1000 + a * 31 + b) + 77);
  auto figures = [&](const array<unsigned char, 8> &x, u64 *fig) { int nb[8]; for (int p = 0; p < NP; p++) { nb[p] = 0; for (int q = 0; q < NP; q++) if (p != q && touch[p][q][x[p]][x[q]]) nb[p] |= 1 << q; }
    for (int S = 1; S < (1 << NP); S++) { int r = S & -S; for (;;) { int t = r; for (int p = 0; p < NP; p++) if (r >> p & 1) t |= nb[p] & S; if (t == r) break; r = t; } if (r != S) { fig[S] = 0; continue; }
      u64 best = ~0ull; for (int g = 0; g < 8; g++) { int a = 99, b = 99; for (int p = 0; p < NP; p++) if (S >> p & 1) { a = min(a, pic[p][x[p]][g].a); b = min(b, pic[p][x[p]][g].b); } u64 h = 0; for (int p = 0; p < NP; p++) if (S >> p & 1) { const Pic &z = pic[p][x[p]][g]; for (int i = 0; i < z.n; i++) h += Z[p][z.y[i] - a][z.x[i] - b]; } best = min(best, h); } fig[S] = mix(best ^ mix(S)) | 1; } };
  // joining
  vector<int> up(N); iota(up.begin(), up.end(), 0); function<int(int)> root = [&](int a) { while (up[a] != a) a = up[a] = up[up[a]]; return a; };
  auto each = [&](const array<unsigned char, 8> &x, const u64 *fig, int k, auto f) { u64 still[256]; still[0] = 0; for (int S = 1; S < (1 << NP); S++) { int p = __builtin_ctz(S); still[S] = still[S & (S - 1)] + mix(mix(p * 300 + x[p]) + 12345); }
    function<void(int, int, u64)> go = [&](int rest, int left, u64 h) { f(h + still[rest]); if (!left || !rest) return; /* next set: its least piece is greater than that of the sets before */ };
    (void)go; // sets S1, S2, ... with rising least pieces; the pieces passed over lie still
    function<void(int, int, int, u64)> rec = [&](int p, int rest, int left, u64 h) { if (!left) { f(h + still[rest]); return; } for (int q = p; q < NP; q++) if (rest >> q & 1) { int others = rest & ~((2 << q) - 1); for (int T = others;; T = (T - 1) & others) { int S = T | 1 << q; if (fig[S]) rec(q + 1, rest & ~S, left - 1, h + fig[S]); if (!T) break; } } };
    rec(0, (1 << NP) - 1, k, 0); };
  int top = atoi(argv[1]); string OUT = getenv("OUT") ? getenv("OUT") : ""; FILE *merge = OUT.size() ? fopen((OUT + ".merge.txt").c_str(), "w") : nullptr; // OUT=name: the positions (pieces 1, 2, ...) and the joins as files, for check.py
  if (OUT.size()) { FILE *f = fopen((OUT + ".pos.txt").c_str(), "w"); for (auto &x : X) { char b[44]; memset(b, '.', 43); b[43] = 0; for (int p = 0; p < NP; p++) for (int i = 0; i < 43; i++) if (P[p][x[p]].mask >> i & 1) b[i] = '1' + p; fprintf(f, "%s\n", b); } fclose(f); }
  for (int k = 1; k <= top; k++) {
    auto report = [&](const char *w) { map<int, int> size; for (int i = 0; i < N; i++) size[root(i)]++; map<int, int, greater<int>> c; for (auto &s : size) c[s.second]++; printf("%s %d: components %zu, sizes (size x how many):", w, k, size.size()); int shown = 0; for (auto &s : c) if (shown++ < 14) printf(" %dx%d", s.first, s.second); printf("%s\n", c.size() > 14 ? " ..." : ""); fflush(stdout); return size.size(); };
    // keys of all positions outside the greatest component are kept, those of the greatest only looked up
    map<int, int> size; for (int i = 0; i < N; i++) size[root(i)]++; int big = -1, bs = 0; for (auto &s : size) if (s.second > bs) bs = s.second, big = s.first; long keys = 0;
    int parts = k == 1 ? 1 : k == 2 ? 16 : 64;
    vector<vector<u64>> F; for (int part = 0; part < parts; part++) { vector<pair<u64, int>> T; long all = 0; u64 fig[256];
      if (bs * 2 < N) { for (int i = 0; i < N; i++) { figures(X[i], fig); each(X[i], fig, k, [&](u64 h) { h = mix(h); if (h % parts == (u64)part) T.push_back({h, i}), all++; }); } sort(T.begin(), T.end()); for (size_t j = 1; j < T.size(); j++) if (T[j].first == T[j-1].first) { int a = root(T[j].second), b = root(T[j-1].second); if (a != b) { up[a] = b; if (merge) fprintf(merge, "%d %d %d\n", k, T[j].second, T[j-1].second); } } }
      else { unordered_map<u64, int> M; vector<int> out; for (int i = 0; i < N; i++) if (root(i) != root(big)) out.push_back(i); M.reserve(1 << 22); for (int i : out) { figures(X[i], fig); each(X[i], fig, k, [&](u64 h) { h = mix(h); if (h % parts != (u64)part) return; all++; auto [it, neu] = M.insert({h, i}); if (!neu) { int a = root(i), b = root(it->second); if (a != b) { up[a] = b; if (merge) fprintf(merge, "%d %d %d\n", k, i, it->second); } } }); }
        if (!out.empty()) for (int i = 0; i < N; i++) if (root(i) == root(big)) { figures(X[i], fig); each(X[i], fig, k, [&](u64 h) { h = mix(h); if (h % parts != (u64)part) return; all++; auto it = M.find(h); if (it != M.end()) { int a = root(i), b = root(it->second); if (a != b) { up[a] = b; if (merge) fprintf(merge, "%d %d %d\n", k, i, it->second); } } }); } }
      keys += all; }
    printf("   keys %ld\n", keys); if (report("up to") == 1) break; }
  if (merge) fclose(merge);
}
