// classify KINDSFILE FILES... : which kind (number of the line in KINDSFILE) each set of 840 starts belongs to, exchanges, relabelling and reading backwards undone.
// Sets that are not weak solutions are reported as such.
#include "kinds.h"
int main(int c, char **a) {
  build(); setup(); map<unsigned long long, int> num; int i = 0; for (auto &w : readsets(a[1])) { auto v = w; normal(v); num.emplace(canon(pack(v)), ++i); }
  for (int f = 2; f < c; f++) { int j = 0; for (auto &w : readsets(a[f])) { j++; Sol q; printf("%s line %d: ", a[f], j); if (!solve_arcs(w, q)) { int no = 0, np = 0; for (int s = 0; s < NS; s++) if (w[s]) { no += !w[suc[s][0]] && !w[suc[s][1]]; np += !w[prd[s][0]] && !w[prd[s][1]]; } printf("not a weak solution (starts without successor %d, without predecessor %d)\n", no, np); continue; }
      auto v = w; normal(v); auto k = pack(v); auto it = num.find(canon(k)); bool od; string s = info(k, od); printf("%s | %s\n", it == num.end() ? "NOT IN THE LIST" : ("kind " + to_string(it->second)).c_str(), s.c_str()); } }
}
