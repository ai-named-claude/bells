// ring_even PLAN THREADS [SPOIL] : rings the extents of the plan (make.py), one level after the other, and checks each with a part that sees nothing but the rows.
// The construction: a tour is a list of pieces. A usual piece rings rows i, i+1, ... of the smaller extent in the names of a course, each row twice, with the last two bells exchanged in between. A join piece rings the groups u1 u2 u3 of a join, a gadget piece one way through the gadget.
// SPOIL 1 to 7 (test of the test) plants a mistake; the text it prints says which. 2: a group passed twice in the same order.
#include <algorithm>
#include <atomic>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <functional>
#include <map>
#include <sstream>
#include <string>
#include <thread>
#include <unordered_map>
#include <vector>
using namespace std; typedef uint8_t u8; typedef uint64_t u64; typedef array<u8, 16> Row;
[[noreturn]] static void die(const string &s) { printf("WRONG: %s\n", s.c_str()); fflush(stdout); exit(1); }
static double now() { return chrono::duration<double>(chrono::steady_clock::now().time_since_epoch()).count(); }
static u64 fact(int n) { u64 f = 1; while (n > 1) f *= n--; return f; }
static int threads = 1, spoil = 0;
// ---------------------------------------------------------------- the part that checks: rows only
struct Checker { int N; u64 D; vector<atomic<u64>> seen; atomic<u64> count{0};
    Checker(int n, u64 d) : N(n), D(d), seen((fact(n)+63)/64) { for (auto &x : seen) x.store(0, memory_order_relaxed); }
    u64 rank(const Row &r) const { u64 k = 0; uint32_t used = 0; for (int i = 0; i < N; i++) { k = k*(N-i)+r[i]-__builtin_popcount(used & ((1u<<r[i])-1)); used |= 1u<<r[i]; } if (used != (1u<<N)-1) die("not a row"); return k; }
    struct Reader { Checker &c; Row last; bool any = false; long t = 0; long use[20]; u64 n = 0; Reader(Checker &k) : c(k) { for (long &x : use) x = -(1L<<40); }
        // mark = false: only to know the changes before a chunk
        void row(const Row &r, bool mark) { if (any) { t++; int i = 0; bool moved = false; while (i < c.N) { if (r[i] == last[i]) { i++; continue; } if (i+1 >= c.N || r[i] != last[i+1] || r[i+1] != last[i]) die("a change that is not legal"); moved = true; use[i+1] = t; if (t-use[i] < (long)c.D || t-use[i+2] < (long)c.D) die("two swaps too close within D changes"); i += 2; } if (!moved) die("the same row twice running"); } last = r; any = true; if (mark) { u64 k = c.rank(r); u64 b = 1ull<<(k & 63); if (c.seen[k>>6].fetch_or(b, memory_order_relaxed) & b) die("a row for the second time"); n++; } }
        ~Reader() { c.count += n; } }; };
