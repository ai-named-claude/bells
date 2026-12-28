// places LIMIT PROBES | places LIMIT 0 [THREADS] : all ways to place the plain leads (the set P of README.md) for which the lower bound on the number of bobs is at most LIMIT.
//   TENS=1 in the environment: only P made of whole tens.  ALONE=1: only P with at least one five whose mirror five is not in P. Together that is everything.  ONCE=1: count only once, before the settled exchanges are made (a weaker bound, as a control).
//   WIDE=n: how many fives are tried before one is chosen (only for speed).
// The unknowns are the 144 fives. Once P is chosen, what stands at every other joint is settled, except where all four ends z, S(z), T(z), U(z) are free: there two singles stand, or two bobs instead. Put singles at all of these. Then
//   forced = the bobs that P itself makes necessary,  wrong = pieces between two plain leads that would both be left (LL) or both be entered (AA) by them,  good = round blocks without a wrong piece.
// The two bobs of one four can mend two wrong pieces, or join two blocks. So the bound is forced + 2*max(LL, AA) + 2*good (less 2 if nothing is wrong), and also forced + 2*(number of fours that are the only single of a wrong piece + half of the
// wrong pieces and good blocks that these don't touch). Those fours are settled: they get their bobs, and everything is counted again, until nothing more is settled. README.md says why. Goes through the fives, always one that raises the bound; a
// value that lifts it over LIMIT is out. Cases: P holds two fives in a certain relation (up to the names of the bells), and none of the earlier relations. Rounds lies in P: rename the bells. Prints every P found, as the first rows of its fives;
// how far it is goes to the error output. PROBES > 0: only estimates the size of the search (Knuth; it can be far off).
#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <mutex>
#include <random>
#include <set>
#include <string>
#include <thread>
#include <vector>
using namespace std;
typedef string Row;
static Row change(Row r, const string &pl) { for (int i = 0; i < 7; ) { if (pl.find('1'+i) != string::npos) i++; else { swap(r[i], r[i+1]); i += 2; } } return r; }
static const int N = 720; static vector<int> ends[180], ban[144]; static int four[N], five[N], FU[N], FS[N], FT[N], U[N], toPL[N], toPB[N], toS[N], toB[N], LIMIT; static vector<Row> rows; static int mir[144]; static bool TENS, LONE, ONCE; static vector<int> nbU[144], near4[144]; static vector<Row> first;
struct State { signed char v[144]; };
static inline int kind(const signed char *v, int x) { int z = v[five[x]], u = v[FU[x]]; if (z == 1) return 1; if (u == 1) return 2; if (z < 0 || u < 0) return -1; int s = v[FS[x]], t = v[FT[x]]; if (s == 1 || t == 1) return 4; if (s < 0 || t < 0) return -1; return 3; }   // 1 left with a plain lead, 2 entered from one, 3 single, 4 bob that is forced
static int bound(const signed char *v) {
    // kinds of all ends; walks through every stretch that is known; numbers the wrong pieces and the good blocks; which of them does a four touch?
    static thread_local unsigned stamp = 0; static thread_local unsigned seen[N]; static thread_local signed char k[N]; static thread_local int id[N]; int forced = 0, made = 0, best = 0;
    for (int x = 0; x < N; x++) { k[x] = kind(v, x); forced += k[x] == 4; } forced /= 2;
    while (true) { stamp++; int LL = 0, AA = 0, good = 0, H = 0; fill(id, id+N, -1);
    static thread_local int path[2*N+4]; static thread_local bool one[N]; int n;
    for (int a = 0; a < N; a++) { if (seen[a] == stamp) continue;
        int b = a; bool closed = false; while (true) { int q = k[b]; if (q < 0) break; int y = q == 1 ? toPL[b] : q == 2 ? toPB[b] : q == 3 ? toS[b] : toB[b]; b = U[y]; if (b == a) { closed = true; break; } }     // back to the beginning of the stretch: its first trip is entered at b
        n = 0; int x = b; do { int u = U[x]; seen[x] = seen[u] = stamp; path[n++] = u; int q = k[u]; if (q < 0) break; x = q == 1 ? toPL[u] : q == 2 ? toPB[u] : q == 3 ? toS[u] : toB[u]; } while (x != b);
        if (closed) { int p0 = -1; for (int i = 0; i < n; i++) if (k[path[i]] <= 2) { p0 = i; break; } if (p0 < 0) { good++; one[H] = false; for (int i = 0; i < n; i++) if (k[path[i]] == 3) id[path[i]] = id[toS[path[i]]] = H; H++; continue; } rotate(path, path+p0, path+n); path[n++] = path[0]; }
        int last = -1; bool turn = false; for (int i = 0; i < n; i++) { int q = k[path[i]]; if (q == 1 || q == 2) { if (last >= 0 && k[path[last]] != q) { turn = true; (q == 2 ? AA : LL)++; int s = 0; for (int l = last+1; l < i; l++) if (k[path[l]] == 3) id[path[l]] = id[toS[path[l]]] = H, s++; one[H++] = s == 1; if (!s) return 999; } last = i; } }
        if (closed && !turn) { good++; one[H] = false; for (int i = 0; i+1 < n; i++) if (k[path[i]] == 3) id[path[i]] = id[toS[path[i]]] = H; H++; } }
    int t = max(LL, AA), r = 2*t+2*good-(t ? 0 : 2);
    // every wrong piece must be mended at one of its singles, by the two bobs of that four, and every good block joined. A four touches two of them at most. Where a wrong piece has one single, that four is settled
    int must = 0, left = H; static thread_local unsigned done[N]; static thread_local int fs[N]; static thread_local int now[180]; for (int u = 0; u < N; u++) if (id[u] >= 0 && one[id[u]] && fs[four[u]] != (int)stamp) { fs[four[u]] = stamp; now[must++] = four[u]; for (int e : ends[four[u]]) if (id[e] >= 0 && done[id[e]] != stamp) done[id[e]] = stamp, left--; }
    if (H > 1 || t) r = max(r, 2*(must+(left+1)/2)); best = max(best, forced+2*made+r); if (!must || best > LIMIT || ONCE) return best;
    made += must; for (int i = 0; i < must; i++) for (int e : ends[now[i]]) k[e] = 5; } }                          // the settled fours get their bobs, and everything is counted again
