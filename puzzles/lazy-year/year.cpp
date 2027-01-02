// The laziest year: one solution for every day, from each morning to the next as little as possible, and from 31 December back to 1 January.
//  year POS pieces LEAP            fewest pieces that lie elsewhere the next day (sum over the year)
//  year POS moves  LEAP GRAPH      fewest steps of the graph (written by graph.cpp), the positions on the way may be any
#include <bits/stdc++.h>
#include <cassert>
#include <thread>
#include <atomic>
using namespace std; static const char NAME[9] = "LNPUVYZR"; typedef unsigned long long u64;
int main(int argc, char **argv) { ifstream in(argv[1]); vector<string> X; string s; while (in >> s) X.push_back(s); int N = X.size(); assert(N == 59787); string mode = argv[2]; int leap = atoi(argv[3]);
  const int len[12] = {31, 28 + leap, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31}; vector<vector<int>> day; vector<pair<int,int>> name; map<pair<int,int>, int> num; for (int m = 0; m < 12; m++) for (int d = 1; d <= len[m]; d++) { num[{m, d}] = day.size(); name.push_back({m, d}); day.push_back({}); }
  vector<array<u64, 8>> B(N); for (int i = 0; i < N; i++) { int m = -1, d = -1; B[i].fill(0); for (int k = 0; k < 43; k++) if (X[i][k] == '.') { if (k < 12) m = k; else d = k - 11; } else B[i][strchr(NAME, X[i][k]) - NAME] |= 1ull << k; auto it = num.find({m, d}); if (it != num.end()) day[it->second].push_back(i); }
  int D = day.size(); size_t lo = 999, hi = 0, all = 0; for (auto &v : day) lo = min(lo, v.size()), hi = max(hi, v.size()), all += v.size(); printf("days %d, solutions %zu, for a day from %zu to %zu\n", D, all, lo, hi);
  vector<vector<unsigned>> nb; if (mode == "moves") { nb.resize(N); FILE *f = fopen(argv[4], "rb"); for (auto &v : nb) { unsigned n; assert(fread(&n, 4, 1, f) == 1); v.resize(n); assert(fread(v.data(), 4, n, f) == n); } fclose(f); }
  const int INF = 1e9; vector<vector<vector<unsigned char>>> C(D); // price from a to b
  vector<vector<vector<int>>> step(D); { atomic<int> at(0); vector<thread> t; for (int w = 0; w < 14; w++) t.emplace_back([&] { vector<int> d(N, -1), q(N); for (;;) { int k = at++; if (k >= D) return; auto &A = day[k], &Z = day[(k + 1) % D]; step[k].assign(A.size(), vector<int>(Z.size(), INF)); for (size_t a = 0; a < A.size(); a++) { if (mode == "pieces") { for (size_t b = 0; b < Z.size(); b++) { int c = 0; for (int p = 0; p < 8; p++) c += B[A[a]][p] != B[Z[b]][p]; step[k][a][b] = c; } } else { int h = 0, n = 0; q[n++] = A[a]; d[A[a]] = 0; while (h < n) { int u = q[h++]; for (unsigned v : nb[u]) if (d[v] < 0) d[v] = d[u] + 1, q[n++] = v; } for (size_t b = 0; b < Z.size(); b++) if (d[Z[b]] >= 0) step[k][a][b] = d[Z[b]]; for (int i = 0; i < n; i++) d[q[i]] = -1; } } } }); for (auto &x : t) x.join(); }
  // cheapest step of every day by itself: a floor
  long floor = 0; map<int, int> f1; for (int k = 0; k < D; k++) { int m = INF; for (auto &r : step[k]) for (int c : r) m = min(m, c); floor += m; f1[m]++; } printf("floor (every night by itself): %ld;", floor); for (auto [c, n] : f1) printf(" %d nights of %d", n, c); puts("");
  // ring: for every solution of 1 January
  int best = INF, bs = -1; vector<int> res(day[0].size()); { atomic<int> at(0); vector<thread> t; for (int w = 0; w < 14; w++) t.emplace_back([&] { for (;;) { int a0 = at++; if (a0 >= (int)day[0].size()) return; vector<int> c(day[0].size(), INF); c[a0] = 0; for (int k = 0; k < D; k++) { vector<int> n(day[(k + 1) % D].size(), INF); for (size_t a = 0; a < c.size(); a++) if (c[a] < INF) for (size_t b = 0; b < n.size(); b++) if (step[k][a][b] < INF) n[b] = min(n[b], c[a] + step[k][a][b]); c = n; } res[a0] = c[a0]; } }); for (auto &x : t) x.join(); }
  for (size_t a = 0; a < res.size(); a++) if (res[a] < best) best = res[a], bs = a; printf("the year as a ring: %d (solutions of 1 January that reach it: %ld)\n", best, (long)count(res.begin(), res.end(), best));
  // one such year, ties: the one with the least sum of squares (no night with much work)
  typedef pair<long, long> P2; vector<vector<P2>> T(D + 1); vector<vector<int>> from(D + 1); T[0].assign(day[0].size(), {INF, 0}); T[0][bs] = {0, 0}; for (int k = 0; k < D; k++) { int Z = day[(k + 1) % D].size(); T[k+1].assign(Z, {INF, 0}); from[k+1].assign(Z, -1); for (size_t a = 0; a < T[k].size(); a++) if (T[k][a].first < INF) for (int b = 0; b < Z; b++) if (step[k][a][b] < INF) { long c = step[k][a][b]; P2 v = {T[k][a].first + c, T[k][a].second + c * c}; if (v < T[k+1][b]) T[k+1][b] = v, from[k+1][b] = a; } }
  vector<int> way(D + 1); way[D] = bs; for (int k = D; k > 0; k--) way[k-1] = from[k][way[k]]; assert(way[0] == bs); map<int, int> h; for (int k = 0; k < D; k++) h[step[k][way[k]][way[k+1]]]++; printf("one such year:"); for (auto [c, n] : h) printf(" %d nights of %d", n, c); puts("");
  if (argc > 5) { FILE *f = fopen(argv[5], "w"); for (int k = 0; k < D; k++) fprintf(f, "%02d-%02d %s %d\n", name[k].first + 1, name[k].second, X[day[k][way[k]]].c_str(), step[k][way[k]][way[k+1]]); fclose(f); }
}
