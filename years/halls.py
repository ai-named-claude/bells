"""halls.py : Stedman Triples as a walk over bridges. A hall is: which four bells are in the first four places, and whether their order is even or odd (70 halls).
Checked here for all 840 sixes, all 10080 ways to ring one, and all calls:
 1. a six has three rows in one hall and three in another one, in turn; so it is a bridge between two halls; 2. whichever way it is rung, it begins at one end and ends at the other;
 3. a call never leads out of the hall; 4. every hall has 24 bridges, and between two halls there are either no bridges or two; 5. all halls hang together.
 6. these are all the laws modulo 2 (laws.py) but one: the kinds of six take turns."""
import os, pickle
from collections import Counter
from stedman import *
def hall(r):
    f = r[:4]; return tuple(sorted(f)), sum(f[a] > f[b] for a in range(4) for b in range(a + 1, 4)) % 2
for q in ROWS: h = [hall(r) for r in q]; assert h[0] == h[2] == h[4] != h[1] == h[3] == h[5]
ends = {}
for v, q in enumerate(ROWS): ends.setdefault(six[v], set()).add(frozenset((hall(q[0]), hall(q[5]))))
assert len(ends) == 840 and all(len(e) == 1 for e in ends.values()); bridge = {x: next(iter(e)) for x, e in ends.items()}
assert all(hall(ROWS[v][5]) == hall(S[w][0]) for v in range(10080) for w in nx[v])
deg = Counter(h for e in bridge.values() for h in e); many = Counter(bridge.values()); assert len(deg) == 70 and set(deg.values()) == {24} and set(many.values()) == {2}
todo = [next(iter(deg))]; seen = set(todo)
for h in todo:
    for e in many:
        if h in e:
            for g in e:
                if g not in seen: seen.add(g); todo.append(g)
assert len(seen) == 70
print('70 halls, 840 bridges, 24 at each hall, two between neighbours; no call leads out of a hall; every hall can be reached')
F = 'laws2.pkl'
if os.path.exists(F):
    H = sorted(deg); rows = [sum(1 << x for x in range(840) if h in bridge[x]) for h in H] + [(1 << 840) - 1]
    def rank(R):
        p = {}
        for r in R:
            while r:
                b = r.bit_length()
                if b in p: r ^= p[b]
                else: p[b] = r; break
        return len(p)
    laws = [sum(b[x] << x for x in range(840)) for a, b in pickle.load(open(F, 'rb'))]; print('rank of the halls', rank(rows[:-1]), 'with the turns of the kinds', rank(rows), 'of the laws', rank(laws), 'together', rank(rows + laws))
# what follows for the lengths: a touch leaves the six of rounds by one end and comes back by the same (odd number of changes) or the other one (even)
for n in range(5029, 5041):
    for k, i, k2, j, m in ways(n):
        a, b = hall(ROWS[at(i, k)][5]), hall(ROWS[at(j, k2)][0]); assert (a == b) == (n % 2 == 1)
print('odd: back by the same end, even: by the other one')
def possible(n):            # can the bridges that stay unused have the degrees that they need? (the six of rounds is not one of them)
    lost = {840 - w[4] for w in ways(n)}; assert len(lost) == 1; l = lost.pop()
    if n % 2 == 0: return l != 1            # every hall an even number of unused ones: none, or two between the same halls, ...; one alone never
    return l != 0                          # an odd number at both ends of the six of rounds: its twin alone does it
print('forbidden near the top:', [n for n in range(4990, 5041) if not possible(n)])
