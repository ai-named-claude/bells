#!/usr/bin/env python3
"""best.py : the theorem of Kutin, Smithline and Vatter, asked again for small numbers: no way of guessing finds more of the n! orders within r rings than the plan. By trying everything, for 2, 3 and 4 bells.
A guess is any word, repeated bells allowed. For a set of orders that are still possible: the most that can be found within r more rings (a guess that can't be right may still be worth it)."""
import functools, itertools, sys
def most(n):
    S = [''.join(p) for p in itertools.permutations('1234567'[:n])]; G = [''.join(g) for g in itertools.product('1234567'[:n], repeat=n)]
    @functools.lru_cache(None)
    def f(left, r):
        if r == 0 or not left: return 0
        if r == 1: return 1
        if len(left) == 1: return 1
        top = 0
        for g in G:
            by = {}
            for s in left: by.setdefault(tuple(a == b for a, b in zip(g, s)), []).append(s)
            v = sum(1 if all(k) else f(tuple(x), r - 1) for k, x in by.items()); top = max(top, v)
            if top == len(left): break
        return top
    return [f(tuple(S), r) for r in range(1, n + 1)]
EULER = {2: [1, 1], 3: [1, 4, 1], 4: [1, 11, 11, 1]}; fine = True
for n, e in EULER.items(): want = list(itertools.accumulate(e)); got = most(n); fine &= got == want; print(n, 'bells: at best', got, 'the plan', want)
sys.exit(not fine)
