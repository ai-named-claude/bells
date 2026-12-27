// Which tunes fit together, and which fit themselves a few bars later (rounds)?
// The measure is fit.py's; "check" prints single values so that both programs can be compared.
// g++ -O2 -std=c++20 -pthread search.cpp -o search
// search rounds TABLE TUNES > out ; search pairs TABLE TUNES THREADS MINSCORE [RUBS] > out ; search check TABLE TUNES A B TRANS LAG
#include <algorithm>
#include <atomic>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <mutex>
#include <sstream>
#include <string>
#include <thread>
#include <vector>
using namespace std;
const int U = 48;
double W[12][3][2][2], WPAR;
struct Note { int on, dur, midi, smooth; };
struct Tune { string id; int num, den, pick, end; vector<Note> v; };
vector<Tune> T;
struct Res { double score = 0, worst = 0; int clash = 0, uni = 0, n = 0, lock = 0, moves = 0; };

int strength(int t, int num, int den) {          // t counted from a bar line
    int bar = 4 * U * num / den, beat = 4 * U / den;
    if ((den == 8 && num % 3 == 0) || (den == 4 && (num == 6 || num == 9))) beat = 4 * U * 3 / den;
    int p = ((t % bar) + bar) % bar;
    if (p == 0 || (2 * p == bar && (num == 4 || num == 6 || num == 12 || num == 8))) return 2;
    return p % beat == 0 ? 1 : 0;
}
void marks(vector<Note>& v) {
    for (size_t i = 0; i < v.size(); i++) {
        v[i].smooth = 0;
        if (i && i + 1 < v.size()) {
            int a = abs(v[i - 1].midi - v[i].midi), b = abs(v[i + 1].midi - v[i].midi);
            v[i].smooth = a > 0 && a <= 2 && b > 0 && b <= 2;
        }
    }
}
// a and b in the same time, bar lines at bar0 + k bars; b sounds tr half tones and sh steps higher and later
Res fit(const vector<Note>& a, const vector<Note>& b, int tr, int sh, int num, int den, int bar0, int lo, int hi, double stop) {
    Res r; size_t ia = 0, ib = 0; bool have = false; int pic = 0, px = 0, py = 0;
    int bar = 4 * U * num / den; double sum = 0, barsum = 0; int curbar = -1000000; r.worst = 0;
    size_t na = a.size(), nb = b.size();
    size_t ja = lower_bound(a.begin(), a.end(), lo, [](const Note& x, int t) { return x.on < t; }) - a.begin();
    size_t jb = lower_bound(b.begin(), b.end(), lo - sh, [](const Note& x, int t) { return x.on < t; }) - b.begin();
    ia = ja ? ja - 1 : 0; ib = jb ? jb - 1 : 0;
    while (true) {
        int ta = ja < na ? a[ja].on : 1 << 30, tb = jb < nb ? b[jb].on + sh : 1 << 30, t = min(ta, tb);
        if (t >= hi) break;
        if (ta == t) ia = ja++;
        if (tb == t) ib = jb++;
        const Note &x = a[ia], &y = b[ib]; int yo = y.on + sh, ym = y.midi + tr;
        if (!(x.on <= t && t < x.on + x.dur && yo <= t && t < yo + y.dur)) { have = false; continue; }
        bool ha = x.on == t, hb = yo == t;
        int sm = (ha && x.smooth) || (hb && y.smooth), d = abs(x.midi - ym), ic = d % 12;
        bool par = have && ha && hb && (ic == 0 || ic == 7) && pic == ic && px != x.midi && py != ym && (long)(x.midi - px) * (ym - py) > 0;
        if (have && (ha || hb)) {                    // both have moved since the last moment, together and by (nearly) the same step?
            if (px != x.midi || py != ym) { r.moves++; if ((long)(x.midi - px) * (ym - py) > 0 && abs((x.midi - px) - (ym - py)) <= 1) r.lock++; }
        }
        double w = W[ic][strength(t - bar0, num, den)][ha && hb][sm];
        int k = (t - bar0 + 1000 * bar) / bar;
        if (k != curbar) { r.worst = min(r.worst, barsum); barsum = 0; curbar = k; }
        barsum += w; sum += w + (par ? WPAR : 0); r.n++; r.uni += ic == 0; r.clash += w < -1.5;
        have = true; pic = ic; px = x.midi; py = ym;
        if (r.clash > stop) { r.score = -99; return r; }
    }
    r.worst = min(r.worst, barsum);
    r.score = sum / max(1, r.n);                // the average over all moments
    return r;
}
vector<Note> endless(const Tune& t, int from, int to) {      // the tune sung again and again, steps from..to
    vector<Note> o;
    for (int k = -4; k <= 8; k++) for (auto n : t.v) { n.on += k * t.end; if (n.on + n.dur > from && n.on < to) o.push_back(n); }
    marks(o); return o;
}
int main(int c, char** v) {
    if (c < 4) return 1;
    string mode = v[1]; { ifstream f(v[2]); string l; int ic, s, h, m; double w; int n = 0;
        while (getline(f, l)) { istringstream i(l); if (l[0] == 'p') { string q; i >> q >> WPAR; } else if (i >> ic >> s >> h >> m >> w) { W[ic][s][h][m] = w; n++; } }
        if (n != 144) { fprintf(stderr, "table: %d\n", n); return 1; } }
    { ifstream f(v[3]); string l; while (getline(f, l)) { istringstream i(l); Tune t; int n; i >> t.id >> t.num >> t.den >> t.pick >> t.end >> n; for (int k = 0; k < n; k++) { Note x; i >> x.on >> x.dur >> x.midi; x.smooth = 0; t.v.push_back(x); } if (!i) { fprintf(stderr, "tune %s\n", t.id.c_str()); return 1; } marks(t.v); T.push_back(t); } }
    if (mode == "rounds") {
        for (auto& t : T) {
            int bar = 4 * U * t.num / t.den; if (t.end % bar) continue;
            auto a = endless(t, -2 * t.end, 2 * t.end);
            for (int lag = bar / 2; lag <= t.end / 2; lag += bar / 2) {
                Res r = fit(a, a, 0, lag, t.num, t.den, t.pick, 0, t.end, 1e9);
                printf("%s\t%d\t%d\t%.4f\t%.3f\t%d\t%d\t%d\t%d\t%d\n", t.id.c_str(), lag * 2 / bar, t.end * 2 / bar, r.score, r.worst, r.clash, r.uni, r.n, r.lock, r.moves);
            }
        }
    } else if (mode == "check") {
        int A = atoi(v[4]), B = atoi(v[5]), tr = atoi(v[6]), sh = atoi(v[7]);
        Res r = fit(T[A].v, T[B].v, tr, sh, T[A].num, T[A].den, T[A].pick, max(0, sh), min(T[A].end, T[B].end + sh), 1e9);
        printf("%.6f %d %d %d\n", r.score, r.clash, r.uni, r.n);
    } else if (mode == "pairs") {
        int nt = atoi(v[4]); double mins = atof(v[5]), rubs = c > 6 ? atof(v[6]) : 0.13;  // a position with more rubs in a quarter note than this is given up at once
         atomic<int> next{0}; mutex mu; vector<thread> th; atomic<long> tried{0};
        // a tune may be sung at half or double speed, and the shorter one twice or four times
        for (int q = 0; q < nt; q++) th.emplace_back([&] {
            int i; string buf; char line[400];
            while ((i = next++) < (int)T.size()) {
                const Tune& A = T[i]; int bar = 4 * U * A.num / A.den, la = A.end;
                for (int j = 0; j < (int)T.size(); j++) for (int sp = -1; sp <= 1; sp++) {
                    if (j == i || (sp == 0 && j < i)) continue;
                    if (sp < 0) continue;                       // half speed of j is double speed of i, found the other way round
                    const Tune& B0 = T[j]; Tune B = B0;
                    if (sp == 1) { if (A.v[0].on < 0) continue; for (auto& n : B.v) { n.on *= 2; n.dur *= 2; } B.pick *= 2; B.end *= 2; }
                    int bb = 4 * U * B.num / B.den * (sp == 1 ? 2 : 1);
                    // the same kind of bar: equal length, or one is two of the other in even time
                    bool ca = (A.den == 8 && A.num % 3 == 0) || (A.den == 4 && (A.num == 6 || A.num == 9)), cb = (B.den == 8 && B.num % 3 == 0) || (B.den == 4 && (B.num == 6 || B.num == 9));
                    if (ca != cb) continue;
                    if (!(bb == bar || (bb == 2 * bar && A.num % 3) || (2 * bb == bar && B.num % 3 && A.num % 3))) continue;
                    int lb = B.end, L = max(la, lb), S = min(la, lb);
                    if (!(L == S || L == 2 * S || L == 4 * S)) continue;
                    vector<Note> a = A.v, b = B.v;
                    if (la < L) { a = endless(A, 0, L); } if (lb < L) { b = endless(B, 0, L); }
                    marks(a); marks(b);
                    int sh = A.pick - B.pick;                   // first bar lines together
                    int num = bb > bar ? B.num : A.num, den = bb > bar ? (sp == 1 ? B.den / 2 : B.den) : A.den;
                    if (den == 0) continue;
                    for (int tr = -6; tr < 6; tr++) {
                        int lo = max(0, sh), hi = min(L, L + sh);
                        Res r = fit(a, b, tr, sh, num, den, A.pick, lo, hi, rubs * (hi - lo) / U);
                        tried++;
                        if (r.score < mins || r.n == 0) continue;
                        snprintf(line, sizeof line, "%.4f\t%.3f\t%d\t%d\t%d\t%d\t%s\t%s\t%d\t%d\t%d\t%d\n", r.score, r.worst, r.clash, r.uni, r.n, L / U, A.id.c_str(), B.id.c_str(), tr, sp, r.lock, r.moves);
                        buf += line;
                    }
                }
                if (buf.size() > 1 << 16) { lock_guard<mutex> g(mu); fputs(buf.c_str(), stdout); buf.clear(); }
            }
            lock_guard<mutex> g(mu); fputs(buf.c_str(), stdout);
        });
        for (auto& x : th) x.join();
        fprintf(stderr, "%zu tunes, %ld ways tried\n", T.size(), tried.load());
    }
    fprintf(stderr, "END\n");
}
