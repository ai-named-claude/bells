// odd CHANGES E THREADS [SPOIL] : from a good extent on E bells (E even) with a run for every quiet bell at one end, an extent on E + 1 bells with the same D. CHANGES: one bit mask of swaps per line (bit 0 = places 1 and 2).
// It looks for the runs itself, at both ends and in both directions of time. Course x = the bell x stays behind the extent. Course E is the first; the course of every other bell x is put into it at a place where x stands last and quiet: two joints are exchanged.
// The part that checks (check) sees only rows. SPOIL 1: one of the exchanges is made one row too late in one of its two courses. SPOIL 2: at a place where the bell is not quiet.
#include <algorithm>
#include <array>
#include <atomic>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <functional>
#include <set>
#include <string>
#include <thread>
#include <vector>
using namespace std; typedef uint8_t u8; typedef uint64_t u64; typedef array<u8, 16> Row;
[[noreturn]] static void die(const string &s) { printf("WRONG: %s\n", s.c_str()); fflush(stdout); exit(1); }
int main(int argc, char **v) { int e = atoi(v[2]), threads = atoi(v[3]), spoil = argc > 4 ? atoi(v[4]) : 0, n = e+1; long D = 1L<<(e/2-2); vector<u8> R; { FILE *f = fopen(v[1], "r"); if (!f) die("file"); u8 r[16]; for (int i = 0; i < e; i++) r[i] = i; int c; while (fscanf(f, "%d", &c) == 1) { R.insert(R.end(), r, r+e); for (int s = 0; s < e-1; s++) if (c>>s & 1) swap(r[s], r[s+1]); } fclose(f); for (int i = 0; i < e; i++) if (r[i] != i) die("does not come round"); } long L = R.size()/e;
    static const int W[16] = {2, 5, 4, 5, 2, 1, 5, 1, 2, 1, 4, 1, 2, 4, 1, 4}; static const int G[3] = {11, 4, 7};          // position in the last four -> first group in which it stands last
    vector<long> joint; string how; for (int turn = 0; turn < 4 && joint.empty(); turn++) { vector<u8> Q(R.size()); for (long i = 0; i < L; i++) { const u8 *a = &R[(turn & 1 ? L-1-i : i)*e]; for (int k = 0; k < e; k++) Q[i*e+k] = a[turn & 2 ? e-1-k : k]; } auto r = [&](long i) { return &Q[i % L*e]; }; vector<long> at(e, -1); int found = 0;
        for (long i = 0; i < L; i++) { u8 q[16]; memcpy(q, r(i), e); bool ok = true; for (int g = 0; g < 17 && ok; g++) { if (g) for (int s = 0; s < 3; s++) if (W[g-1]>>s & 1) swap(q[e-4+s], q[e-3+s]); set<string> d; for (long x = 0; x < D && ok; x++) { const u8 *y = r(i+g*D+x); ok = !memcmp(y+e-4, q+e-4, 4); for (int k = 0; k < e-4 && ok; k += 2) ok = min(y[k], y[k+1]) == min(q[k], q[k+1]) && max(y[k], y[k+1]) == max(q[k], q[k+1]); d.insert(string(y, y+e)); } ok = ok && (long)d.size() == D; }
            if (!ok) continue; found++; for (int p = 0; p < 3; p++) { int b = r(i)[e-4+p]; if (at[b] < 0) at[b] = (i+(G[p]+1)*D-1) % L; } }
        if (count(at.begin(), at.end(), -1) == 0) { joint = at; R = Q; how = string(turn & 1 ? "backwards, " : "forwards, ")+(turn & 2 ? "left end, " : "right end, ")+to_string(found)+" runs"; } } if (joint.empty()) die("no run for some bell");
    if (spoil == 2) joint[3] = (joint[3]+4*D) % L; vector<int> order(e); for (int i = 0; i < e; i++) order[i] = i; sort(order.begin(), order.end(), [&](int a, int b) { return joint[a] < joint[b]; }); for (int i = 0; i+1 < e; i++) if (joint[order[i]] == joint[order[i+1]]) die("two bells at one joint");
    // the tour: first course up to the joint of x, once round the course of x, on in the first course
    struct Piece { int course; long from, to, at; }; vector<Piece> P; long at = 0; auto put = [&](int c, long a, long b) { while (a < b) { long k = min(b-a, 1L<<18); P.push_back({c, a, a+k, at}); at += k; a += k; } }; long here = 0; for (int x : order) { long j = joint[x]; put(e, here, j+1); long k = j+(spoil == 1 && x == 2); put(x, k+1, k+1+L); here = j+1; } put(e, here, L); long all = L*n; if (at != all) die("length");
    auto row = [&](int c, long i) { Row q{}; const u8 *r = &R[i % L*e]; for (int k = 0; k < e; k++) q[k] = r[k] == c ? e : r[k]; q[e] = c; return q; };
    // ---- check: rows only
    vector<atomic<u64>> seen(all/64+1); for (auto &x : seen) x = 0; atomic<long> count{0}; atomic<size_t> next{0}; vector<thread> T; for (int t = 0; t < threads; t++) T.emplace_back([&] { for (size_t k; (k = next++) < P.size(); ) { vector<Row> before; size_t b = k; long i = P[k].from; for (long x = 0; x < D+1; x++) { if (i == P[b].from) { b = (b+P.size()-1) % P.size(); i = P[b].to; } before.push_back(row(P[b].course, --i)); }
            Row last{}; bool any = false; long tm = 0, use[20]; for (long &x : use) x = -(1L<<40); auto check = [&](const Row &r, bool mark) { if (any) { tm++; int a = 0; bool moved = false; while (a < n) { if (r[a] == last[a]) { a++; continue; } if (a+1 >= n || r[a] != last[a+1] || r[a+1] != last[a]) die("a change that is not legal"); moved = true; use[a+1] = tm; if (tm-use[a] < D || tm-use[a+2] < D) die("two swaps too close within D changes"); a += 2; } if (!moved) die("the same row twice running"); } last = r; any = true; if (!mark) return; u64 z = 0; uint32_t u = 0; for (int a = 0; a < n; a++) { z = z*(n-a)+r[a]-__builtin_popcount(u & ((1u<<r[a])-1)); u |= 1u<<r[a]; } if (u != (1u<<n)-1) die("not a row"); if (seen[z>>6].fetch_or(1ull<<(z & 63)) >> (z & 63) & 1) die("a row for the second time"); };
            for (size_t x = before.size(); x--; ) check(before[x], false); for (long i = P[k].from; i < P[k].to; i++) check(row(P[k].course, i), true); count += P[k].to-P[k].from; } }); for (auto &x : T) x.join(); u64 f = 1; for (int a = 2; a <= n; a++) f *= a; if ((u64)count != f) die("rows missing");
    printf("%d bells (from %d, read %s): %ld rows, each once, all changes legal, back to the first row; any %ld changes in a row fit, so any %ld rows in a row can be struck out\n", n, e, how.c_str(), count.load(), D, D-1); }
