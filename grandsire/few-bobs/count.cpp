// count : a control for classes.py that knows nothing of classes and rings. Grandsire Triples with every row once from plain leads and ordinary singles; asks a SAT solver (cadical) for a layout in round blocks,
// forbids that choice of plain leads, asks again, until there is none. Prints how many choices there are, with the number of plain leads. No row is favoured.
#include <cadical/cadical.hpp>
#include <algorithm>
#include <cstdio>
#include <map>
#include <string>
#include <vector>
using namespace std;
typedef string Row;
static Row change(Row r, const string &pl) { for (int i = 0; i < 7; ) { if (pl.find('1'+i) != string::npos) i++; else { swap(r[i], r[i+1]); i += 2; } } return r; }
int main() {
    map<Row, vector<int>> over, in, out; vector<char> kind{' '}; CaDiCaL::Solver s; s.set("quiet", 1); Row h = "1234567"; int n = 0;
    do for (char c : string("ps")) { Row x = h; n++; kind.push_back(c); vector<string> pn{"3", "1", "7", "1", "7", "1", "7", "1", "7", "1", "7", "1", c == 'p' ? "7" : "3", c == 'p' ? "1" : "123"}; for (auto &p : pn) { over[x].push_back(n); x = change(x, p); } out[h].push_back(n); in[x].push_back(n); } while (next_permutation(h.begin()+1, h.end()));
    auto cl = [&](const vector<int> &c) { for (int x : c) s.add(x); s.add(0); }; if (over.size() != 5040 || n != 1440) return 1;
    for (auto &p : over) { cl(p.second); for (int a : p.second) for (int b : p.second) if (a < b) cl({-a, -b}); }
    for (auto &p : out) { for (int a : p.second) { auto q = in[p.first]; q.push_back(-a); cl(q); } for (int a : in[p.first]) { auto q = p.second; q.push_back(-a); cl(q); } }
    map<int, int> hist; int ways = 0; while (s.solve() == 10) { vector<int> q; int plain = 0; for (int i = 1; i <= n; i++) if (kind[i] == 'p') { bool on = s.val(i) > 0; plain += on; q.push_back(on ? -i : i); } hist[plain]++; ways++; cl(q); if (ways > 100000) break; }
    printf("%d ways:", ways); for (auto &p : hist) printf(" %d with %d plain leads,", p.second, p.first); printf(" then %s\n", s.status() == 20 ? "none" : "stopped"); return ways != 21;
}
