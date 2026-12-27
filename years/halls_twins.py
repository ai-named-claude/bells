"""TWIN[x]: the other six between the same two halls; HALLS[x]: these two (see halls.py)."""
from stedman import *
def hall(r):
    f = r[:4]; return tuple(sorted(f)), sum(f[a] > f[b] for a in range(4) for b in range(a + 1, 4)) % 2
_e = {}
for v, q in enumerate(ROWS): _e.setdefault(frozenset((hall(q[0]), hall(q[5]))), set()).add(six[v])
TWIN = {x: y for s in _e.values() for x in s for y in s if x != y}; assert len(TWIN) == 840

HALLS = {x: tuple(sorted(e)) for e, s in _e.items() for x in s}
