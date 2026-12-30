#!/usr/bin/env python3
"""smallest.py : can the graph S for five or seven parts be made smaller by counting still more rows as one, as Philip Saddleton does for two parts (a pair of bells, 21 points)?
For labels modulo n one needs a group H of even renamings that contains the part end g, and a normal subgroup of H with quotient of order n in which g is not 1. Then this holds for the group made by g and any h of H, too.
Tried: every even renaming h. The group made by g and h has such a quotient exactly if its order divided by that of its commutator group is a multiple of n."""
import itertools
from all_labellings import ROWS, cycles
mul = lambda a, b: tuple(a[x] for x in b)
def inv(a):
    r = [0] * 7
    for i, x in enumerate(a): r[x] = i
    return tuple(r)
ID = tuple(range(7))
def close(gens):
    G = {ID}; todo = [ID]
    while todo:
        x = todo.pop()
        for g in gens:
            y = mul(g, x)
            if y not in G: G.add(y); todo.append(y)
    return G
def commutators(g, h):                                          # the smallest normal subgroup of <g,h> that contains the commutator of g and h
    gens = [mul(mul(g, h), mul(inv(g), inv(h)))]
    while True:
        G = close(gens); new = [c for x in gens for a in (g, h) for c in (mul(mul(a, x), inv(a)),) if c not in G]
        if not new: return len(G)
        gens += new[:1]
for g, n in (((1, 0, 3, 2, 4, 5, 6), 2), ((1, 2, 3, 4, 0, 5, 6), 5), ((1, 2, 3, 4, 5, 6, 0), 7)):
    good = {}; bad = {}; done = set(); turns = close([g])
    for h in ROWS:
        if h in done: continue
        same = {mul(mul(a, h), b) for a in turns for b in turns}; done |= same                 # these make the same group with g
        H = len(close([g, h])); q = H // commutators(g, h)
        d = good if q % n == 0 else bad; d[H] = d.get(H, 0) + len(same)
    assert len(done) == 2520
    print(f'part end {cycles(g)}: groups with a quotient of order {n}, by their order: {sorted(good.items())}; without: {sorted(bad.items())}')