static vector<int> lone[144], enol[144];                                   // lone[c]: not in P together with c if c is alone (its mirror five not in P); enol: the same from the other side
static bool put(State &s, int c, int val);
static bool rule(State &s, int c) { if (lone[c].empty()) return true; int m = s.v[mir[c]]; if (s.v[c] == 0 || m == 1) return true;
    if (s.v[c] == 1 && m == 0) { for (int d : lone[c]) if (!put(s, d, 0)) return false; return true; }
    if (s.v[c] == 1 || m == 0) for (int d : lone[c]) if (s.v[d] == 1) return s.v[c] == 1 ? put(s, mir[c], 1) : put(s, c, 0);
    return true; }
static bool put(State &s, int c, int val) {
    if (s.v[c] >= 0) return s.v[c] == val; s.v[c] = val; if (val) for (auto *l : {&nbU[c], &ban[c]}) for (int d : *l) { if (s.v[d] == 1) return false; if (s.v[d] < 0 && !put(s, d, 0)) return false; }
    if (TENS && s.v[mir[c]] != val) { if (s.v[mir[c]] >= 0) return false; return put(s, mir[c], val); }
    if (!rule(s, c) || !rule(s, mir[c])) return false; if (val) for (int e : enol[c]) if (!rule(s, e)) return false; return true; }
static mutex mx; static atomic<long> nodes, finds; static set<string> out;
static int WIDE = 12;
static bool settle(State &s, int &best) {                                  // draws the conclusions; false = nothing is left. best = the five to branch on, -1 = complete
    while (true) { if (bound(s.v) > LIMIT) return false; best = -1; int score = -1000000000; bool again = false; vector<pair<int, int>> cand;
        for (int c = 0; c < 144; c++) if (s.v[c] < 0) { int kn = 0; for (int d : near4[c]) kn += s.v[d] >= 0 ? 1+3*(s.v[d] == 1) : 0; cand.push_back({-kn, c}); } if (cand.empty()) return true; sort(cand.begin(), cand.end()); if ((int)cand.size() > WIDE) cand.resize(WIDE);
        for (auto &p : cand) { int c = p.second; if (s.v[c] >= 0) continue; State a = s, b = s; int x = put(a, c, 0) ? bound(a.v) : 999, y = put(b, c, 1) ? bound(b.v) : 999; bool na = x > LIMIT, nb = y > LIMIT; if (na && nb) return false; if (na) { s = b; again = true; continue; } if (nb) { s = a; again = true; continue; }
            int sc = (min(x, y)*3+max(x, y))*1000-p.first; if (sc > score) score = sc, best = c; }
        if (!again) return true; } }