// ---------------------------------------------------------------- the construction
struct Course { u8 a, b; u8 mu[16]; vector<array<u64, 3>> ev; }; struct Way { int from, to; u8 start[6]; vector<int> js; }; struct Join { int t; u8 tri[3]; int c[3], s[3]; };
struct Piece { int kind; int course; u64 from, to; bool flip; int id, id2; u64 rows, at; };        // kind 0 usual, 1 join, 2 gadget
struct Level { int n; vector<u8> rows; u64 total; const u8 *r(u64 i) const { return &rows[i*n]; } };
static u64 key(const u8 *r, int n) { u64 k = 0; for (int i = 0; i < n-4; i += 2) k = k<<8 | min(r[i], r[i+1])<<4 | max(r[i], r[i+1]); for (int i = n-4; i < n; i++) k = k<<4 | r[i]; return k; }
int main(int argc, char **v) { ifstream f(v[1]); threads = atoi(v[2]); if (argc > 3) spoil = atoi(v[3]); string w; Level E; f >> w >> E.total; if (w != "EIGHT") die("plan"); E.n = 8; E.rows.resize(E.total*8); for (auto &x : E.rows) { int k; f >> k; x = k; }
    auto parallel = [&](size_t n, function<void(size_t)> g) { atomic<size_t> next{0}; vector<thread> t; for (int i = 0; i < threads; i++) t.emplace_back([&] { for (size_t k; (k = next++) < n; ) g(k); }); for (auto &x : t) x.join(); };
    while (f >> w) { if (w != "LEVEL") die("plan "+w); double t0 = now(); int N; f >> N; int n = N-2; if (n != E.n) die("level"); u64 D = 1ull<<((n-4)/2); int ns, nc, x0, nw, nj; f >> w >> ns; vector<vector<u8>> site(ns, vector<u8>(n)); for (auto &s : site) for (auto &x : s) { int k; f >> k; x = k; } f >> w >> nc; vector<Course> C(nc); for (auto &c : C) { int k; f >> k; c.a = k; f >> k; c.b = k; for (int i = 0; i < n; i++) { f >> k; c.mu[i] = k; } }
        f >> w >> x0 >> nw; vector<Way> G(nw); for (auto &g : G) { f >> g.from >> g.to; for (auto &x : g.start) { int k; f >> k; x = k; } int l; f >> l; while (l--) { string s; f >> s; int m = 0; for (char c : s) m |= 1<<(c-'1'); g.js.push_back(m); } } f >> w >> nj; vector<Join> J(nj); for (auto &j : J) { f >> j.t; for (auto &x : j.tri) { int k; f >> k; x = k; } for (int i = 0; i < 3; i++) f >> j.c[i] >> j.s[i]; } if (!f) die("plan ends early");
        // where the runs are: first row of w0; and that it is a run
        unordered_map<u64, int> want; for (int i = 0; i < ns; i++) want[key(site[i].data(), n)] = i; vector<vector<u64>> where(ns); size_t slices = threads*8; vector<vector<pair<int, u64>>> hit(slices); parallel(slices, [&](size_t k) { for (u64 i = E.total*k/slices; i < E.total*(k+1)/slices; i++) { u64 a = key(E.r(i), n); auto it = want.find(a); if (it != want.end() && key(E.r((i+E.total-1) % E.total), n) != a) hit[k].push_back({it->second, i}); } }); for (auto &h : hit) for (auto &p : h) where[p.first].push_back(p.second); vector<u64> S(ns);
        static const int W[16] = {2, 5, 4, 5, 2, 1, 5, 1, 2, 1, 4, 1, 2, 4, 1, 4}; for (int i = 0; i < ns; i++) { if (where[i].size() != 1) die("run not found once"); S[i] = where[i][0]; u8 q[16]; copy(site[i].begin(), site[i].end(), q); for (int g = 0; g < 17; g++) { if (g) for (int s = 0; s < 3; s++) if (W[g-1]>>s & 1) swap(q[n-4+s], q[n-3+s]); u64 k = key(q, n); vector<string> d; for (u64 x = 0; x < D; x++) { const u8 *r = E.r((S[i]+g*D+x) % E.total); if (key(r, n) != k) die("not a run"); d.push_back(string(r, r+n)); } sort(d.begin(), d.end()); if (unique(d.begin(), d.end()) != d.end()) die("group not whole"); } }
        if (spoil == 3) { J[5].s[1] = (J[5].s[1]+1) % ns; puts("planted: another site for one course of a join"); }
        for (int j = 0; j < nj; j++) for (int i = 0; i < 3; i++) C[J[j].c[i]].ev.push_back({(S[J[j].s[i]]+J[j].t*D) % E.total, (u64)j, (u64)i}); for (int g = 0; g < nw; g++) C[G[g].from].ev.push_back({(S[x0]+D) % E.total, (u64)g, 9}); for (auto &c : C) sort(c.ev.begin(), c.ev.end());
        // the tour, piece by piece
        auto locate = [&](const Join &j, int a, int b) { for (int i = 0; i < 3; i++) if ((C[j.c[i]].a == a && C[j.c[i]].b == b) || (C[j.c[i]].a == b && C[j.c[i]].b == a)) return i; die("course of a join"); }; vector<Piece> P; u64 at = 0; int c = J[0].c[0]; u64 i0 = 0; int c0 = -1; u64 i = 0; bool flip = false; bool started = false; bool flip0 = false;
        auto nextEvent = [&](int c, u64 i) -> const array<u64, 3> & { auto &e = C[c].ev; if (e.empty()) die("course without a join"); auto it = lower_bound(e.begin(), e.end(), array<u64, 3>{i, 0, 0}); return it == e.end() ? e[0] : *it; };
        while (true) { const auto &e = nextEvent(c, i); u64 len = (e[0]+E.total-i) % E.total; if (started) { u64 a = i; bool fl = flip; u64 left = len; while (left) { u64 k = min<u64>(left, 1<<19); P.push_back({0, c, a, a+k, fl, 0, 0, 2*k, at}); at += 2*k; a += k; fl ^= k & 1; left -= k; } flip = fl; }
            if (e[2] == 9) { const Way &g = G[e[1]]; if (started) { P.push_back({2, c, 0, 0, false, (int)e[1], 0, (g.js.size()+1)*D, at}); at += P.back().rows; } u8 z[6]; copy(g.start, g.start+6, z); for (int m : g.js) for (int s = 0; s < 5; s++) if (m>>s & 1) swap(z[s], z[s+1]); c = g.to; i = (S[x0]+16*D) % E.total; if (!((z[4] == C[c].a && z[5] == C[c].b) || (z[4] == C[c].b && z[5] == C[c].a))) die("way ends in another course"); flip = z[4] != C[c].a; }
            else { const Join &j = J[e[1]]; int k = e[2]; u8 z = 0; for (int x = 0; x < 3; x++) if (j.tri[x] != C[c].a && j.tri[x] != C[c].b) z = j.tri[x]; int p = 0; while (j.tri[p] != z) p++; int a = j.tri[(p+1) % 3], b = j.tri[(p+2) % 3]; int k2 = locate(j, z, b); if (started) { P.push_back({1, c, 0, 0, false, (int)e[1], k*3+k2, 6*D, at}); at += 6*D; } (void)a; c = j.c[k2]; i = (S[j.s[k2]]+(j.t+3)*D) % E.total; flip = b != C[c].a; }
            // after a join the last pass of u3 has the order (b z)
            if (!started) { started = true; c0 = c; i0 = i; flip0 = flip; at = 0; P.clear(); continue; } if (c == c0 && i == i0) { if (flip != flip0) die("comes home the wrong way round"); break; } if (P.size() > 100000000) die("tour too long"); }
        u64 all = fact(N); printf("%d bells: %d courses, %d joins of three, one gadget; the tour has %llu rows in %zu pieces\n", N, nc, nj, (unsigned long long)at, P.size()); if (at != all) { printf("WRONG: %llu rows are missing: not one block\n", (unsigned long long)(all-at)); return 1; }
        if (spoil == 4) for (size_t k = 1; k < P.size(); k++) if (P[k].kind == 0) { P[k].from++; P[k].to++; puts("planted: a piece begins one row too late"); break; }
        if (spoil == 5) for (size_t k = 1; k < P.size(); k++) if (P[k].kind == 0) { P[k].course = (P[k].course+1) % nc; puts("planted: a piece in the names of another course"); break; }
        if (spoil == 6) { J[2].t++; puts("planted: a join one group too late, after the tour was made"); }
        if (spoil == 7) { auto &m = G[3].js; size_t k = m.size()/2; m[k] = m[k] == 1 ? 4 : 1; puts("planted: another step inside the gadget"); }
        auto name = [&](const Course &c, const u8 *r, u8 p, u8 q) { Row x{}; for (int k = 0; k < n; k++) x[k] = c.mu[r[k]]; x[n] = p; x[n+1] = q; return x; };
        // all rows of a piece from number `skip` on
        auto play = [&](const Piece &p, u64 skip, auto &&out) { u64 no = 0; if (p.kind == 0) { const Course &c = C[p.course]; u64 a = p.from+skip/2; bool fl = p.flip ^ ((skip/2) & 1); for (; a < p.to; a++) { const u8 *r = E.r(a % E.total); u8 x = fl ? c.b : c.a, y = fl ? c.a : c.b; Row q = name(c, r, x, y); if (2*(a-p.from) >= skip) out(q); swap(q[n], q[n+1]); if (2*(a-p.from)+1 >= skip) out(q); fl = !fl; } return; }
            if (p.kind == 2) { const Way &g = G[p.id]; Row q = name(C[p.course], E.r((S[x0]+D) % E.total), 0, 0); copy(g.start, g.start+6, &q[n-4]); auto group = [&] { for (u64 k = 0; k < D; k++) { if (k) { int s = __builtin_ctzll(k); swap(q[2*s], q[2*s+1]); } if (no++ >= skip) out(q); } }; group(); for (int m : g.js) { for (int s = 0; s < 5; s++) if (m>>s & 1) swap(q[n-4+s], q[n-3+s]); group(); } return; }
            const Join &j = J[p.id]; int k = p.id2/3, k2 = p.id2 % 3; const Course &c = C[j.c[k]], &d = C[j.c[k2]]; u64 s = S[j.s[k]]+j.t*D, s2 = S[j.s[k2]]+j.t*D; u8 z = 0; int h = 0; for (int x = 0; x < 3; x++) if (j.tri[x] != c.a && j.tri[x] != c.b) z = j.tri[x], h = x; u8 a = j.tri[(h+1) % 3], b = j.tri[(h+2) % 3];
            auto pass = [&](const Course &c, u64 from, u8 x, u8 y) { for (u64 k = 0; k < D; k++) if (no++ >= skip) out(name(c, E.r((from+k) % E.total), x, y)); };
            pass(c, s, b, a); pass(c, s, spoil == 2 && p.id == 3 ? b : a, spoil == 2 && p.id == 3 ? a : b); pass(c, s+D, a, b); pass(d, s2+D, z, b); pass(d, s2+2*D, z, b); pass(d, s2+2*D, b, z); };
        // which course follows: the row (z ; a b) becomes (a ; z b) with swap n: the pair {z, b}, third a
        for (auto &p : P) if (p.kind == 1) { const Join &j = J[p.id]; const Course &c = C[p.course]; int h = 0; for (int x = 0; x < 3; x++) if (j.tri[x] != c.a && j.tri[x] != c.b) h = x; int b = j.tri[(h+2) % 3], z = j.tri[h]; if (p.id2 % 3 != locate(j, z, b)) die("next course of a join"); }
        u64 DN = 2*D; Checker K(N, DN); bool keep = false; { streampos g = f.tellg(); string x; keep = bool(f >> x) || (getenv("AT") && atoi(getenv("AT")) == N); f.clear(); f.seekg(g); } Level Z; Z.n = N; Z.total = all; if (keep) Z.rows.resize(all*N); size_t moved = 0; while (moved < P.size() && (P[moved].kind || P[moved].rows < 4*DN)) moved++; if (spoil == 1) puts("planted: a row comes 2D places too late");
        parallel(P.size(), [&](size_t k) { Checker::Reader R(K); u64 need = DN+1; size_t b = k; vector<pair<size_t, u64>> before; while (need) { b = (b+P.size()-1) % P.size(); u64 x = min(need, P[b].rows); before.push_back({b, P[b].rows-x}); need -= x; } for (size_t x = before.size(); x--; ) play(P[before[x].first], before[x].second, [&](const Row &r) { R.row(r, false); });
            u64 o = P[k].at; Row held; bool hold = false; play(P[k], 0, [&](const Row &r) { if (keep) memcpy(&Z.rows[o*N], r.data(), N); o++; if (spoil == 1 && k == moved) { if (!hold) { held = r; hold = true; return; } if (o == P[k].at+2*DN) { R.row(r, true); R.row(held, true); return; } } R.row(r, true); }); if (o != P[k].at+P[k].rows) die("a piece of the wrong length"); });
        if (K.count != all) die("rows missing"); printf("   rung: %llu rows, each once, all changes legal, back to the first row; any %llu changes in a row fit, so any %llu rows in a row can be struck out. %.1f s\n", (unsigned long long)K.count.load(), (unsigned long long)DN, (unsigned long long)DN-1, now()-t0); fflush(stdout);
        if (keep && getenv("CHANGES") && N == (getenv("AT") ? atoi(getenv("AT")) : 10)) { FILE *h = fopen(getenv("CHANGES"), "w"); for (u64 i = 0; i < all; i++) { const u8 *a = &Z.rows[i*N], *b = &Z.rows[(i+1) % all*N]; int m = 0; for (int k = 0; k < N; k++) if (a[k] != b[k]) { m |= 1<<k; k++; } fprintf(h, "%d\n", m); } fclose(h); }
        if (!keep) break; E.n = N; E.total = all; E.rows.resize(all*N); parallel(threads*8, [&](size_t k) { for (u64 i = all*k/(threads*8); i < all*(k+1)/(threads*8); i++) reverse_copy(&Z.rows[i*N], &Z.rows[i*N]+N, &E.rows[i*N]); }); }
}
