// best.cpp N : a hidden order of N bells; every guess is an order, too, and for every place one is told: right, or the hidden bell is higher, or lower.
// The best possible: smallest sum of rounds over all N! orders (so the average), and separately the smallest worst case. By trying everything.
// What is known at any time is an interval of bells for each place (cut to what can still happen); places with the same interval are alike, so a state is a sorted list of intervals.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <unordered_map>
#include <vector>
using namespace std; using u64 = uint64_t; int n;
struct Way { array<int8_t, 9> v; };
static u64 pack(const array<uint8_t, 9>& s) { u64 k = 0; for (int i = 0; i < n; i++) k = k << 7 | s[i]; return k; }   // interval = lo * 9 + hi
static void ways(const array<uint8_t, 9>& s, vector<Way>& out) { Way w{}; auto go = [&](auto&& f, int i, int used) -> void { if (i == n) { out.push_back(w); return; } for (int b = s[i] / 9; b <= s[i] % 9; b++) if (!(used >> b & 1)) { w.v[i] = b; f(f, i + 1, used | 1 << b); } }; go(go, 0, 0); }
struct Val { int sum, worst; }; unordered_map<u64, Val> memo; u64 looked = 0;
static array<uint8_t, 9> tight(const vector<const Way*>& ws) { array<uint8_t, 9> s{}; for (int i = 0; i < n; i++) { int lo = 9, hi = -1; for (auto w : ws) lo = min<int>(lo, w->v[i]), hi = max<int>(hi, w->v[i]); s[i] = lo * 9 + hi; } sort(s.begin(), s.begin() + n); return s; }
static int floorsum(int m) { return m <= 0 ? 0 : 2 * m - 1; }            // m orders left: at best one is found at once and the others in the next round
static Val solve(const array<uint8_t, 9>& s) {
  u64 key = pack(s); if (auto it = memo.find(key); it != memo.end()) return it->second; vector<Way> W; ways(s, W); int m = W.size(); if (!m) { puts("empty state"); exit(1); }
  if (m == 1) return memo[key] = {1, 1}; if (m == 2) return memo[key] = {3, 2};
  Val best{1 << 30, 1 << 30}; array<int8_t, 9> g{}; vector<array<int8_t, 9>> guesses; vector<u64> seen; 
  auto go = [&](auto&& f, int i, int used, u64 sig) -> void {             // guesses that tell the same are tried once: a bell outside the interval, or at places that are alike in another order
    if (i == n) { seen.push_back(sig); guesses.push_back(g); return; }
    bool out = false; for (int b = 0; b < n; b++) if (!(used >> b & 1)) { bool in = b >= s[i] / 9 && b <= s[i] % 9; if (!in) { if (out) { /* which useless bell matters for the others, so all are kept here and sorted out by the signature */ } out = true; } int code = in ? b + 1 : 0; if (i && s[i] == s[i - 1] && code < (int)(sig % 10)) continue; g[i] = b; f(f, i + 1, used | 1 << b, sig * 10 + code); } };
  go(go, 0, 0, 0); vector<int> ord(guesses.size()); for (size_t i = 0; i < ord.size(); i++) ord[i] = i; sort(ord.begin(), ord.end(), [&](int a, int b) { return seen[a] < seen[b]; }); ord.erase(unique(ord.begin(), ord.end(), [&](int a, int b) { return seen[a] == seen[b]; }), ord.end());
  struct Cand { int low, parts, idx; }; vector<Cand> cs; vector<uint32_t> code(m); vector<uint32_t> tmp(m); int all = 0; for (int i = 0; i < n; i++) all = all * 3 + 1;
  for (int o : ord) { auto& q = guesses[o]; for (int k = 0; k < m; k++) { uint32_t c = 0; for (int i = 0; i < n; i++) c = c * 3 + (W[k].v[i] > q[i] ? 2 : W[k].v[i] == q[i] ? 1 : 0); code[k] = c; } tmp = code; sort(tmp.begin(), tmp.end()); int low = m, parts = 0; for (int i = 0; i < m;) { int j = i; while (j < m && tmp[j] == tmp[i]) j++; if ((int)tmp[i] != all) low += floorsum(j - i); parts++; i = j; } cs.push_back({low, parts, o}); looked += m; }
  sort(cs.begin(), cs.end(), [](const Cand& a, const Cand& b) { return a.low < b.low; });
  vector<int> id(m);
  for (auto& c : cs) { if (c.parts == 1) continue; bool canSum = c.low < best.sum, canWorst = best.worst > 2; if (!canSum && !canWorst) break;
    auto& q = guesses[c.idx]; for (int k = 0; k < m; k++) { uint32_t x = 0; for (int i = 0; i < n; i++) x = x * 3 + (W[k].v[i] > q[i] ? 2 : W[k].v[i] == q[i] ? 1 : 0); code[k] = x; id[k] = k; } sort(id.begin(), id.end(), [&](int a, int b) { return code[a] < code[b]; });
    int sum = c.low, worst = 1; bool ok = true; vector<pair<int, int>> blocks; for (int i = 0; i < m;) { int j = i; while (j < m && code[id[j]] == code[id[i]]) j++; if ((int)code[id[i]] != all) blocks.push_back({i, j}); i = j; } sort(blocks.begin(), blocks.end(), [](auto a, auto b) { return a.second - a.first > b.second - b.first; });
    for (auto [i, j] : blocks) { vector<const Way*> ws; for (int k = i; k < j; k++) ws.push_back(&W[id[k]]); Val v = solve(tight(ws)); sum += v.sum - floorsum(j - i); worst = max(worst, 1 + v.worst); if (sum >= best.sum && worst >= best.worst) { ok = false; break; } }
    if (ok) { best.sum = min(best.sum, sum); best.worst = min(best.worst, worst); } }
  return memo[key] = best;
}
int main(int c, char** v) { n = atoi(v[1]); array<uint8_t, 9> s{}; for (int i = 0; i < n; i++) s[i] = n - 1; Val r = solve(s); double f = 1; for (int i = 2; i <= n; i++) f *= i; printf("%d bells: sum %d, average %.4f, worst case %d | states %zu, looked %.2e\n", n, r.sum, r.sum / f, r.worst, memo.size(), (double)looked); }
