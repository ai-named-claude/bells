#!/usr/bin/env python3
"""Checks what README.md proves, by brute force.   states.py N
 1. When m of n candles are gone, what is left in the others can be any choice of multiples of 1/2^m hour (up to a whole one), nothing else: C(2^m + n-m - 1, n-m)
    situations. The plan: candles go out at 1/2, 3/4, 7/8 ...; a candle that is to lose x burns at one end in those intervals that x has as its binary digits.
 2. Before the hour: n times from the start (1/2, 3/4, 7/8 ...), and all 2^n - 1 multiples of 1/2^n between any two moments.
 3. The longest time with the denominator 2^j is n - 2j/3 + (1 - (-1/2)^j)/9 (Ashton Allen's theorem for times between any two moments), also from the start.
 4. Seen, not proved: from the hour on, the times from the start and those between any two moments are the same."""
import sys
from fractions import Fraction as F
from math import comb
from itertools import combinations_with_replacement as cwr
from times import choices, step, explore
def reach(n):
    U = 1 << n; seen = {(U,) * n}
    for k in range(n, 0, -1):                                       # a situation with k candles only leads to those with fewer
        for s in [s for s in seen if len(s) == k]:
            for rest, ends in choices(tuple((r, 0) for r in s), True): seen.add(tuple(sorted(r for r in step(rest, ends)[1] if r)))
    return U, seen
def plan(wish, m):
    """wish: numbers a in 1..2^m; the candles that go out come behind them, the next one first"""
    return [[(2 ** m - a) >> (m - i) & 1 for a in wish] + [2] + [1] * (m - i) for i in range(1, m + 1)]
def play(n, steps):
    U = 1 << n; rest = [U] * n; t = 0
    for ends in steps:
        k = len(rest); d, left = step(rest, ends); gone = [i for i in range(k) if not left[i]]; assert len(ends) == k and len(gone) == 1; rest = [r for r in left if r]; t += d
    return rest, t
if __name__ == '__main__':
    for n in range(1, int(sys.argv[1]) + 1):
        U, seen = reach(n); row = []; played = 0
        for m in range(n + 1):
            k = n - m; S = {s for s in seen if len(s) == k}; row.append(len(S)); assert len(S) == comb((1 << m) + k - 1, k)
            for a in cwr(range(1, (1 << m) + 1), k):
                rest, t = play(n, plan(a, m)); played += 1; assert rest == [x * (U >> m) for x in a] and t == U - (U >> m) and tuple(rest) in S
        T, G, _ = explore(n, True)
        assert {x for x in T if x < U} == {U - (U >> i) for i in range(1, n + 1)} and {x for x in G if x < U} == set(range(1, U))
        for W in (T, G):
            for j in range(n + 1): assert max(F(x, U) for x in W if F(x, U).denominator == 2 ** j) == n - F(2 * j, 3) + (1 - F(-1, 2) ** j) / 9
        same = {x for x in T if x >= U} == {x for x in G if x >= U}
        print(n, 'candles: situations with 0, 1, 2 ... gone:', row, '=', sum(row), '| plans played:', played, '| times', len(T), 'and', len(G), '| longest as said | from the hour on the same:', same, flush=True)
