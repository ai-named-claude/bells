// lines.cpp : reads recipes (from Opening A), writes "recipe TAB line of crossings" of the fast model, as gauss.js and trace.py write them
#include "bracket.hpp"
#include <iostream>
using namespace sf;
int main() { std::string l; while (std::getline(std::cin, l)) { Tangle t = Tangle::openingA(); try { for (auto &m : cut(l)) movement(t, m, 2); } catch (std::exception &e) { std::cout << l << "\tERROR\n"; continue; }
  int s0 = END0; while (t.mate[s0] < 0) s0++; int d = s0; struct P { int c, in; bool e; int a, b; }; std::vector<P> g; int ui[MAXC], oi[MAXC];
  do { int m = t.mate[d]; if (m >= END0) { d = END0+((m-END0)^1); g.push_back({0, 0, true, m, d}); } else { g.push_back({m >> 2, m & 3, false, 0, 0}); (m & 1 ? oi : ui)[m >> 2] = m & 3; d = (m & ~3)|((m+2)&3); } } while (d != s0);
  std::string o; for (auto &p : g) { if (!o.empty()) o += ' '; if (p.e) o += "e"+std::to_string(p.a)+">"+std::to_string(p.b); else { bool minus = (ui[p.c] == 0) == (oi[p.c] == 1); o += (p.in & 1 ? "o" : "u")+std::to_string(p.c)+(minus ? "-" : "+"); } }
  Tangle q = fromLine(o); if (bracket(q) != bracket(t) || keys(q).named != keys(t).named) { std::cout << l << "\tBAD\n"; continue; } std::cout << l << "\t" << o << "\n"; } }
