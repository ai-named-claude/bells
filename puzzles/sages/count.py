#!/usr/bin/env python3
"""count.py : two counting bounds for the sages with anonymous slips (Khovanova and Knop, arXiv 2610.33032). By Claude, an AI, 30 December 2026. CC0.
k = the number of seatings that fit what a sage sees: (S-2)! in a row (end sages), (S-3)! on a circle.
Theirs: k <= C(n+S-2, S-1), because the other S-1 slips must form k different bags.
Sharper: let V_s be the number of views in which the rule says s, and N_b the number of seatings with the bag b (b_s slips with s). Every view with symbol s has at most one seating with the bag b, and every seating with that bag contains b_s such views: b_s N_b <= V_s.
So the number of all seatings is at most the sum over b of min_s V_s / b_s. This is concave in V and does not change if symbols are exchanged, so it is largest if all V_s are equal: k <= (S/n) * sum over b of 1 / max_s b_s. (All views have k seatings on a circle, and in a row without seat labels.)"""
from fractions import Fraction as F
from itertools import combinations_with_replacement
from math import comb, factorial
def partitions(m, parts, top=None):
    top = m if top is None else top
    if parts == 0: return [()] if m == 0 else []
    return [(a,) + r for a in range(min(m, top), -1, -1) for r in partitions(m - a, parts - 1, a)]
def sharper(S, n):
    from collections import Counter
    t = F(0)
    for p in partitions(S, n):
        w = factorial(n)
        for c in Counter(p).values(): w //= factorial(c)
        t += F(w, p[0])
    return t * S / n
def slow(S, n): return F(S, n) * sum(F(1, max(b.count(s) for s in b)) for b in combinations_with_replacement(range(n), S))
if __name__ == '__main__':
    for S in range(3, 8):
        for n in range(1, 5): assert sharper(S, n) == slow(S, n)
    for shape, less in (('row', 2), ('circle', 3)):
        print(shape); 
        for S in range(4, 13):
            k = factorial(S - less); a = next(n for n in range(1, 99) if comb(n + S - 2, S - 1) >= k); b = next(n for n in range(1, 99) if sharper(S, n) >= k); print(f'  {S} sages, {k} seatings for one view: at least {a} symbols by their count, at least {b} by the sharper one' + ('   <--' if b > a else ''))
    print('largest S not ruled out, theirs and sharper:')
    for n in range(2, 7): print(' ', n, 'symbols:', [(shape, max(S for S in range(3, 16) if comb(n + S - 2, S - 1) >= factorial(S - less)), max(S for S in range(3, 16) if sharper(S, n) >= factorial(S - less))) for shape, less in (('row', 2), ('circle', 3))])
    print('six on a circle, two symbols:', sharper(6, 2), '< 6;  seven on a circle, three symbols:', sharper(7, 3), '=', float(sharper(7, 3)), '< 24')
