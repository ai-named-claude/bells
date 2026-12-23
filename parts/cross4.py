"""cross4.py METHOD... : how often can two bells (not the treble) cross in an extent, modulo 4? In an exact part of even order that exchanges them it must be 2 modulo 4.
All sets of round blocks with every row once are combinations of loops of calls; elimination modulo 4 gives the values that such combinations can have. Needs numpy, and law.py beside it."""
import collections, sys
import numpy as np
from law import METHODS, Quotient, change, pn


def loops_with(q, weight):
    """as Quotient.loops, with weight(arc number) in the last column in place of the shift"""
    G, of = q.classes(); step = collections.defaultdict(list)
    for i, x in enumerate(q.arcs): step[x[0]].append(i)
    W = np.zeros((q.states, G + 1), dtype=np.int16); known = [False] * q.states; known[0] = True; todo = [0]; tree = set()
    for x in todo:
        for i in step[x]:
            y = q.arcs[i][2]
            if not known[y]: known[y] = True; W[y] = W[x]; W[y, of[i]] += 1; W[y, G] += weight[i]; todo.append(y); tree.add(i)
    rest = [i for i in range(len(q.arcs)) if i not in tree]; L = np.zeros((len(rest), G + 1), dtype=np.int16)
    for j, i in enumerate(rest): x, _, y, _, _ = q.arcs[i]; L[j] = W[x] - W[y]; L[j, of[i]] += 1; L[j, G] += weight[i]
    return L


def values4(L):
    """all x modulo 4 for which (1...1, x) is a combination of the rows of L modulo 4"""
    n = L.shape[1]; A = np.unique(L % 4, axis=0); t = np.ones(n, dtype=np.int16); t[-1] = 0
    for c in range(n - 1):
        for unit in (True, False):                                                     # first a pivot 1 or 3, else a pivot 2
            q = np.nonzero(A[:, c] % 2 if unit else A[:, c])[0]
            if len(q): break
        else:
            if t[c]: return []
            continue
        p = A[q[0]].copy(); A = np.delete(A, q[0], 0)
        if unit:
            p = p * int(p[c]) % 4; A = (A - np.outer(A[:, c], p)) % 4; t = (t - t[c] * p) % 4
        else:
            if t[c] % 2: return []
            A = (A - np.outer(A[:, c] // 2, p)) % 4; A = np.vstack([A, 2 * p % 4]); t = (t - (t[c] // 2) * p) % 4
        A = A[A.any(1)]
    free = {0} | {int(x) for x in A[:, -1]}; span = {(a * x) % 4 for a in range(4) for x in free}; span = {(x + y) % 4 for x in span for y in span}
    return sorted((int(-t[-1]) + x) % 4 for x in span)


def crossings(name, calls, a, b):
    bells, treble, kinds = METHODS[name]; q = Quotient(name, calls, list(range(bells))); ch = [{c: pn(s) for c, s in k.items()} for k in kinds]; w = []
    if not q.all_rows: return None
    for s, c, y, sh, _ in q.arcs:
        r, k = q.reps[s]; n = 0
        for p in ch[k][c]: t = change(r, p); n += (r.index(a) < r.index(b)) != (t.index(a) < t.index(b)); r = t
        w.append(n)
    return values4(loops_with(q, w))


if __name__ == '__main__':
    for name in sys.argv[1:]:
        b = METHODS[name][0]
        for calls in ('pb', 'ps', 'pbs'):
            if set(calls) <= set(METHODS[name][2][0]): x = crossings(name, calls, b - 1, b - 2); print(f'{name:18} {calls:4}', 'not all rows can come' if x is None else f'crossings of two bells modulo 4: {x}', flush=True)
