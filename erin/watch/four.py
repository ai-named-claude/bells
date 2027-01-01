"""Nobody can call a peal of Erin Triples with bobs only by watching four bells: every step of the proof, from the changes alone.
python3 four.py"""
from itertools import permutations
from random import Random
CH = {3: (1,0,2,4,3,6,5), 1: (0,2,1,4,3,6,5), 7: (1,0,3,2,5,4,6), 5: (1,0,3,2,4,6,5)}       # new row: place i takes the bell of place CH[i]
go = lambda r, c: tuple(r[i] for i in CH[c])
def six(r):
    out = [r]
    for c in (3, 1, 3, 1, 3): out.append(go(out[-1], c))
    return out
even = lambda r: sum(r[i] > r[j] for i in range(7) for j in range(i + 1, 7)) % 2 == 0
ROWS = [r for r in permutations(range(1, 8)) if even(r)]; assert len(ROWS) == 2520
P = {r: go(six(r)[-1], 7) for r in ROWS}; B = {r: go(six(r)[-1], 5) for r in ROWS}
assert set(P.values()) == set(ROWS) == set(B.values())
SIX = {r: frozenset(six(r)) for r in ROWS}; assert len(set(SIX.values())) == 840                # 840 sixes, each from three even rows
for r in ROWS: assert sum(x in SIX[r] for x in ROWS if x[3:] == r[3:]) == 3 and {x[3:] for x in SIX[r] if even(x)} == {r[3:]}   # the three have the same four bells behind
# 1. u turns three bells. If S = uS, the six with these three in front has two heads
for a in (1, 2, 3, 4, 5, 6, 7):
    for b in range(a + 1, 8):
        for c in range(b + 1, 8):
            u = {x: x for x in range(1, 8)}; u.update({a: b, b: c, c: a})
            fix = [r for r in ROWS if SIX[tuple(u[x] for x in r)] == SIX[r]]
            assert len(fix) == 72 and all(set(r[:3]) == {a, b, c} for r in fix) and all(tuple(u[x] for x in r) != r for r in ROWS)
print("1. each turn of three bells leads 24 sixes into themselves, from another head: S = uS is impossible")
# 2. joints: three heads with the same three followers
JT = {}
for r in ROWS: JT.setdefault(frozenset((P[r], B[r])), None)
joint = {}
for r in ROWS:
    if r in joint: continue
    j = {r}
    while True:
        k = j | {x for x in ROWS if {P[x], B[x]} & {y for z in j for y in (P[z], B[z])}} if len(j) < 3 else j
        if k == j: break
        j = k
    for x in j: joint[x] = frozenset(j)
J = list(set(joint.values())); assert len(J) == 840 and all(len(j) == 3 for j in J)
for j in J:
    t = {P[r] for r in j}; assert t == {B[r] for r in j} and len(t) == 3 and len({x[:4] for x in t}) == 1                        # the followers agree in places 1 to 4
    # the only ways to lead all three heads on to three different followers
    l = sorted(j); good = [w for w in ((a, b, c) for a in "PB" for b in "PB" for c in "PB") if len({(P if z == "P" else B)[x] for z, x in zip(w, l)}) == 3]
    assert good == [("P",) * 3, ("B",) * 3]
print("2. 840 joints; if all three heads of a joint are used, all three are plain or all three bobbed")
# 3. plain everywhere: 360 courses of 7; changing one joint changes the number of cycles by 0 or 2
def cycles(N):
    left = set(N); n = 0
    while left:
        n += 1; s = next(iter(left))
        while s in left: left.discard(s); s = N[s]
    return n
assert cycles(P) == 360; rnd = Random(1); N = dict(P); n = 360; seen = {}; low = 360
for _ in range(4000):
    j = rnd.choice(J); b = N[next(iter(j))] == B[next(iter(j))]
    for x in j: N[x] = (P if b else B)[x]
    m = cycles(N); assert abs(m - n) in (0, 2); seen[m - n] = seen.get(m - n, 0) + 1; n = m; low = min(low, m)
print("3. plain everywhere: 360 blocks. 4000 joints changed one after the other, drawn by chance: change of the number of blocks", dict(sorted(seen.items())), "| fewest met:", low, "| always even")
# 4. how many bells fix the row
from itertools import combinations
for k in (3, 4, 5):
    sizes = set()
    for W in combinations(range(1, 8), k):
        d = {}
        for r in ROWS: d.setdefault(tuple(r.index(x) for x in W), []).append(r)
        sizes |= {(len(d), len(v)) for v in d.values()}
    print(f"4. {k} bells watched: (situations, rows that look the same) {sorted(sizes)}")
