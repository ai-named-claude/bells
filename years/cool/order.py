#!/usr/bin/env python3
"""order.py SYSTEM OUT.npz : the laws of an ordered touch. Plain and bob always join an end at an even row with one at an odd row, a single joins two of the same kind. Without singles every end is therefore a beginning or a stop, once and for all,
and the 10080 ends fall into 1680 sets of 3 and 3, each of which must have as many beginnings as stops. For the 839 sixes other than the one of rounds, cut in one of 6 ways, that is a system over the integers: 2519 equations, 5034 unknowns.
This finds everything that it says modulo powers of 2, 3, 5 and 7: combinations y of the equations with y A = 0 modulo p^v. A selection of left-out sixes, the ends of the six of rounds and the singles must give 0 for each of them."""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '..')]
import numpy as np
def load(sysf):
    f = open(sysf); nq, nf, ne, ng = map(int, f.readline().split()); W = [tuple(map(int, f.readline().split())) for _ in range(nf)]; J = [f.readline().split() for _ in range(ne)]
    name = [f.readline().split() for _ in range(ne)]; par = lambda p: sum(p[i] > p[j] for i in range(7) for j in range(i + 1, 7)) % 2; P = [par(x[0]) for x in name]; N = [[int(x) for x in j[2:] if int(x) >= 0] for j in J]
    twin = {e: name.index(name[e]) for e in range(10080, ne)}
    comp = [-1] * ne; k = 0
    for e in range(10080):
        if comp[e] >= 0: continue
        comp[e] = k; st = [e]
        while st:
            a = st.pop()
            for b in N[a]:
                if P[b] != P[a] and comp[b] < 0: comp[b] = k; st.append(b)
        k += 1
    for e, f in twin.items(): assert comp[e] in (-1, comp[f]); comp[e] = comp[f]
    return nq, W, J, P, N, comp, k
def matrix(nq, W, P, comp, k):
    V = [i for i, w in enumerate(W) if w[1] >= 0 and w[0]]; A = np.zeros((k + nq - 1, len(V)), np.int64)
    for c, i in enumerate(V):
        for e in W[i][1:3]: A[comp[e], c] += 1 - 2 * P[e]
        A[k + W[i][0] - 1, c] = 1
    return V, A
def invariants(A, p, k):
    """rows y and exponents v with y A = 0 modulo p^v (v = k: for every power, as far as this shows)"""
    M = p ** k; n, m = A.shape; B = np.concatenate((A % M, np.eye(n, dtype=np.int64)), axis=1).astype(np.int32); out = []; free = np.arange(n); v = 0
    while len(free) and v < k:
        S = B[free][:, :m]; hit = np.flatnonzero((S % p ** (v + 1)).any(axis=0))
        if not len(hit): v += 1; continue
        for c in hit:
            col = B[free, c]; w = np.flatnonzero(col % p ** (v + 1))
            if not len(w): continue
            r = free[w[0]]; free = np.delete(free, w[0]); u = int(B[r, c]) // p ** v; B[r] = (B[r].astype(np.int64) * pow(u, -1, M)) % M; rows = free[B[free, c] != 0]; f = B[rows, c] // p ** v; B[rows] = (B[rows] - f[:, None].astype(np.int64) * B[r]) % M
            if v: out.append((v, B[r, m:].copy()))
    return [(v, y % p ** v) for v, y in out] + [(k, B[r, m:].copy()) for r in free]
if __name__ == '__main__':
    nq, W, J, P, N, comp, k = load(sys.argv[1]); V, A = matrix(nq, W, P, comp, k); print(A.shape, 'sets', k, flush=True); save = {}
    for p, e in ((2, 6), (3, 3), (5, 2), (7, 2)):
        I = invariants(A, p, e); print('modulo', p, {v: sum(x[0] == v for x in I) for v in sorted({x[0] for x in I})}, flush=True); save[f'v{p}'] = np.array([v for v, _ in I]); save[f'y{p}'] = np.array([y for _, y in I])
        for v, y in I: assert not ((y.astype(np.int64) @ A) % p ** v).any()
    np.savez_compressed(sys.argv[2], **save)
