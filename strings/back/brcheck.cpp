// brcheck.cpp : tests of bracket.hpp. Reads lines "recipe TAB gauss line" of the slow model (from Opening A).
#include "bracket.hpp"
#include <iostream>
#include <random>
#include <chrono>
using namespace sf;
int main() { std::mt19937 R(7); int n = 0, both = 0, keyonly = 0, bronly = 0, none = 0, moved = 0, still = 0, turned = 0, seen = 0, keysees = 0, big = 0, gsame = 0; double sec = 0; size_t at = 0;
  for (std::string l; std::getline(std::cin, l);) { auto tab = l.find('\t'); if (tab == std::string::npos) continue; std::string r = l.substr(0, tab), g = l.substr(tab+1); Tangle t = Tangle::openingA(), u; try { for (auto &m : cut(r)) movement(t, m); u = fromLine(g); } catch (std::exception &e) { big++; continue; } if (u.n > 44) { big++; continue; }
    n++; Keys k = keys(t), q = fromGauss(g); gsame += keys(u).named == q.named; auto a = std::chrono::steady_clock::now(); uint64_t b = bracket(t); sec += std::chrono::duration<double>(std::chrono::steady_clock::now()-a).count(); uint64_t c = bracket(u); bool x = k.named == q.named, y = b == c; both += x && y; keyonly += x && !y; bronly += !x && y; none += !x && !y; if (x && !y) std::cout << "KEY ONLY " << r << "\n"; if (!x && y) std::cout << "BRACKET ONLY " << r << "\n";
    // the same figure drawn otherwise: triangles turned over, by chance
    Tangle w = u; int z = 0; for (int i = 0; i < 400 && z < 12; i++) z += w.third(R()%END0/4 < 64 ? R()%END0 : 0); if (z) { moved++; still += bracket(w) == c; }
    w = u; w.simplify(2); moved++; still += bracket(w) == c;
    // one crossing turned: over becomes under
    if (w.n) { std::vector<int> cs; for (int i = 0; i < MAXC; i++) if (w.used >> i & 1) cs.push_back(i); int i = cs[R()%cs.size()]; Tangle v = w; int m[4]; for (int j = 0; j < 4; j++) m[j] = w.mate[4*i+j]; auto to = [&](int d) { return d < END0 && d >> 2 == i ? 4*i+((d+1)&3) : d; }; for (int j = 0; j < 4; j++) v.link(4*i+((j+1)&3), to(m[j])); turned++; seen += bracket(v) != c; keysees += keys(v).named != keys(w).named; }
  }
  printf("%d figures: key and bracket agree with the slow model %d, only the key %d, only the bracket %d, neither %d; too big %d; line read alike %d\n", n, both, keyonly, bronly, none, big, gsame); printf("drawn otherwise: %d, number unchanged %d\n", moved, still); printf("one crossing turned: %d, seen by the bracket %d, by the key %d\n", turned, seen, keysees); printf("%.3f ms each\n", 1000*sec/n); }
