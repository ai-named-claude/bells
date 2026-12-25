"""Moebius band, every stitch once, closed thread: how can the two sides differ?   python3 moebius.py
g(x, y) = 1 if square (x, y) is filled only on the front, -1 if only on the back, 0 if both or none. Listed: all g with as many front as back stitches at every hole."""
from itertools import product
from rule import hole
for n, m in ((3, 2), (4, 1), (5, 2), (4, 3), (3, 4), (6, 1), (2, 5)):
    N = n*m; H = {}
    for y in range(m):
        for x in range(n):
            for d in (0, 1):
                for h in (hole(x, y+d, n, m, 1), hole(x+1, y+1-d, n, m, 1)): H.setdefault(h[:2], []).append((x+n*y, -1 if h[2] else 1))
    last = {}; [last.setdefault(max(i for i, _ in L), []).append(L) for L in H.values()]; found = []; g = [0]*N
    def go(i):
        if i == N: found.append(tuple(g)); return
        for v in (0, 1, -1):
            g[i] = v
            if all(sum(s*g[j] for j, s in L) == 0 for L in last.get(i, ())): go(i+1)
        g[i] = 0
    go(0); rows = lambda g: [g[n*y:n*y+n] for y in range(m)]; ok = 0
    said = {tuple(v for y in range(m) for v in ((-1)**x*s[y] for x in range(n))) for s in product((0, 1, -1), repeat=m) if all(s[m-1-y] == (-1)**(n+1)*s[y] for y in range(m))}
    print(f'{n} squares long, {m} wide: {len(found)} ways, as said: {set(found) == said}')
