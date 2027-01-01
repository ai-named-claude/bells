"""Twenty rows of five bells. Places 1 | 2 3 | 4 5, even rows only. Wanted: 20 rows in which every ordered pair of different bells stands exactly once
in places (2,4), once in (2,5), once in (3,4), once in (3,5). There are none. Every step of the proof by hand, looked at in all cases."""
from itertools import permutations, product
par = lambda r: sum(r[i] > r[j] for i in range(5) for j in range(i + 1, 5)) % 2
B = range(5); EV = [r for r in permutations(B) if par(r) == 0]
def block(a, m, where):
    """the four rows with bell a in place 2 (where=1) or 3 (where=2), when the bell in place 4 is b and the one in place 5 is m[b]"""
    out = []
    for b, c in m.items():
        rs = [r for r in EV if r[where] == a and r[3] == b and r[4] == c]; assert len(rs) == 1; out.append(rs[0])
    return out
def maps(a):
    o = [b for b in B if b != a]
    return [dict(zip(o, p)) for p in permutations(o) if all(x != y for x, y in zip(o, p))]
def kind(m): return "pairs" if all(m[m[b]] == b for b in m) else "ring"
# step 1: nine ways for each bell a in place 2: three with two pairs, six rings of four. In place 3 then: all four bells once, or two opposite bells of the ring twice
for w in (1, 2):
    for a in B:
        M = maps(a); assert len(M) == 9 and sum(kind(m) == "pairs" for m in M) == 3
        for m in M:
            col = sorted(r[3 - w] for r in block(a, m, w))
            if kind(m) == "pairs": assert col == sorted(m)
            else: assert col[0] == col[1] != col[2] == col[3] and m[m[col[0]]] == col[2]
# step 2, all pairs. If m_a has the pair b<->c, then the two others, d and e, have it too (once every map is made of pairs, in place 3 as well)
def rule(a, m):
    for r in block(a, m, 1):                                         # row (e|a,d|b,c): d in place 3 leads b to c, so, being made of pairs, also c to b
        p, _, d, b, c = r; back = [q for q in EV if q[2] == d and q[3] == c and q[4] == b and q[1] != d]
        assert sorted(q[1] for q in back) == sorted([p]) or len(back) == 1 and back[0][1] == p      # exactly one even row, and it has the bell of place 1 in place 2
        yield p, (b, c)                                              # so m_p leads c to b: the pair b<->c
for a in B:
    for m in maps(a):
        if kind(m) != "pairs": continue
        told = {}
        for x, (b, c) in rule(a, m): told.setdefault(x, set()).add(frozenset((b, c)))
        assert set(told) == set(m) and all(len(v) == 1 for v in told.values())
        b = min(m); c = m[b]; d, e = [x for x in m if x not in (b, c)]; assert told[d] == told[e] == {frozenset((b, c))} and told[b] == told[c] == {frozenset((d, e))}
        mb = {d: e, e: d, a: c, c: a}; again = dict(rule(b, mb)); assert set(again[d]) == {a, c}      # d would have b<->c and a<->c
# step 3, all rings. Two bells stand twice each in place 3; a and these two fill each other's columns
def ring(part, bells):
    """the ring of four that contains the given steps x -> y"""
    r = [dict(zip(bells, p)) for p in permutations(bells)]; r = [m for m in r if all(m[x] != x for x in m) and kind(m) == "ring" and all(m[x] == y for x, y in part)]
    assert len(r) == 1; return r[0]
for a in B:
    for m in maps(a):
        if kind(m) != "ring": continue
        rows = block(a, m, 1); two = sorted({r[2] for r in rows}); assert len(two) == 2; N = {(a, x): 2 for x in two}
        for x in two:                                                # column x: its ring, and who else stands in place 2
            mx = ring([(r[3], r[4]) for r in rows if r[2] == x], [b for b in B if b != x]); col = block(x, mx, 2)
            who = {r[1] for r in col}; y = [z for z in two if z != x][0]; assert who == {a, y} and sum(r[1] == y for r in col) == 2; N[y, x] = 2
            my = ring([(r[3], r[4]) for r in col if r[1] == y], [b for b in B if b != y]); ry = block(y, my, 1)
            assert {r[2] for r in ry} == {a, x}; N[y, a] = 2
        tri = [a] + two; assert N == {(u, v): 2 for u in tri for v in tri if u != v}                  # 12 rows: columns of these three bells are full
        for z in B:
            if z not in tri: assert len([v for v in B if v != z and v not in tri]) == 1                # only one bell left for place 3, but two are needed
print("the steps of the proof hold in all cases")
# the whole question by looking at everything: 9^5 choices, one for each bell in place 2
n = 0; best = 0; typ = {}
for ms in product(*[maps(a) for a in B]):
    rows = [r for a in B for r in block(a, ms[a], 1)]
    x = len({(r[2], r[3]) for r in rows}); y = len({(r[2], r[4]) for r in rows}); best = max(best, x + y); n += x == y == 20
    if x == 20: typ[y] = typ.get(y, 0) + 1
print("choices", 9 ** 5, "| with all four conditions:", n, "| most different pairs in (3,4) and (3,5) together:", best, "of 40 | with (3,4) right, pairs in (3,5):", dict(sorted(typ.items())))
# with odd rows allowed as well there are some: the 20 rows a*x + b of arithmetic modulo 5
S = [tuple((a * x + b) % 5 for x in B) for a in range(1, 5) for b in B]
assert all(len({(r[i], r[j]) for r in S}) == 20 for i in B for j in B if i != j); print("modulo 5, rows a*x+b: every two places right;", sum(par(r) for r in S), "of 20 rows are odd")
