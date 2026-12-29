// parts PARTEND [CALLS] [THREADS] : all extents of Shipway Minor in equal parts with this part end (its order must be 3 or 5: a part has as many quick eights as slow ones, and there are 45 of each). CALLS: letters from p = 36 (plain), b = 34, s = 3456 and
// x = extremes (56 in the middle of a slow eight). Complete search, no equations and no tricks: ring on from every possible first row of a quick eight, rows that differ by the part end count as the same, turn back when a row comes again or when
// some set of eight rows can no longer be rung. Prints the number of steps and of parts found, and the first one.
#include <algorithm>
#include <atomic>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <mutex>
#include <string>
#include <thread>
#include <vector>
using namespace std;
typedef string Row; static Row change(Row r, const char *pl) { for (int i = 0; i < 6; ) if (strchr(pl, '1'+i)) i++; else { swap(r[i], r[i+1]); i += 2; } return r; }
static int M, LEN; static bool use[4]; struct Way { vector<int> cls; int end[3], turn[3]; }; static vector<Way> quick, slow, extreme; static atomic<long> steps{0}, found{0}; static mutex mx;
struct Search { vector<char> seen; string word; long n = 0; int start;
    void go(int r, int turn, int depth, int order) { n++; if (depth == LEN) { if (r == start && turn % order) { found++; lock_guard<mutex> g(mx); if (found == 1) printf("%s\n", word.c_str()); } return; }
        for (int ex = 0; ex < 2; ex++) { if (ex && (!use[3] || depth % 2 == 0)) continue; const Way &w = depth % 2 == 0 ? quick[r] : ex ? extreme[r] : slow[r]; int k = 0; while (k < 8 && !seen[w.cls[k]]) seen[w.cls[k++]] = 1; if (k == 8) for (int c = 0; c < 3; c++) if (use[c] && (depth+1 == LEN || !seen[w.end[c]])) { word += ex ? "PBS"[c] : "pbs"[c]; go(w.end[c], turn+w.turn[c], depth+1, order); word.pop_back(); } while (k--) seen[w.cls[k]] = 0; } } };
int main(int argc, char **v) {
    if (argc < 2) return 1; string calls = argc > 2 ? v[2] : "pbsx"; for (int i = 0; i < 4; i++) use[i] = calls.find("pbsx"[i]) != string::npos; int threads = argc > 3 ? atoi(v[3]) : 4; Row g = v[1], h = "123456"; vector<Row> G; auto act = [](const Row &a, Row x) { for (char &c : x) c = a[c-'1']; return x; }; do { G.push_back(h); h = act(g, h); } while (h != "123456"); int p = G.size(); if (p != 3 && p != 5) { puts("order 3 or 5"); return 1; }
    map<Row, pair<int, int>> id; vector<Row> rep; Row r = "123456"; do if (!id.count(r)) { for (int k = 0; k < p; k++) id[act(G[k], r)] = {(int)rep.size(), k}; rep.push_back(r); } while (next_permutation(r.begin(), r.end())); M = rep.size(); LEN = 90/p;
    const char *Q[] = {"", "14", "", "14", "", "14", ""}, *S[] = {"14", "", "14", "", "14", "", "14"}, *X[] = {"14", "", "14", "56", "14", "", "14"}, *E[] = {"36", "34", "3456"};
    auto make = [&](const char **w) { vector<Way> all; for (Row x : rep) { Way y; for (int i = 0; i < 8; i++) { y.cls.push_back(id[x].first); if (i < 7) x = change(x, w[i]); } for (int c = 0; c < 3; c++) { auto q = id[change(x, E[c])]; y.end[c] = q.first; y.turn[c] = q.second; } all.push_back(y); } return all; }; quick = make(Q); slow = make(S); extreme = make(X);
    atomic<int> at{0}; vector<thread> th; for (int t = 0; t < threads; t++) th.emplace_back([&]() { while (true) { int s = at++; if (s >= M) return; Search z; z.seen.assign(M, 0); z.start = s; z.go(s, 0, 0, p); steps += z.n; } }); for (auto &t : th) t.join();
    printf("part end %s, %d parts, calls %s: %ld steps, %ld found\n", g.c_str(), p, calls.c_str(), steps.load(), found.load()); }
