// The count of flakes once more, written apart from count.py: every way to choose the changes, rows as strings, the longest stay
// read off the rows of the whole course, and all 84 rows compared.   g++ -O2 -std=c++20 second_count.cpp && ./a.out
#include <cstdio>
#include <map>
#include <set>
#include <string>
#include <vector>
using S = std::string;
static std::vector<S> next(const S& r) {                      // every row that can follow (each bell moves one place at most)
    std::vector<S> out; for (int m = 0; m < 64; m++) { if (m & (m << 1)) continue; S x = r; for (int i = 0; i < 6; i++) if (m >> i & 1) std::swap(x[i], x[i + 1]); out.push_back(x); } return out; }
static long total = 0, by[8] = {}; static std::vector<S> lead(14);
static S rename(const S& r, const S& h) { S x = r; for (char& c : x) c = h[c - '1']; return x; }
static void whole() {
    // lead[7..13] mirror: row 7+k is row 6-k with the bells renamed by the half-lead change
    S name(7, ' '); for (int i = 0; i < 7; i++) name[lead[6][i] - '1'] = lead[7][i];
    for (int k = 1; k < 7; k++) lead[7 + k] = rename(lead[6 - k], name);
    if (std::set<S>(lead.begin(), lead.end()).size() < 14) return;
    for (auto& h : next(lead[13])) {
        if (h[0] != '1' || lead[13][0] != '1') continue;
        std::vector<S> all; S g = "1234567"; int n = 0; do { for (auto& r : lead) all.push_back(rename(r, g)); g = rename(h, g); n++; } while (g != "1234567" && n < 13);
        if (n != 6 || std::set<S>(all.begin(), all.end()).size() != 84) continue;
        int most = 1; for (char b = '1'; b <= '7'; b++) { int run = 1; for (int i = 1; i < 168; i++) { run = all[i % 84].find(b) == all[(i - 1) % 84].find(b) ? run + 1 : 1; if (run > most) most = run; } }
        total++; by[most > 7 ? 7 : most]++;
    } }
static void go(int d) { if (d == 7) { whole(); return; } for (auto& x : next(lead[d - 1])) { int want = d < 7 ? d : 6; if ((int)x.find('1') == want) { lead[d] = x; go(d + 1); } } }
int main() {
    lead[0] = "1234567"; // rows 1 to 6: the treble one place further each time; row 7: the treble stays in 7ths
    struct R { static void run(int d) { if (d == 7) { for (auto& x : next(lead[6])) if (x[6] == '1') { lead[7] = x; whole(); } return; } for (auto& x : next(lead[d - 1])) if ((int)x.find('1') == d) { lead[d] = x; run(d + 1); } } };
    R::run(1); printf("true courses with six leads: %ld | by the longest stay:", total); long c = 0; for (int i = 2; i < 8; i++) { c += by[i]; printf(" %d%s: %ld (up to: %ld)", i, i == 7 ? "+" : "", by[i], c); } puts(""); }
