"""cover.py K FILE : writes a CNF: at most K of the 72 Q-sets touch all bob blocks but one. With 'sym' the left-out block is fixed; the least Q-set in use is not used for symmetry."""
import itertools, sys
def change(r, stay):
    r = list(r); i = 0
    while i < 7:
        if i + 1 in stay: i += 1
        else: r[i], r[i + 1] = r[i + 1], r[i]; i += 2
    return tuple(r)
def lead(r, bob):
    for p in [3, 1] + [7, 1] * 5 + ([3, 1] if bob else [7, 1]): r = change(r, {p})
    return r
def structure():
    rows = [tuple(range(7))]; ix = {rows[0]: 0}; P, B = [], []
    for r in rows:
        for L, b in ((P, False), (B, True)):
            n = lead(r, b)
            if n not in ix: ix[n] = len(rows); rows.append(n)
            L.append(ix[n])
    back = {b: i for i, b in enumerate(B)}
    def cycles(f):
        c = [-1] * len(rows); k = 0; out = []
        for i in range(len(rows)):
            if c[i] < 0:
                o = []; x = i
                while c[x] < 0: c[x] = k; o.append(x); x = f(x)
                out.append(o); k += 1
        return c, out
    return rows, ix, P, B, *cycles(lambda x: back[P[x]]), *cycles(lambda x: B[x])
if __name__ == '__main__':
    K = int(sys.argv[1]); rows, ix, P, B, q, Q, b, BL = structure(); cl = []; nv = len(Q)
    for x in BL[0]: cl.append([-q[x] - 1])
    for o in BL[1:]: cl.append([q[x] + 1 for x in o])
    c = {}
    for i in range(1, len(Q) + 1):
        for j in range(1, min(i, K + 1) + 1): nv += 1; c[i, j] = nv
    for (i, j), v in c.items():
        if (i - 1, j) in c: cl.append([-c[i - 1, j], v])
        if j == 1: cl.append([-i, v])
        elif (i - 1, j - 1) in c: cl.append([-i, -c[i - 1, j - 1], v])
    cl.append([-c[len(Q), K + 1]])
    with open(sys.argv[2], 'w') as f: print('p cnf', nv, len(cl), file=f); [print(*x, 0, file=f) for x in cl]
