#!/usr/bin/env python3
"""Candles that burn exactly one hour from one end to the other, but unevenly. They may be lit at both ends.
Which times can be measured from the moment the first one is lit, with n candles?
  rule "wait":   a burning candle may also be blown out and lit again later (at an end that is left)
  rule "ropes":  what burns goes on burning (OEIS A283075 and A287012: the control)
Something can only be decided when a candle has just gone out, because only then does one know the time.

  times.py N [ropes]      counts for 1..N candles: times from the start, and times between any two such moments
"""
import sys
from itertools import product

def step(rest, ends):
    """rest: what is left in each candle; ends: how many ends burn. Gives (time until the next goes out, what is left)."""
    d = min(r if e == 1 else r // 2 for r, e in zip(rest, ends) if e)
    return d, [r - e * d for r, e in zip(rest, ends)]

def choices(state, wait):
    """state: sorted tuple of (rest, ends burning now). Under "ropes" the number of burning ends never falls."""
    kinds = sorted(set(state)); counts = [state.count(k) for k in kinds]
    # equal candles: only how many of them get 0, 1 or 2 flames matters
    per = []
    for (r, e), c in zip(kinds, counts):
        low = 0 if wait else e
        opts = range(low, 3); o = []
        if len(opts) == 3: o = [[0] * a + [1] * b + [2] * (c - a - b) for a in range(c + 1) for b in range(c - a + 1)]
        elif len(opts) == 2: o = [[1] * a + [2] * (c - a) for a in range(c + 1)]
        else: o = [[2] * c]
        per.append([(r, x) for x in o])
    for pick in product(*per):
        rest = [r for r, x in pick for _ in x]; ends = [e for r, x in pick for e in x]
        if any(ends): yield rest, ends

def explore(n, wait):
    """All moments (in units of 1/2^n hour) and all differences between two moments of one plan."""
    U = 2 ** n; first = tuple([(U, 0)] * n)
    times, gaps = set(), set()
    # future(state) = set of times still to come, counted from now; the gaps of a plan are futures of its states
    memo = {}
    def future(state):
        if state in memo: return memo[state]
        out = set()
        for rest, ends in choices(state, wait):
            d, left = step(rest, ends)
            nxt = tuple(sorted((r, 0 if wait else e) for r, e in zip(left, ends) if r > 0))
            out.add(d)
            if nxt: out |= {d + x for x in future(nxt)}
        memo[state] = frozenset(out); return memo[state]
    times = future(first)
    for s in memo: gaps |= memo[s]
    return times, gaps, len(memo)

if __name__ == '__main__':
    N = int(sys.argv[1]); wait = len(sys.argv) < 3
    for n in range(1, N + 1):
        t, g, k = explore(n, wait); U = 2 ** n
        full = next(m for m in range(U, n * U + 2) if m not in t)     # first multiple of 1/2^n from the hour on that is missing
        print(n, 'candles:', len(t), 'times from the start,', len(g), 'in all;', k, 'states; first gap after the hour:', f'{full}/{U}', flush=True)
