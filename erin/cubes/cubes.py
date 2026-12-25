"""cubes.py KINDS : the 70 cubes. Checks by program:
 1. The 840 sixes fall into 70 classes of 12 (same four last bells, same parity of their order). The 3 starts of a six differ in the bell that is in second place: the COLOUR, one of the three front bells.
 2. Every start stands in one ring as a start and in one as a follower. In one class the 12 sixes are the edges of a graph whose 8 corners are the 4 "out" and the 4 "in" threes: the graph of a cube.
 3. The out ring and the colour: a ring is (corner, colour) of one cube on its out side and (corner, colour) of another cube on its in side.
 4. So n(ring) = number of edges with that colour at that corner, and in every cube and colour: sum over the 4 out corners = sum over the 4 in corners = number of edges with that colour.
 5. From the place notation: which places give the corners and the colour, which edge a joint leads to, and when plain and bob can join what arrives with what goes on."""
import sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tiles import rings, even
outr = {}; inr = {}
for r, (o, i) in enumerate(rings):
    for s in o: outr[s] = r
    for s in i: inr[s] = r
S = sorted(outr); assert len(S) == 2520 and set(S) == set(inr)
def six(s): return s[3:]
def tile(s): f = s[3:]; return ''.join(sorted(f)), even(f)
tiles = collections.defaultdict(list)
for s in S: tiles[tile(s)].append(s)
assert len(tiles) == 70 and all(len(v) == 36 and len({six(s) for s in v}) == 12 for v in tiles.values())
# corners: starts of one tile with the same place in an out three / in three, whatever the colour
corner_o = {s: (tile(s), 'o', s[4]) for s in S}                   # the bell that leaves
groups = collections.defaultdict(set)
for s in S: groups[(tile(s), inr[s])].add(s)
incol = {}
for t, v in tiles.items():
    # out corner = rings (X; u, *) with the same X, u; in corner = rings with the same X and v
    from collections import defaultdict
    E = {}
    for s in v: E.setdefault(six(s), []).append(s)
    oc = defaultdict(set); ic = defaultdict(set)
    from tables import where
    for x, ss in E.items():
        a = {(where[outr[s]][0], where[outr[s]][1]) for s in ss}; b = {(where[inr[s]][0], where[inr[s]][2]) for s in ss}; assert len(a) == 1 == len(b)      # the corners of an edge do not depend on the colour
        oc[a.pop()].add(x); ic[b.pop()].add(x)
        assert {where[outr[s]][2] for s in ss} == {where[inr[s]][1] for s in ss} == set('1234567') - set(t[0])                                                    # colours: the three other bells, on both sides
    assert len(oc) == 4 == len(ic) and all(len(e) == 3 for e in list(oc.values()) + list(ic.values()))
    pairs = {(p, q): len(oc[p] & ic[q]) for p in oc for q in ic}; assert sorted(pairs.values()) == [0] * 4 + [1] * 12 and all(sum(pairs[p, q] == 0 for q in ic) == 1 for p in oc)   # K4,4 without a perfect matching = the cube
    # the in colour is the out colour turned by a constant of the cube
    turn = {(where[outr[s]][2], where[inr[s]][1]) for s in v}; assert len(turn) == 3
comp = {}
def f(a):
    while comp.setdefault(a, a) != a: a = comp[a]
    return a
for o, i in rings:
    for w in (o, i):
        for x in w[1:]: comp[f(x)] = f(w[0])
C = collections.defaultdict(list)
for s in S: C[f(s)].append(s)
assert len(C) == 210 and all(len(v) == 12 and len({outr[s] for s in v}) == 4 == len({inr[s] for s in v}) for v in C.values())
# 5. plain and bob, from the place notation 3.1.3.1.3 and then 7 or 5: what the places mean, and which edges a joint can join
import itertools
def change(r, p):
    l = list(r); i = 0
    while i < 7:
        if i + 1 == p: i += 1
        else: l[i], l[i + 1] = l[i + 1], l[i]; i += 2
    return ''.join(l)
def after(s, last):
    for p in (3, 1, 3, 1, 3, last): s = change(s, p)
    return s
far = collections.defaultdict(set); lead = collections.defaultdict(dict)
for s in S:
    for call in (7, 5):
        t2 = after(s, call); assert t2[3] == s[1] and s[4] in t2[:3] and t2[1] == s[0]                        # place 2 has gone back and stands in 4; place 5 has come to the front; the next colour is the bell that was in 1
        (T1, e1), (T2, e2) = tile(s), tile(t2); assert set(T2) == set(T1) - {s[4]} | {s[1]}
        far[T1, e1, s[4], s[1]].add((T2, e2, t2[3], t2[1])); lead[T1, e1, s[4], s[1]][s, call] = t2
assert len(far) == 840 and all(len(v) == 1 for v in far.values()) and len({next(iter(v)) for v in far.values()}) == 840
for j, L in lead.items():
    a = sorted({s for s, c in L}); b = sorted(set(L.values())); assert len(a) == 3 == len(b); good = collections.Counter(); every = collections.Counter()
    for x in itertools.product((0, 1), repeat=3):
        for y in itertools.product((0, 1), repeat=3):
            A = [s for s, u in zip(a, x) if u]; B = {s for s, u in zip(b, y) if u}
            if len(A) == len(B): every[len(A)] += 1; good[len(A)] += any({L[s, c] for s, c in zip(A, w)} == B for w in itertools.product((7, 5), repeat=len(A)))
    assert dict(every) == {0: 1, 1: 9, 2: 9, 3: 1} and dict(good) == {0: 1, 1: 6, 2: 9, 3: 1}, (every, good)
print('70 cubes, 210 cube colours of 12 starts each, 840 joints; with 0, 2 or 3 edges on each side plain and bob always join them, with 1 in 6 of 9 cases')
if len(sys.argv) > 1:
    for k, l in enumerate(open(sys.argv[1]), 1):
        K = set(l.split()); n = [sum(x in K for x in o) for o, i in rings]; c = collections.Counter()
        for v in C.values():
            t = sum(x in K for x in v); assert t == sum(n[r] for r in {outr[s] for s in v}) == sum(n[r] for r in {inr[s] for s in v}); c[t] += 1
        print(k, 'edges of one colour in a cube:', ' '.join('%d:%d' % x for x in sorted(c.items())))
