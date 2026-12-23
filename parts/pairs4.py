"""pairs4.py METHOD CALLS : for ALL pairs of bells at once, how often they cross in an extent, modulo 4, together with the numbers of bobs and singles.
Prints one possible set of values and a basis of the differences between possible ones. Needs numpy, and cross4.py beside it."""
import collections, itertools, sys
import numpy as np
from law import METHODS, Quotient, change, pn


def table(name, calls):
    bells, treble, kinds = METHODS[name]; q = Quotient(name, calls, list(range(bells))); ch = [{c: pn(s) for c, s in k.items()} for k in kinds]
    pairs = list(itertools.combinations(range(int(treble), bells), 2)); names = [f'{a+1}{b+1}' for a, b in pairs] + ['b', 's']; w = np.zeros((len(q.arcs), len(names)), dtype=np.int16)
    for i, (s, c, y, sh, _) in enumerate(q.arcs):
        r, k = q.reps[s]
        for p in ch[k][c]:
            t = change(r, p)
            for j, (a, b) in enumerate(pairs): w[i, j] += (r.index(a) < r.index(b)) != (t.index(a) < t.index(b))
            r = t
        w[i, -2] = c == 'b'; w[i, -1] = c == 's'
    G, of = q.classes(); step = collections.defaultdict(list); X = len(names)
    for i, x in enumerate(q.arcs): step[x[0]].append(i)
    W = np.zeros((q.states, G + X), dtype=np.int16); known = [False] * q.states; known[0] = True; todo = [0]; tree = set()
    for x in todo:
        for i in step[x]:
            y = q.arcs[i][2]
            if not known[y]: known[y] = True; W[y] = W[x]; W[y, of[i]] += 1; W[y, G:] += w[i]; todo.append(y); tree.add(i)
    rest = [i for i in range(len(q.arcs)) if i not in tree]; L = np.zeros((len(rest), G + X), dtype=np.int16)
    for j, i in enumerate(rest): x, _, y, _, _ = q.arcs[i]; L[j] = W[x] - W[y]; L[j, of[i]] += 1; L[j, G:] += w[i]
    return names, L, G


def reduce4(A, cols, t):
    """elimination modulo 4 over the columns; t is reduced along. Gives what is left of A (0 in these columns), t, and whether t could be made 0 there"""
    ok = True
    for c in cols:
        q = np.nonzero(A[:, c] % 2)[0]; unit = len(q) > 0
        if not unit: q = np.nonzero(A[:, c])[0]
        if not len(q): ok &= not t[c]; continue
        p = A[q[0]].copy(); A = np.delete(A, q[0], 0)
        if unit: p = p * int(p[c]) % 4; A = (A - np.outer(A[:, c], p)) % 4; t = (t - t[c] * p) % 4
        else:
            ok &= not t[c] % 2; A = (A - np.outer(A[:, c] // 2, p)) % 4; A = np.vstack([A, 2 * p % 4]); t = (t - (t[c] // 2) * p) % 4
        A = A[A.any(1)]
    return A, t, ok


def basis4(A):
    out = []; n = A.shape[1]; A = np.unique(A % 4, axis=0); A = A[A.any(1)]
    for c in range(n):
        while True:
            q = np.nonzero(A[:, c] % 2)[0] if len(A) else []; unit = len(q) > 0
            if not unit: q = np.nonzero(A[:, c])[0] if len(A) else []
            if not len(q): break
            p = A[q[0]].copy(); A = np.delete(A, q[0], 0)
            if unit: p = p * int(p[c]) % 4; A = (A - np.outer(A[:, c], p)) % 4
            else: A = np.vstack([(A - np.outer(A[:, c] // 2, p)) % 4, 2 * p[None] % 4])
            A = np.unique(A, axis=0); A = A[A.any(1)]; out.append(p); break
    return out


if __name__ == '__main__':
    names, L, G = table(sys.argv[1], sys.argv[2]); t = np.ones(L.shape[1], dtype=np.int16); t[G:] = 0; A, t, ok = reduce4(np.unique(L % 4, axis=0), range(G), t); one = (-t[G:]) % 4; D = basis4(A[:, G:])
    print(sys.argv[1], sys.argv[2], 'possible' if ok else 'IMPOSSIBLE: not all rows once'); print('          ', ' '.join(f'{n:>2}' for n in names)); print('one       ', ' '.join(f'{x:2}' for x in one))
    for d in D: print('difference', ' '.join(f'{x:2}' for x in d))
