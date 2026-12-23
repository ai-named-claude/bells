"""counts.py METHOD CALLS M PART-END... : what one exact part must look like, modulo the prime M: k (the part end is g^k), the numbers of plains, bobs, singles, o = blocks that start from an odd row.
All equations  a k + b p + c b + ... = d  that hold for every set of calls with one row of each orbit are printed. Needs numpy, and law.py beside it."""
import collections, sys
import numpy as np
from law import METHODS, Quotient, part_ends


def equations(name, calls, g, m):
    q = Quotient(name, calls, g); G, of = q.classes(); names = ['k'] + [{'p': 'plains', 'b': 'bobs', 's': 'singles'}[c] for c in calls] + ['odd starts']; X = len(names); bells = q.bells
    even = all(sum(g[a] > g[b] for a in range(bells) for b in range(a + 1, bells)) % 2 == 0 for _ in (0,))
    if not q.reached or not q.all_rows: return None
    if not even: names[-1] = '-'
    w = np.zeros((len(q.arcs), X), dtype=np.int16); step = collections.defaultdict(list)
    for i, (s, c, y, sh, _) in enumerate(q.arcs):
        r = q.reps[s][0]; w[i, 0] = sh; w[i, 1 + calls.index(c)] = 1; step[s].append(i)
        if even: w[i, -1] = sum(r[a] > r[b] for a in range(bells) for b in range(a + 1, bells)) % 2
    W = np.zeros((q.states, G + X), dtype=np.int16); known = [False] * q.states; known[0] = True; todo = [0]; tree = set()
    for x in todo:
        for i in step[x]:
            y = q.arcs[i][2]
            if not known[y]: known[y] = True; W[y] = W[x]; W[y, of[i]] += 1; W[y, G:] += w[i]; todo.append(y); tree.add(i)
    rest = [i for i in range(len(q.arcs)) if i not in tree]; L = np.zeros((len(rest), G + X), dtype=np.int16)
    for j, i in enumerate(rest): x, _, y, _, _ = q.arcs[i]; L[j] = W[x] - W[y]; L[j, of[i]] += 1; L[j, G:] += w[i]
    A = np.unique(L % m, axis=0); A = np.vstack([A, np.array([[1] * G + [0] * X], dtype=np.int16)]); E = len(A) - 1; r = 0
    for c in range(G):
        o = np.nonzero(A[r:E, c])[0]
        if not len(o): continue
        o = o[0] + r
        if o != r: A[[r, o]] = A[[o, r]]
        A[r, c:] = A[r, c:] * pow(int(A[r, c]), -1, m) % m; o = np.nonzero(A[r + 1:, c])[0] + r + 1
        if len(o): A[o, c:] = (A[o, c:] - np.outer(A[o, c], A[r, c:])) % m
        r += 1
    if A[-1, :G].any(): return ['no set of calls has one row of each orbit']
    D = np.unique(A[r:E, G:], axis=0); one = -A[-1, G:] % m; out = []
    import itertools
    for a in itertools.product(range(m), repeat=X):
        if any(a) and next(x for x in a if x) == 1 and not (D @ np.array(a) % m).any(): out.append((a, int(one @ np.array(a) % m)))
    keep = []                                                                         # only independent ones, the short ones first
    span = {(0,) * (X + 1)}
    for a, d in sorted(out, key=lambda z: (sum(map(bool, z[0])), z)):
        v = a + (d,)
        if v not in span: span = {tuple((x + t * y) % m for x, y in zip(s, v)) for s in span for t in range(m)}; keep.append(' + '.join((f'{c}*' if c > 1 else '') + n for c, n in zip(a, names) if c) + f' = {d}')
    return keep


if __name__ == '__main__':
    name, calls, m = sys.argv[1], sys.argv[2], int(sys.argv[3]); bells, treble, _ = METHODS[name]
    for t, g in part_ends(bells, treble):
        pe = '+'.join(map(str, t))
        if (sys.argv[4:] and pe not in sys.argv[4:]) or np.lcm.reduce(t) % m: continue
        e = equations(name, calls, g, m); print(f'{name:18} {calls:4} {pe:12} modulo {m}:', 'cannot be' if e is None else '; '.join(e) or 'no equation', flush=True)
