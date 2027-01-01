"""The twenty sixes with two given bells in places 6 and 7, and the twelve blocks of five bobs: corners and faces of a dodecahedron. python3 dodeca.py"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/../both")
import both as B
from itertools import combinations
rows = [r for r in B.ROWS if r[5:] == (5, 6)]; six = {r: frozenset(B.sixrows(r)) for r in rows}; F = set()
for r in rows:
    b = [r]
    while (n := B.mul(b[-1], B.BOB)) != r: b.append(n)
    F.add(frozenset(six[x] for x in b))
F = sorted(F, key=lambda f: sorted(map(sorted, f))); V = set().union(*F); assert len(F) == 12 and len(V) == 20 and all(len(f) == 5 for f in F)
assert all(sum(v in f for f in F) == 3 for v in V)                                 # three faces at each corner
common = {(a, b): len(F[a] & F[b]) for a, b in combinations(range(12), 2)}; assert set(common.values()) == {0, 2}
nb = {a: {b for b in range(12) if b != a and F[a] & F[b]} for a in range(12)}; assert all(len(x) == 5 for x in nb.values())
E = {frozenset(F[a] & F[b]) for (a, b), c in common.items() if c == 2}; assert len(E) == 30                     # thirty edges, each between two corners
for f in F:                                                                        # the edges of a face make one ring of five corners
    e = [x for x in E if x <= f]; assert len(e) == 5; v = next(iter(f)); seen = {v}
    while True:
        m = {y for x in e if x & seen for y in x} | seen
        if m == seen: break
        seen = m
    assert seen == f
# closed surface, 20 - 30 + 12 = 2, connected: a sphere with twelve five-sided faces, three at each corner
seen = {0}
while True:
    m = seen | {b for a in seen for b in nb[a]}
    if m == seen: break
    seen = m
assert len(seen) == 12 and 20 - 30 + 12 == 2
for a in range(12):
    far = set(range(12)) - nb[a] - {a}; opp = [x for x in far if len(nb[x] & far) == 5]; assert len(far) == 6 and len(opp) == 1
    ring = far - set(opp); assert all(len(nb[x] & ring) == 2 for x in ring)
print("20 corners, 30 edges, 12 five-sided faces, three at each corner: a dodecahedron. Beside a face there are 6 that don't touch it: the opposite one, which touches the other five, and these five, which touch in a ring. So never more than three faces without a common corner.")
