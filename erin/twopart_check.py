"""Independent check of the two-part argument, written from the place notation. See two-part.md.

Places 1..7. Rank: 3 < 1 < 2 < 4 < {5,6,7}; and 5 beats 7, 7 beats 6, 6 beats 5.
f(row; x, y) = 1 if x stands in the higher place. FLIP = pairs of places at which f changes over a six: {front,5}, {4,5}, {4,7}, {5,7},
front = places 1-3 of the row that starts the six. Claims, for every row and every pair x, y:
 (1) f(start of next six) + f(start of this six) = 1 exactly if the places of x, y in this six are a FLIP pair, after a plain and after a bob.
 (2) f and FLIP do not depend on which of the three possible starts of the six is used, as far as FLIP goes.
 (3) Of the 840 sixes, 240 are FLIP sixes for x, y; swapping x and y (with or without other swaps) pairs them up, so 120 per part."""
import sys
from itertools import permutations
CHANGE = {1: (2, 4, 6), 3: (1, 4, 6), 5: (1, 3, 6), 7: (1, 3, 5)}                  # which place swaps with the next one
def ring(row, *places):
    r = list(row)
    for p in places:
        for i in CHANGE[p]: r[i-1], r[i] = r[i], r[i-1]
    return tuple(r)
bad_rule = "--plant" in sys.argv                                                   # a deliberate mistake, to see the check fail
def higher(p, q):
    if p > 4 and q > 4: return (p, q) in ({(5, 7), (7, 6), (6, 5)} if not bad_rule else {(5, 7), (7, 6), (5, 6)})
    rank = {3: 0, 1: 1, 2: 2, 4: 3, 5: 4, 6: 4, 7: 4}
    return rank[p] > rank[q]
FLIP = [{0, 5}, {4, 5}, {4, 7}, {5, 7}]
cls = lambda p: 0 if p <= 3 else p
def even(r): return sum(r[i] > r[j] for i in range(7) for j in range(i+1, 7)) % 2 == 0
rows = [r for r in permutations(range(1, 8)) if even(r)]; assert len(rows) == 2520
tests = wrong = 0
for r in rows:
    pl = {b: i + 1 for i, b in enumerate(r)}
    for last in (7, 5):
        n = ring(r, 3, 1, 3, 1, 3, last); pn = {b: i + 1 for i, b in enumerate(n)}; assert even(n)
        for x in range(1, 8):
            for y in range(1, 8):
                if x == y: continue
                ch = higher(pl[x], pl[y]) ^ higher(pn[x], pn[y]); tests += 1
                wrong += ch != ({cls(pl[x]), cls(pl[y])} in FLIP)
print("tests", tests, "wrong", wrong)
sixes = {r[3:] for r in rows}; assert len(sixes) == 840
for g in ({1: 2, 2: 1, 3: 4, 4: 3}, {1: 2, 2: 1}, {1: 2, 2: 1, 3: 4, 4: 3, 5: 6, 6: 5}):
    place = lambda c, b: c.index(b) + 4 if b in c else 0
    fl = [c for c in sixes if {place(c, 1), place(c, 2)} in FLIP]
    G = lambda c: tuple(g.get(b, b) for b in c)
    assert all(G(c) != c and G(c) in fl for c in fl)
    print("swaps", len(g) // 2, ": flip sixes", len(fl), "in the extent,", len({frozenset((c, G(c))) for c in fl}), "per part; fixed sixes:", sum(G(c) == c for c in sixes))
