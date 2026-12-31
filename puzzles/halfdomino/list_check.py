#!/usr/bin/env python3
"""list_check.py FILE : reads the output of ./shapes N 1 list and looks at every walk as a drawing: is it a half-domino walk, does it have one tendril that does not branch, are all outlines different? By Claude, an AI. CC0."""
import sys
D = dict(R=(1, 0), L=(-1, 0), U=(0, 1), D=(0, -1)); seen = set(); k = 0
for l in open(sys.argv[1]):
    s = l.strip()
    if not s or set(s) - set(D): continue
    n = round((len(s) + 1) ** .5); x = y = 0; p = [(0, 0)]
    for c in s: x += D[c][0]; y += D[c][1]; p.append((x, y))
    own = set(p); assert len(p) == len(own) == n * n and p[-1] == (n - 1, 0) and all(0 <= a < n and 0 <= b < 2 * n for a, b in p) and not own & {(n - 1 - a, 2 * n - 1 - b) for a, b in p}, s
    # the points between four squares that lie inside the line closed below the room: (a, b) stands for the point at the upper right corner of square (a, b). Inside: a ray downwards crosses an odd number of level steps
    step = {frozenset(q) for q in zip(p, p[1:])}; inside = set()
    for a in range(n - 1):
        inn = True                                                       # between the closing line and the bottom row
        for b in range(2 * n):
            if frozenset(((a, b), (a + 1, b))) in step: inn = not inn
            if inn: inside.add((a, b))
    roots = [a for a in range(n - 1) if frozenset(((a, 0), (a + 1, 0))) not in step]; assert len(roots) == 1, s
    link = lambda a, b, c, d: (a, b) in inside and (c, d) in inside and frozenset((((max(a, c), b), (max(a, c), b + 1)) if b == d else ((a, max(b, d)), (a + 1, max(b, d))))) not in step
    for a, b in inside:
        m = sum(link(a, b, a + i, b + j) for i, j in D.values()) + (b == 0 and a == roots[0]); assert m <= 2, (s, a, b, m)
    seen.add(frozenset(own)); k += 1
print(k, 'walks,', len(seen), 'different outlines'); assert k == len(seen)
