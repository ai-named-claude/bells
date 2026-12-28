#!/usr/bin/env python3
"""order_check.py : the laws of an ordered touch counted once more, from the rows alone, sharing no code with order.py: ranks modulo 2, 3 and a large prime, with plain elimination.
Each law modulo a power of 2 on top of those that hold for whole numbers makes the rank modulo 2 smaller by one."""
from itertools import permutations
def swap(r, k): return r[:k] + (r[k + 1], r[k]) + r[k + 2:]
def change(r, places):
    i = 0
    while i < 7:
        if i + 1 in places: i += 1
        else: r = swap(r, i); i += 2
    return r
odd = lambda r: sum(r[i] > r[j] for i in range(7) for j in range(i + 1, 7)) % 2
rows = list(permutations(range(1, 8))); kinds = (3, 1)            # a six is cut where a change with 1 (or 3) would come: a quick six begins with 3, a slow one with 1
six = {}; sixes = []
for r in rows:
    if r in six: continue
    ring = [r]
    for k in range(5): ring.append(change(ring[-1], (kinds[k % 2],)))
    assert change(ring[-1], (1,)) == r and len(set(ring)) == 6
    for x in ring: six[x] = len(sixes)
    sixes.append(ring)
assert len(sixes) == 840
# an end is (row, change that is missing there); after the last row of a six comes a plain (7) or a bob (5), and the next six is of the other kind: its missing change is the other one
par = {}
def root(x):
    while par.setdefault(x, x) != x: par[x] = par[par[x]]; x = par[x]
    return x
for r in rows:
    if odd(r): continue
    for miss in (1, 3):
        for call in (7, 5): par[root((r, miss))] = root((change(r, (call,)), 4 - miss))
sets = sorted({root((r, m)) for r in rows for m in (1, 3)}); no = {s: i for i, s in enumerate(sets)}; size = {}
for r in rows:
    for m in (1, 3): size.setdefault(no[root((r, m))], []).append(odd(r))
assert all(len(v) == 6 and sum(v) == 3 for v in size.values()); print(len(sets), 'sets of 3 and 3')
home = six[tuple(range(1, 8))]; cols = []
for q, ring in enumerate(sixes):
    if q == home: continue
    for a in range(6):
        x, y = ring[a], ring[(a + 1) % 6]; m = next(m for m in (1, 3) if change(x, (m,)) == y); e, o = (y, x) if odd(x) else (x, y); c = {len(sets) + q: 1}
        for end, s in (((e, m), 1), ((o, m), -1)): k = no[root(end)]; c[k] = c.get(k, 0) + s
        cols.append({k: v for k, v in c.items() if v})
def rank(p):
    piv = {}
    for c in cols:
        c = {k: v % p for k, v in c.items() if v % p}
        while c:
            k = max(c)
            if k not in piv: f = pow(c[k], -1, p); piv[k] = {a: v * f % p for a, v in c.items()}; break
            f = c[k]
            for a, v in piv[k].items():
                w = (c.get(a, 0) - f * v) % p
                if w: c[a] = w
                else: c.pop(a, None)
    return len(piv)
R = {p: rank(p) for p in (2, 3, 5, 7, 2147483647)}; n = len(sets) + 839; print(n, 'equations,', len(cols), 'unknowns, ranks', R); print('laws for whole numbers', n - R[2147483647], '| more modulo 2 or its powers', R[2147483647] - R[2], '| modulo 3, 5, 7', *(R[2147483647] - R[p] for p in (3, 5, 7)))
