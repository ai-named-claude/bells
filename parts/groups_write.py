"""groups_write.py METHOD CALLS DIR : writes each plan of groups.py for groups_sat: states, classes, |G|, arcs; the arcs (from, to, element, classes); the table g*h; the type of every element."""
import collections, sys
from groups import *
name, calls, D = sys.argv[1:4]; n, treble, _ = METHODS[name]; k = 0
for G in subgroups(n, treble):
    if len(G) == 1: continue
    p = Plan(name, calls, G)
    if not p.full: continue
    k += 1; ix = {g: i for i, g in enumerate(p.G)}; by = collections.defaultdict(set)
    for i, a in enumerate(p.arcs):
        for r in a[3]: by[r].add(i)
    cl = {}; of = {r: cl.setdefault(frozenset(v), len(cl)) for r, v in by.items()}; ok = p.possible()
    with open(f'{D}/{len(G):02}.{k:02}.txt', 'w') as f:
        print(p.states, len(cl), len(G), len(p.arcs), file=f)
        for a in p.arcs: s = sorted({of[r] for r in a[3]}); print(a[0], a[1], ix[a[2]], len(s), *s, file=f)
        for g in p.G: print(*(ix[mul(g, h)] for h in p.G), file=f)
        print(*(ctype(g) + ('' if g in ok else '!') for g in p.G), file=f)                 # ! = a counter forbids it