static void found(const State &s) { string t; int k = 0; for (int c = 0; c < 144; c++) if (s.v[c] == 1) t += (k++ ? "," : "")+first[c]; lock_guard<mutex> g(mx); finds++; if (out.insert(t).second) { printf("P %d fives, bound %d: %s\n", k, bound(s.v), t.c_str()); fflush(stdout); } }
static void go(State s) { nodes++; int c; if (!settle(s, c)) return; if (c < 0) { found(s); return; } for (int val : {1, 0}) { State a = s; if (put(a, c, val)) go(a); } }
int main(int n, char **v) {
    if (n < 3) return 1; LIMIT = atoi(v[1]); if (getenv("WIDE")) WIDE = atoi(getenv("WIDE")); int probes = atoi(v[2]); map<Row, int> id; Row r = "1234567"; do { id[r] = rows.size(); rows.push_back(r); } while (next_permutation(r.begin()+1, r.end())); vector<int> R(N), Ri(N), S(N), T(N);
    for (int i = 0; i < N; i++) R[i] = id.at(change(change(rows[i], "7"), "3")), S[i] = id.at(change(rows[i], "123")), U[i] = id.at(change(rows[i], "1")); for (int i = 0; i < N; i++) Ri[R[i]] = i, T[i] = S[U[i]]; fill(five, five+N, -1);
    for (int i = 0; i < N; i++) if (five[i] < 0) { for (int k = 0, x = i; k < 5; k++, x = R[x]) five[x] = first.size(); first.push_back(rows[i]); } if (first.size() != 144) return 1;
    for (int x = 0; x < N; x++) { int z = R[x]; FU[x] = five[U[z]]; FS[x] = five[S[z]]; FT[x] = five[T[z]]; toPL[x] = Ri[U[x]]; toPB[x] = U[z]; toS[x] = Ri[S[z]]; toB[x] = Ri[U[z]]; nbU[five[x]].push_back(five[U[x]]); for (int d : {FU[x], FS[x], FT[x]}) near4[five[x]].push_back(d); }
    { map<int, int> m; for (int x = 0; x < N; x++) { int z = R[x], q = min(min(z, S[z]), min(U[z], T[z])); if (!m.count(q)) { int k = m.size(); m[q] = k; } four[x] = m[q]; ends[four[x]].push_back(x); } if (m.size() != 180) return 1; }
    for (int c = 0; c < 144; c++) { sort(near4[c].begin(), near4[c].end()); near4[c].erase(unique(near4[c].begin(), near4[c].end()), near4[c].end()); }
    for (int i = 0; i < N; i++) mir[five[i]] = five[S[i]]; TENS = getenv("TENS"); LONE = getenv("ALONE"); ONCE = getenv("ONCE"); State s; fill(s.v, s.v+144, -1); if (!put(s, 0, 1)) return 1; if (getenv("ALONE") && !put(s, mir[0], 0)) return 1;                                                                     // some lead is plain; rename the bells so that rounds lies in P
    if (n > 4) { string t = v[4]; State q; fill(q.v, q.v+144, 0); for (size_t i = 0; i+7 <= t.size(); i += 8) q.v[five[id.at(t.substr(i, 7))]] = 1; printf("bound %d\n", bound(q.v)); return 0; }
    if (probes > 0) { mt19937 g(1); double sum = 0, sq = 0; int deep = 0; for (int p = 0; p < probes; p++) { State a = s; double w = 1, tot = 1; int d = 0; while (true) { int c; if (!settle(a, c) || c < 0) break; vector<State> kids; for (int val : {1, 0}) { State b = a; if (put(b, c, val)) kids.push_back(b); } w *= kids.size(); tot += w; a = kids[g() % kids.size()]; d++; } deep = max(deep, d); sum += tot; sq += tot*tot; } printf("limit %d: about %.3g nodes, +- %.2g, deepest %d\n", LIMIT, sum/probes, sqrt(max(0., sq/probes-sum/probes*sum/probes)/probes), deep); return 0; }
    // cases: P holds two fives (tens) in a certain relation, or none are in that relation anywhere. Two pairs are in the same relation if renaming the bells takes one to the other
    auto ren = [&](const Row &x, const Row &a) { Row back = a, y = x; for (int i = 0; i < 7; i++) back[a[i]-'1'] = '1'+i; for (char &c : y) c = back[c-'1']; return y; };
    auto rel = [&](int c, int d) { int best = 999; for (int k = 0; k < (LONE ? 1 : 2); k++) { int p = k ? d : c, q = k ? c : d; for (int x = 0; x < N; x++) if (five[x] == p || (TENS && five[x] == mir[p])) { int y = five[id.at(ren(first[q], rows[x]))]; if (TENS) y = min(y, mir[y]); best = min(best, y); } } return best; };
    map<int, vector<int>> kinds; vector<vector<int>> relation(144, vector<int>(144, -1)); for (int c = 0; c < 144; c++) for (int d = 0; d < 144; d++) if (c != d && !(TENS && d == mir[c])) relation[c][d] = rel(c, d); for (int d = 0; d < 144; d++) if (relation[0][d] >= 0 && s.v[d] < 0) kinds[relation[0][d]].push_back(d);
    auto close = [&](int c, int d) { set<int> a, b; for (int e : {c, TENS ? mir[c] : c}) for (int q : near4[e]) for (int w : near4[q]) a.insert(w); for (int e : {d, TENS ? mir[d] : d}) for (int q : near4[e]) for (int w : near4[q]) b.insert(w); int m = 0; for (int x : a) m += b.count(x); return m; };
    vector<pair<int, int>> order; for (auto &p : kinds) order.push_back({-close(0, p.second[0]), p.first}); sort(order.begin(), order.end()); if (LONE) { int q = relation[0][five[T[0]]]; for (auto &p : order) if (p.second == q) p.first = -1000; sort(order.begin(), order.end()); } order.push_back({0, -2});
    int nt = n > 3 ? atoi(v[3]) : 8; for (size_t cs = 0; cs < order.size(); cs++) { int r = order[cs].second; State root = s; long before = nodes; bool ok = true; for (int c = 0; c < 144; c++) { if (root.v[c] == 1) for (int d : ban[c]) ok = ok && put(root, d, 0); ok = ok && rule(root, c); } if (r >= 0) ok = ok && put(root, kinds[r][0], 1); if (!ok) { fprintf(stderr, "case %zu: nothing\n", cs); }
        vector<State> front; if (ok) front.push_back(root); while (front.size() && front.size() < 1500) { vector<State> nx; for (auto &a : front) { nodes++; int c; State b = a; if (!settle(b, c)) continue; if (c < 0) { found(b); continue; } for (int val : {1, 0}) { State k = b; if (put(k, c, val)) nx.push_back(k); } } front = nx; }
        { mt19937 rnd(1); shuffle(front.begin(), front.end(), rnd); } atomic<size_t> at{0}; vector<thread> th; for (int k = 0; k < nt; k++) th.emplace_back([&]() { while (true) { size_t i = at++; if (i >= front.size()) return; go(front[i]); if (i % 50 == 0) fprintf(stderr, "case %zu: %zu of %zu, %ld nodes\n", cs+1, i, front.size(), nodes.load()); } }); for (auto &t : th) t.join();
        printf("case %zu of %zu: %ld nodes, %zu different P so far\n", cs+1, order.size(), nodes.load()-before, out.size()); fflush(stdout); if (r >= 0) for (int c = 0; c < 144; c++) for (int d = 0; d < 144; d++) if (c != d && relation[c][d] == r) { if (LONE) lone[c].push_back(d), enol[d].push_back(c); else ban[c].push_back(d); } }
    printf("limit %d%s%s: complete, %ld nodes, %zu different P\n", LIMIT, TENS ? ", tens" : "", LONE ? ", with a five alone" : "", nodes.load(), out.size()); }
