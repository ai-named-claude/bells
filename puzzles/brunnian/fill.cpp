// fill N VMAX [BIG] [SHOW]: all ways to fill the ring of an N-gon patch with exactly V = 0..VMAX crossings inside.
// Faces may have 3 or 6 sides, with BIG = 1 any multiple of 3. Counts all fillings, those with the right ends and no loop, and shows the first.
// clang++ -O2 -std=c++20 -o fill fill.cpp
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <map>
#include <string>
#include <cstring>
using namespace std;
typedef long long ll;
int N, BIG, SHOW; 
const int MV = 80; int mate[MV * 4];                 // half edge 4*v+i is joined to mate; opposite = i ^ 2
int nv;                                               // crossings so far; 0..3N-1 are the ring
// an entry of a region's border: crossing v, its free half edges from..from+s-1 (mod 4), between the edge we come from and the edge we leave by
struct P { unsigned char v, from, s; };
typedef vector<P> Reg;
ll all, loops, wrong, good; map<string, ll> kinds; int budget;
// the octahedron: where does the border lead in the Borromean rings? dart = (corner 0..5, direction 0..3)
int go_[24];                                          // dart -> the same edge seen from its other end
void octa() { // corners +x -x +y -y +z -z ; neighbours in cyclic order seen from outside
    int nb[6][4] = {{2, 4, 3, 5}, {2, 5, 3, 4}, {4, 0, 5, 1}, {4, 1, 5, 0}, {0, 2, 1, 3}, {0, 3, 1, 2}};
    for (int v = 0; v < 6; v++) for (int i = 0; i < 4; i++) { int w = nb[v][i], k = -1; for (int j = 0; j < 4; j++) if (nb[w][j] == v) k = j; go_[4 * v + i] = 4 * w + k; }
    // each face must be a triangle: turn to the neighbouring edge three times
    for (int d = 0; d < 24; d++) { int e = d; for (int i = 0; i < 3; i++) { e = go_[e]; e = e / 4 * 4 + (e + 1) % 4; } if (e != d) { puts("octahedron wrong"); exit(1); } } }
