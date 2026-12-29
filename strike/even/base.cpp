// base PLACE_NOTATION_FILE : what the proof asks of the extent on ten bells, found from its changes alone (nothing of plan or construction). The file: one change per line, as a bit mask of swaps (bit 0 = places 1 and 2).
// Looks for ALL runs at both ends, forward in time, and then for the conditions (A), (B), (C) of README.md.
#include <algorithm>
#include <array>
#include <cstdio>
#include <fstream>
#include <map>
#include <set>
#include <string>
#include <vector>
using namespace std; typedef array<int, 10> Row; static const int N = 10, D = 8;
struct Run { long at; Row w0; };
static vector<Run> runs(const vector<Row> &R) { static const int W[16] = {2, 5, 4, 5, 2, 1, 5, 1, 2, 1, 4, 1, 2, 4, 1, 4}; long L = R.size(); vector<Run> out; auto r = [&](long i) -> const Row & { return R[i % L]; };
    for (long i = 0; i < L; i++) { Row q = r(i); bool ok = true; for (int g = 0; g < 17 && ok; g++) { if (g) for (int s = 0; s < 3; s++) if (W[g-1]>>s & 1) swap(q[6+s], q[7+s]); set<Row> d; for (int x = 0; x < D && ok; x++) { const Row &y = r(i+g*D+x); for (int k = 6; k < 10; k++) ok = ok && y[k] == q[k]; for (int k = 0; k < 6; k += 2) ok = ok && min(y[k], y[k+1]) == min(q[k], q[k+1]) && max(y[k], y[k+1]) == max(q[k], q[k+1]); d.insert(y); } ok = ok && d.size() == D; } if (ok) out.push_back({i, r(i)}); } return out; }
static string sorted(Row a) { for (int k = 0; k < 6; k += 2) if (a[k] > a[k+1]) swap(a[k], a[k+1]); string s; for (int x : a) s += char('0'+x); return s; }
int main(int, char **v) { ifstream f(v[1]); if (!f) { puts("no such file"); return 1; } vector<Row> R; Row r; for (int i = 0; i < N; i++) r[i] = i; int c; Row first = r; while (f >> c) { R.push_back(r); if (!c || (c & c<<1) || c >= 512) { puts("not a change"); return 1; } for (int s = 0; s < 9; s++) if (c>>s & 1) swap(r[s], r[s+1]); }
    { vector<Row> S = R; sort(S.begin(), S.end()); bool all = S.size() == 3628800 && unique(S.begin(), S.end()) == S.end() && r == first; long bad = 0; for (size_t i = 0; i < R.size(); i++) for (int d = 1; d <= D; d++) { const Row &a = R[i], &b = R[(i+d) % R.size()]; for (int k = 0; k < N; k++) if (a[k] != b[k]) { if (k+1 < N && a[k] == b[k+1] && a[k+1] == b[k]) k++; else { bad++; break; } } } printf("%zu rows, each once and back to the first: %s; pairs of rows at most %d changes apart that are not a legal change apart: %ld\n", R.size(), all ? "yes" : "NO", D, bad); if (!all || bad) return 1; }
    for (int back = 0; back < 2; back++) { vector<Row> A = R, B = R; for (auto &x : back ? A : B) reverse(x.begin(), x.end()); vector<Run> X = runs(A), Z = runs(B); set<int> quiet; for (auto &x : X) quiet.insert(x.w0[8]); bool apart = true; for (size_t i = 0; i+1 < X.size(); i++) apart = apart && X[i+1].at-X[i].at >= 17*D; if (X.size() > 1) apart = apart && X[0].at+(long)R.size()-X.back().at >= 17*D; printf("%s end: %zu runs, apart from each other: %s, %zu different quiet bells; other end: %zu runs\n", back ? "left" : "right", X.size(), apart ? "yes" : "NO", quiet.size(), Z.size()); if (quiet.size() < 10 || !apart || Z.empty()) continue;
        // (A), (B), (C): X_z for every bell z, X_* besides, Z; sigma, phi with rows that differ by their exchange
        long choices = 0; string ex; for (auto &z : Z) for (auto &g : X) { int g0 = z.w0[8]; bool in = false; for (int k = 6; k < 10; k++) in |= g.w0[k] == g0; if (in) continue; int sig = g.w0[8]; for (auto &a : X) if (a.w0[8] == sig && a.at != g.at) for (auto &b : X) { int phi = b.w0[8]; if (phi == sig || phi == g0 || b.at == g.at) continue; bool l4 = false; for (int k = 6; k < 10; k++) l4 |= g.w0[k] == phi; if (l4) continue; Row t = a.w0; for (int &x : t) x = x == sig ? phi : x == phi ? sig : x; if (sorted(t) != sorted(b.w0)) continue;
            map<int, int> left; for (auto &x : X) if (x.at != g.at) left[x.w0[8]]++; if (left.size() < 10) continue; choices++; if (ex.empty()) ex = "Z = "+sorted(z.w0)+", X_* = "+sorted(g.w0)+", X_sigma = "+sorted(a.w0)+", X_phi = "+sorted(b.w0); } }
        printf("   ready, (A) (B) (C): %ld choices, for example %s\n", choices, ex.c_str()); } }
