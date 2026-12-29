// ring11 ONE THREE WAYS OUT : rings the extent on eleven bells. ONE and THREE: arrangements on nine bells (nine.py), WAYS: from way11.py. Writes two bytes for each change to OUT (bit k-1 = swap k, low byte first). check11 knows only that file.
// A course is a pair of bells in places 1-2 and an arrangement on the nine others in places 3-11, each of its rows with both orders of the pair; the change to the next row takes swap 1 along or not, as the next way needs it. At a stretch the way of the join is rung, each of its 48 rows with both orders of places 10-11.
#include <algorithm>
#include <array>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <map>
#include <sstream>
#include <string>
#include <tuple>
#include <vector>
using namespace std; typedef array<signed char, 11> Row; typedef array<signed char, 9> Nine; typedef tuple<int, int, int> Place; // course, block, number of the row
static void die(const char *s) { fprintf(stderr, "%s\n", s); exit(1); }
struct Block { vector<int> ch; vector<Nine> row; };
static vector<Block> load(const char *name) {
    ifstream f(name); string l; getline(f, l); int B = atoi(l.c_str()); vector<Block> out(B); long all = 0;
    for (auto &b : out) { getline(f, l); { istringstream s(l); int x; Nine r; for (auto &c : r) { s >> x; c = x; } b.row = {r}; } getline(f, l); { istringstream s(l); int x; while (s >> x) b.ch.push_back(x); } getline(f, l);
        for (int m : b.ch) { Nine r = b.row.back(); for (int k = 0; k < 8; k++) if (m >> k & 1) swap(r[k], r[k+1]); b.row.push_back(r); } if (b.row.back() != b.row[0]) die("nine bells: not round"); b.row.pop_back(); all += b.ch.size(); }
    if (!f || all != 362880) die("nine bells: wrong number of rows"); return out; }
struct Way { Place from, to; Nine start; vector<int> js; };
int main(int argc, char **v) {
    if (argc < 5) die("ring11 ONE THREE WAYS OUT"); vector<vector<Block>> kind = {load(v[1]), load(v[2])}; ifstream t(v[3]); int C, W, x; t >> C; vector<int> kd(C); vector<Row> nm(C); for (int q = 0; q < C; q++) { t >> kd[q]; for (auto &c : nm[q]) { t >> x; c = x; } }
    t >> W; vector<Way> way(W); map<Place, int> at; for (int i = 0; i < W; i++) { Way &w = way[i]; int a, b, c, l; t >> a >> b >> c; w.from = {a, b, c}; t >> a >> b >> c; w.to = {a, b, c}; for (auto &c : w.start) { t >> x; c = x; } t >> l; w.js.resize(l); for (int &j : w.js) t >> j; if (!at.emplace(w.from, i).second) die("a stretch used twice"); } if (!t) die("bad input");
    auto row = [&](Place p, int o) { auto [q, b, i] = p; Row r; r[0] = nm[q][o]; r[1] = nm[q][1-o]; for (int k = 0; k < 9; k++) r[k+2] = nm[q][2+kind[kd[q]][b].row[i][k]]; return r; };
    FILE *out = fopen(v[4], "wb"); if (!out) die("can't write"); const long N = 39916800; long done = 0; vector<unsigned char> buf; Row r; auto after = [&](int m) { Row s = r; for (int k = 0; k < 10; k++) if (m >> k & 1) swap(s[k], s[k+1]); return s; };
    auto go = [&](int m) { buf.push_back(m & 255); buf.push_back(m >> 8); done++; if (buf.size() > 1 << 20) { fwrite(buf.data(), 1, buf.size(), out); buf.clear(); } r = after(m); };
    // start: course 0, block 0, at a row that is in no stretch in use
    Place p, p0; { int n = kind[kd[0]][0].ch.size(); vector<char> in(n, 0); for (auto &w : way) if (get<0>(w.from) == 0 && get<1>(w.from) == 0) for (int k = -20; k < 70; k++) in[(get<2>(w.from)+k+n)%n] = 1; int k = 0; while (k < n && in[k]) k++; if (k == n) die("no place to start"); p = p0 = {0, 0, k}; } Row r0 = row(p, 0); r = r0;
    while (true) { auto it = at.find(p);
        if (it != at.end()) { Way &w = way[it->second]; if (!equal(w.start.begin(), w.start.end(), r.begin())) die("a way begins with another row"); for (int j : w.js) { go(1 << 9); go(j); } go(1 << 9); auto [q, b, i] = w.to; int n = kind[kd[q]][b].ch.size(); p = {q, b, (i+47) % n};
            bool ok = false; for (int o : {0, 1}) { Row a = row(p, o); if (r == a) ok = true; swap(a[9], a[10]); if (r == a) ok = true; } if (!ok) die("a way ends with another row"); }
        else go(1);
        // on to the next row of the course; swap 1 (and after a way swap 10) may go along
        auto [q, b, i] = p; auto &B = kind[kd[q]][b]; int n = B.ch.size(), m = B.ch[i] << 2; Place z = {q, b, (i+1) % n}; Row a[2] = {row(z, 0), row(z, 1)}, want; bool fixed = false; auto jt = at.find(z); bool ok = false;
        for (int e : {0, 1}) for (int h : {0, 1 << 9}) { int g = m ^ h; if (ok || g & g << 1) continue; Row s = after(g | e); if (s != a[0] && s != a[1]) continue; if (jt != at.end()) { want = s; copy(way[jt->second].start.begin(), way[jt->second].start.end(), want.begin()); fixed = true; } else if (z == p0) { want = r0; fixed = true; } if (fixed && s != want) continue; go(g | e); ok = true; }
        if (!ok) die("no change leads on"); p = z; if (p == p0) break; if (done > N) die("too long"); }
    if (r != r0) die("not round"); fwrite(buf.data(), 1, buf.size(), out); fclose(out); printf("%ld changes\n", done); if (done != N) printf("NOT an extent: %ld rows are missing\n", N-done); }