bool closes(const Reg &r) { int d = 0; for (auto &p : r) { d = d / 4 * 4 + (d + p.s + 1) % 4; d = go_[d]; } return d == 0; }
// crossings a region needs at least, by b >= 0: V = 3(b+1) - L + S/2
int least(const Reg &r) { int L = r.size(), S = 0; for (auto &p : r) S += p.s; if (S % 2) return 999; int v = 3 - L + S / 2; while (v < 0) v += 3; return v; }
void done() {
    all++; // ends: ring crossing 3k (x_k), half edge 3 = corner k; 3k+1 (u_k), half edge 3 = middle of side k
    string t; bool ok = true; vector<char> seen(4 * nv, 0);
    for (int k = 0; k < N; k++) { int h = 4 * 3 * k + 3; int n = 0; for (;;) { seen[h] = 1; h ^= 2; seen[h] = 1; n++; if (h % 4 == 3 && h / 4 < 3 * N && h / 4 % 3 != 2) break; h = mate[h]; }
        int e = h / 4; t += (e % 3 == 1 ? "m" : "c") + to_string(e / 3) + "(" + to_string(n) + ") "; if (!(e % 3 == 1 && e / 3 == (k + N - 1) % N)) ok = false; }
    bool loop = false; for (int h = 0; h < 4 * nv; h++) if (!seen[h] ) loop = true;
    // what is not seen lies on a loop or on a strand between two middles; the latter means wrong ends anyway
    if (!ok) wrong++; else if (loop) loops++; else { good++; kinds[t]++; if (good <= SHOW) { printf("GOOD %s\n  mates", t.c_str()); for (int h = 0; h < 4 * nv; h++) printf(" %d", mate[h]); puts(""); } }
}
void work(vector<Reg> &st, int left) {
    if (st.empty()) { if (left == 0) done(); return; }
    Reg r = st.back(); st.pop_back(); int L = r.size(), at = -1; for (int i = 0; i < L; i++) { if (at < 0 && r[i].s) at = i; }
    if (at < 0) { if (L % 3 == 0 && (L <= 6 || BIG)) work(st, left); st.push_back(r); return; }
    int other = 0; for (auto &q : st) other += least(q);
    P p = r[at]; int h = 4 * p.v + p.from;             // the first free half edge: where does it lead?
    // (a) to another free half edge of the same region
    for (int j = at; j < L; j++) for (int i = (j == at ? 1 : 0); i < r[j].s; i++) {
        P q = r[j]; int g = 4 * q.v + (q.from + i) % 4; Reg A, B;
        // the edge cuts the region: B lies between p (after h) and q (before g), A is the rest
        if (j == at) { B.push_back({p.v, (unsigned char)((p.from + 1) % 4), (unsigned char)(i - 1)}); A = r; A[at] = {p.v, p.from, 0}; A.insert(A.begin() + at + 1, {p.v, (unsigned char)((q.from + i + 1) % 4), (unsigned char)(q.s - i - 1)}); }
        else { B.push_back({p.v, (unsigned char)((p.from + 1) % 4), (unsigned char)(p.s - 1)}); for (int k = at + 1; k < j; k++) B.push_back(r[k]); B.push_back({q.v, q.from, (unsigned char)i});
            for (int k = 0; k < at; k++) A.push_back(r[k]); A.push_back({p.v, p.from, 0}); A.push_back({q.v, (unsigned char)((q.from + i + 1) % 4), (unsigned char)(q.s - i - 1)}); for (int k = j + 1; k < L; k++) A.push_back(r[k]); }
        int a = least(A), b = least(B); if (a + b + other > left || !closes(A) || !closes(B)) continue;
        mate[h] = g; mate[g] = h; st.push_back(A); st.push_back(B); work(st, left); st.pop_back(); st.pop_back();
    }
    // (b) to a new crossing
    if (left > other && nv < MV) { int z = nv++; Reg A(r.begin(), r.begin() + at); A.push_back({p.v, p.from, 0}); A.push_back({(unsigned char)z, 1, 3}); A.push_back({p.v, (unsigned char)((p.from + 1) % 4), (unsigned char)(p.s - 1)}); A.insert(A.end(), r.begin() + at + 1, r.end());
        if (least(A) + other <= left - 1) { mate[h] = 4 * z; mate[4 * z] = h; st.push_back(A); work(st, left - 1); st.pop_back(); } nv--; }
    st.push_back(r);
}
int main(int c, char **v) {
    N = atoi(v[1]); int vmax = atoi(v[2]); BIG = c > 3 ? atoi(v[3]) : 0; SHOW = c > 4 ? atoi(v[4]) : 0; octa(); Reg ring;
    for (int k = 0; k < N; k++) { int x = 3 * k, u = x + 1, y = x + 2, X = 3 * ((k + 1) % N); ring.push_back({(unsigned char)x, 1, 1}); ring.push_back({(unsigned char)u, 1, 1}); ring.push_back({(unsigned char)y, 1, 2});
        mate[4 * x + 2] = 4 * u; mate[4 * u] = 4 * x + 2; mate[4 * u + 2] = 4 * y; mate[4 * y] = 4 * u + 2; mate[4 * y + 3] = 4 * X; mate[4 * X] = 4 * y + 3; mate[4 * x + 3] = mate[4 * u + 3] = -1; }
    printf("%d-gon, ring of %d crossings, closes in the Borromean rings: %s\n", N, 3 * N, closes(ring) ? "yes" : "NO");
    int vmin = c > 5 ? atoi(v[5]) : 0; fflush(stdout); for (int V = vmin; V <= vmax; V++) { if ((V - least(ring)) % 3) continue; all = loops = wrong = good = 0; kinds.clear(); nv = 3 * N; vector<Reg> st{ring}; work(st, V);
        printf("V = %d: %lld fillings, %lld with wrong ends, %lld with a loop, %lld good\n", V, all, wrong, loops, good); int n = 0; for (auto &[t, m] : kinds) if (n++ < 6) printf("    %s x %lld\n", t.c_str(), m); fflush(stdout); }
}
