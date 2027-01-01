"""Second, independent count for the 20-piece puzzle: no cone, no exact numbers, no shared code.

Draw every way to divide the 20 corners of a dodecahedron into rings of five, neighbouring pairs and
single corners (at most 6 singles, at most 3 rings, as in the kit); for each ask a linear program for
a motion in which every joint that is not glued opens by at least 1; and, in the last column, for any
motion at all (then some pieces stay together although there is no glue: one can hold them by hand).
Count up to symmetry.
"""
import itertools, math, sys
import numpy as np
from collections import Counter, defaultdict
from scipy.optimize import linprog

f = (1 + 5**.5) / 2
V = [np.array(v, float) for v in itertools.product((1, -1), repeat=3)]
for a in (1, -1):
    for b in (1, -1):
        V += [np.array(v) for v in ((0, a/f, b*f), (a/f, b*f, 0), (b*f, 0, a/f))]
n = len(V); L = 2/f
E = [(i, j) for i in range(n) for j in range(i+1, n) if abs(np.linalg.norm(V[i]-V[j]) - L) < 1e-9]
assert (n, len(E)) == (20, 30)
nb = defaultdict(set)
for i, j in E: nb[i].add(j); nb[j].add(i)
rings = set()
for i in range(n):
    stack = [(i,)]
    while stack:
        q = stack.pop()
        if len(q) == 5:
            if q[0] in nb[q[-1]]: rings.add(frozenset(q))
            continue
        stack += [q + (w,) for w in nb[q[-1]] if w not in q]
rings = sorted(rings, key=sorted); assert len(rings) == 12

# symmetries of the graph (all of them are isometries for the dodecahedron: 120)
def autos():
    out = []
    order = [0]; 
    while len(order) < n: order.append(next(w for v in order for w in sorted(nb[v]) if w not in order))
    def go(k, m):
        if k == n: out.append(tuple(m[i] for i in range(n))); return
        v = order[k]; prev = [w for w in nb[v] if w in m]
        cand = set(range(n)) - set(m.values())
        for w in prev: cand &= nb[m[w]]
        for c in cand:
            if all((x in nb[v]) == (m[x] in nb[c]) for x in m): m[v] = c; go(k+1, m); del m[v]
    go(0, {}); return out
A = autos(); assert len(A) == 120

def opens(parts, least=1):
    """is there a motion in which each part moves as one and every other joint opens by >= least? (least 0: all openings together 1)"""
    who = {v: k for k, p in enumerate(parts) for v in p}; m = len(parts)
    free = [(i, j) for i, j in E if who[i] != who[j]]
    # unknowns: 3 numbers per part, one stretch per open joint
    Aeq = []; N = 3*m + len(free)
    for k, (i, j) in enumerate(free):
        for x in range(3):
            r = np.zeros(N); r[3*who[j]+x] += 1; r[3*who[i]+x] -= 1; r[3*m+k] = -(V[j][x]-V[i][x]); Aeq.append(r)
    for x in range(3): r = np.zeros(N); r[x] = 1; Aeq.append(r)
    if least == 0: r = np.zeros(N); r[3*m:] = 1; Aeq.append(r)
    beq = np.zeros(len(Aeq)); beq[-1] = 1 - least
    res = linprog(np.zeros(N), A_eq=np.array(Aeq), b_eq=beq, bounds=[(None, None)]*(3*m) + [(least, None)]*len(free), method="highs")
    assert res.status in (0, 2), res.message
    return res.status == 0

def matchings(left, singles):
    """all ways to divide the set `left` into neighbouring pairs and exactly `singles` single corners"""
    if not left: 
        if singles == 0: yield ()
        return
    v = min(left); rest = left - {v}
    if singles:
        for t in matchings(rest, singles-1): yield ((v,),) + t
    for w in sorted(nb[v] & rest):
        for t in matchings(rest - {w}, singles): yield ((v, w),) + t

key = lambda parts: min(tuple(sorted(tuple(sorted(a[v] for v in p)) for p in parts)) for a in A)
maxs = int(sys.argv[1]) if len(sys.argv) > 1 else 6
print("rings pairs singles | groupings up to symmetry | every piece moves on its own | comes apart at all")
for q in range(4):
    rs = [c for c in itertools.combinations(rings, q) if all(not x & y for x, y in itertools.combinations(c, 2))]
    # one ring set per symmetry class
    seen = {}
    for c in rs: seen.setdefault(min(tuple(sorted(tuple(sorted(a[v] for v in p)) for p in c)) for a in A), c)
    for s in range(maxs+1):
        if (20 - 5*q - s) % 2: continue
        classes = set()
        for c in seen.values():
            left = frozenset(range(n)) - frozenset().union(*c) if c else frozenset(range(n))
            for t in matchings(left, s): classes.add(key(tuple(map(tuple, c)) + t))
        good = [k for k in sorted(classes) if opens(k)]
        print(q, (20-5*q-s)//2, s, "|", len(classes), "|", len(good), "|", sum(opens(k, 0) for k in classes), flush=True)
