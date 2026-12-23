"""cover2.py K FILE [one] : CNF for the general case (two.cpp): at most K of the 144 Q-sets, no block with plains of both kinds, every block touched; with 'one': all blocks but one touched, all in course (S B B S)."""
import sys
from cover import change, lead
def structure():
    "leads in and out of course: Q-set and bob block of each; a bob block and its reverse get the same number"
    rows = [tuple(range(7)), (0, 2, 1, 3, 4, 5, 6)]; ix = {r: i for i, r in enumerate(rows)}; P, B = {}, {}
    for r in rows:
        for D, b in ((P, False), (B, True)):
            n = lead(r, b)
            if n not in ix: ix[n] = len(rows); rows.append(n)
            D[ix[r]] = ix[n]
    assert len(rows) == 720
    even = [sum(r[a] > r[b] for a in range(7) for b in range(a + 1, 7)) % 2 == 0 for r in rows]; back = {b: i for i, b in B.items()}
    def full(x):
        s = set(); y = x
        while True:
            r = rows[y]
            for p in [3, 1] + [7, 1] * 5 + [3, 1]: s.add(r); r = change(r, {p})
            y = B[y]
            if y == x: return frozenset(s)
    q = {}; Q = []; bn = {}; b = {}
    for i in range(720):
        if i not in q:
            o = []; x = i
            while x not in q: q[x] = len(Q); o.append(x); x = back[P[x]]
            Q.append(o)
        if i not in b:
            k = bn.setdefault(full(i), len(bn)); x = i
            while x not in b: b[x] = k; x = B[x]
    assert len(Q) == 144 and len(bn) == 120; return rows, P, B, q, Q, b, even
def atmost(lits, K, nv, cl):
    c = {}
    for i in range(1, len(lits) + 1):
        for j in range(1, min(i, K + 1) + 1): nv += 1; c[i, j] = nv
    for (i, j), v in c.items():
        if (i - 1, j) in c: cl.append([-c[i - 1, j], v])
        if j == 1: cl.append([-lits[i - 1], v])
        elif (i - 1, j - 1) in c: cl.append([-lits[i - 1], -c[i - 1, j - 1], v])
    cl.append([-c[len(lits), K + 1]]); return nv
if __name__ == '__main__':
    K = int(sys.argv[1]); rows, P, B, q, Q, b, even = structure(); cl = []; side = lambda k: 145 + k; nv = 144 + 120                 # side = the block is rung out of course
    touch = {k: [] for k in range(120)}
    for x in range(720): touch[b[x]].append(q[x] + 1); cl.append([-q[x] - 1, side(b[x]) * (-1 if even[x] else 1)])
    for k, t in touch.items(): assert len(set(t)) == 6; cl.append(t)
    nv = atmost(range(1, 145), K, nv, cl)
    with open(sys.argv[2], 'w') as f: print('p cnf', nv, len(cl), file=f); [print(*x, 0, file=f) for x in cl]
