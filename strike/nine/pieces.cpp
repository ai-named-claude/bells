// pieces D X SECONDS : one course at a 24-row stretch (sites7.py), doubled: 48 rows = front state (2 bits) x order of the last three places a b c x order of the pair u v. Swaps 1 3 5 6 8 inside.
// Looks for two ways without a common row that cover all 48: entry -> X and Y -> exit, where swap 7 follows X and comes before Y (there the course changes, see combine.py). X = row number (0..47); for every possible Y one line, then NONE when there are no more, or "out of time".
// Entry: front 00, a b c, u v (or v u: the same by symmetry). Exit: front 11, a c b, either order of the pair. Before the entry: ... 16 8 1 8 4(8), after the exit: 4(8) 8 1 8 16.
#include <cadical/cadical.hpp>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <string>
#include <vector>
#include <algorithm>
using namespace std; struct Clock : CaDiCaL::Terminator { chrono::steady_clock::time_point end; bool terminate() { return chrono::steady_clock::now() > end; } };
static const int SW[5] = {1, 3, 5, 6, 8}; static const char *P3[6] = {"abc", "acb", "bac", "bca", "cab", "cba"};
static int num(int f, const string &t, int o) { for (int i = 0; i < 6; i++) if (t == P3[i]) return f*12+i*2+o; return -1; }
static int app(int x, int m) { int f = x/12, o = x%2; string t = P3[x/2%6]; if (m & 1) f ^= 1; if (m & 2) f ^= 2; if (m & 4) swap(t[0], t[1]); if (m & 8) swap(t[1], t[2]); if (m & 16) o ^= 1; return num(f, t, o); }
int main(int argc, char **v) { int D = atoi(v[1]), X = atoi(v[2]); const int N = 48, T = D-1; struct Edge { int x, y, c; }; vector<Edge> E(1); vector<vector<int>> out(N), in(N); for (int x = 0; x < N; x++) for (int m = 1; m < 32; m++) if ((m & 12) != 12) { int y = app(x, m); out[x].push_back(E.size()); in[y].push_back(E.size()); E.push_back({x, y, m}); }
    int V = E.size()-1; auto block = [&](int n) { int a = V; V += n; return a; }; int y0 = block(N), o0 = block(N), l0 = block(N), r0 = block(N*5*T), q0 = block(N*T), p0 = block(N*T), ord = block(N*N);
    auto Y = [&](int x) { return y0+1+x; }; auto O = [&](int x) { return o0+1+x; }; auto L = [&](int x) { return l0+1+x; }; auto R = [&](int x, int k, int t) { return r0+(x*5+k)*T+t; }; auto Q = [&](int x, int t) { return q0+x*T+t; }; auto P = [&](int x, int t) { return p0+x*T+t; }; auto B = [&](int x, int y) { return x < y ? ord+1+x*N+y : -(ord+1+y*N+x); };
    CaDiCaL::Solver s; Clock ck; ck.end = chrono::steady_clock::now()+chrono::milliseconds((long)(atof(v[3])*1000)); s.connect_terminator(&ck); auto add = [&](vector<int> l) { for (int x : l) s.add(x); s.add(0); }; auto one = [&](vector<int> l) { add(l); for (size_t i = 0; i < l.size(); i++) for (size_t j = i+1; j < l.size(); j++) add({-l[i], -l[j]}); };
    int entry = num(0, "abc", 0), e1 = num(3, "acb", 0), e2 = num(3, "acb", 1); vector<int> ys;
    for (int x = 0; x < N; x++) { vector<int> i = in[x], o = out[x]; if (x == entry) { for (int e : i) add({-e}); add({-Y(x)}); } else { i.push_back(Y(x)); one(i); } if (x == X) { for (int e : o) add({-e}); add({-O(x)}); } else { if (x == e1 || x == e2) o.push_back(O(x)); else add({-O(x)}); one(o); } ys.push_back(Y(x)); }
    one(ys); one({O(e1), O(e2)}); add({L(entry)}); add({L(X)}); for (int x = 0; x < N; x++) { add({-Y(x), -L(x)}); add({-O(x), -L(x)}); }
    for (int e = 1; e < (int)E.size(); e++) { auto [x, y, c] = E[e]; add({-e, -L(x), L(y)}); add({-e, L(x), -L(y)}); add({-e, B(x, y)}); for (int k = 0; k < 5; k++) { if (c>>k & 1) add({-e, R(y, k, 1)}); for (int t = 1; t < T; t++) add({-e, -R(x, k, t), R(y, k, t+1)}); }
        if (c & 4) add({-e, -R(x, 3, T)}); if (c & 8) add({-e, -R(x, 2, T)}); if (c & 6) add({-e, -Q(x, T)}); if (c & 24) add({-e, -P(x, T)}); for (int t = 1; t < T; t++) { add({-e, -Q(x, t), Q(y, t+1)}); add({-e, -P(x, t), P(y, t+1)}); } }
    // R(x,k,t): swap k within the last t changes before x; Q: swap 4 (entry); P: swap 7 (before Y)
    for (int x = 0; x < N; x++) for (int t = 1; t < T; t++) { for (int k = 0; k < 5; k++) add({-R(x, k, t), R(x, k, t+1)}); add({-Q(x, t), Q(x, t+1)}); add({-P(x, t), P(x, t+1)}); }
    add({Q(entry, 1)}); if (T >= 2) add({R(entry, 4, 2)}); if (T >= 5) add({R(entry, 3, 5)});                      // 4 just before; 8 at least two before; 6 five before
    for (int x = 0; x < N; x++) add({-Y(x), P(x, 1)}); add({-R(X, 3, T)}); add({-R(X, 4, T)}); add({-Q(X, T)}); for (int x : {e1, e2}) { add({-O(x), -R(x, 1, T)}); add({-O(x), -R(x, 2, T)}); add({-O(x), -P(x, T)}); }
    for (int a = 0; a < N; a++) for (int b = 0; b < N; b++) for (int c = 0; c < N; c++) if (a != b && b != c && a != c) add({-B(a, b), -B(b, c), B(a, c)});
    while (true) { int st = s.solve(); if (st != 10) { printf("X %d %s\n", X, st == 20 ? "NONE" : "out of time"); return 0; } vector<int> nx(N, 0); int y = -1; for (int e = 1; e < (int)E.size(); e++) if (s.val(e) > 0) nx[E[e].x] = e; for (int x = 0; x < N; x++) if (s.val(Y(x)) > 0) y = x; string t; int n = 0; for (int from : {entry, y}) { int x = from; n++; while (nx[x]) { t += ' '; for (int k = 0; k < 5; k++) if (E[nx[x]].c>>k & 1) t += char('0'+SW[k]); x = E[nx[x]].y; n++; } t += from == entry ? " |" : ""; if (from == y) printf("X %d Y %d end %d rows %d:%s\n", X, y, x, n, t.c_str()); } fflush(stdout); add({-Y(y)}); } }
