#!/usr/bin/env python3
"""check.py N : the same as best.cpp, asked in the plainest way: a state is the set of orders that are still possible, every order is tried as a guess, no shortcuts. Slow; for 2 to 5 bells."""
import functools, itertools, sys
def solve(n):
    S = list(itertools.permutations(range(n)))
    def tell(g, h): return tuple((b > a) - (b < a) for a, b in zip(g, h))
    T = {(g, h): tell(g, h) for g in S for h in S} if n < 6 else None
    @functools.lru_cache(None)
    def f(left):                                             # (smallest sum of rounds, smallest worst case)
        if len(left) == 1: return 1, 1
        a = b = 10 ** 9
        for g in S:
            by = {}
            for h in left: by.setdefault(T[g, h], []).append(h)
            if len(by) == 1: continue
            s, w = len(left), 1
            for k, x in by.items():
                if any(k): u, v = f(tuple(x)); s += u; w = max(w, 1 + v)
                if s >= a and w >= b: break
            else: a, b = min(a, s), min(b, w)
        return a, b
    first = {}                                               # the first guess may be the home order, for the places can be renamed
    for h in S: first.setdefault(T[S[0], h], []).append(h)
    r = [f(tuple(x)) for k, x in first.items() if any(k)]; return len(S) + sum(a for a, _ in r), 1 + max(b for _, b in r), len(first), max(map(len, first.values()))
for n in map(int, sys.argv[1:] or ['2', '3', '4', '5']): s, w, k, m = solve(n); print(n, 'bells: sum', s, 'worst case', w, '| different answers to the first ring', k, 'largest group', m)
