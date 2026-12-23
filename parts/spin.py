"""spin.py METHOD CALLS... : the spin of an extent, a sign W, together with the crossings modulo 4 and the numbers of calls.
A swap of the places i and j is lifted to t = (e_i - e_j)/sqrt 2, where e_1, e_2 ... anticommute and have square 1. Then t t = 1, but the lifts of two swaps without a common place ANTIcommute.
A change is lifted to the product of its swaps from front to back. The product of all changes of an extent is the identity, and the product of the lifts is W = +1 or -1.
If an extent is n times the same part, W is the n-th power of the lift of the part's permutation: that is what a part end has to agree with.
Prints one possible set of values and the possible differences. In the column W: 0 for +1, 2 for -1 (everything is written modulo 4). Needs numpy, and pairs4.py beside it."""
import collections, itertools, sys
import numpy as np
from law import METHODS, Quotient, change, pn
from pairs4 import basis4, reduce4

I, X, Y, Z = np.eye(2), np.array([[0, 1], [1, 0]]), np.array([[0, -1j], [1j, 0]]), np.diag([1, -1])
def kron(*m):
    a = np.eye(1)
    for x in m: a = np.kron(a, x)
    return a
E = [kron(X, I, I), kron(Y, I, I), kron(Z, X, I), kron(Z, Y, I), kron(Z, Z, X), kron(Z, Z, Y), kron(Z, Z, Z)]


def lift(places, bells):
    M = np.eye(8, dtype=complex); f = [i for i in range(bells) if i + 1 not in places]
    for i, j in zip(f[::2], f[1::2]): M = M @ (E[i] - E[j]) / 2 ** .5
    return M


def lift_of(perm):
    """a lift of any permutation (r -> the row r); its powers are what counts"""
    r = list(range(len(perm))); M = np.eye(8, dtype=complex)
    for i in range(len(perm)):
        j = r.index(perm[i])
        while j > i: r[j - 1], r[j] = r[j], r[j - 1]; M = M @ (E[j - 1] - E[j]) / 2 ** .5; j -= 1
    return M


def table(name, calls, short=False):
    """columns: crossings of the pairs of bells (short: of the last two bells only), the calls, o = blocks that start from an odd row, k = blocks of the second kind (Stedman: slow sixes), W"""
    bells, treble, kinds = METHODS[name]; q = Quotient(name, calls, list(range(bells))); ch = [{c: pn(s) for c, s in k.items()} for k in kinds]
    pairs = [(bells - 2, bells - 1)] if short else list(itertools.combinations(range(int(treble), bells), 2)); names = [f'{a+1}{b+1}' for a, b in pairs] + list(calls) + ['o', 'k', 'W']; X = len(names); w = np.zeros((len(q.arcs), X), dtype=np.int16)
    block = [{c: np.linalg.multi_dot([np.eye(8), *(lift(p, bells) for p in ps)]) for c, ps in k.items()} for k in ch]
    for i, (s, c, y, sh, _) in enumerate(q.arcs):
        r, k = q.reps[s]
        for p in ch[k][c]:
            t = change(r, p)
            for j, (a, b) in enumerate(pairs): w[i, j] += (r.index(a) < r.index(b)) != (t.index(a) < t.index(b))
            r = t
        w[i, len(pairs) + calls.index(c)] = 1; r, k = q.reps[s]; w[i, -3] = sum(r[a] > r[b] for a in range(bells) for b in range(a + 1, bells)) % 2; w[i, -2] = k
    G, of = q.classes(); step = collections.defaultdict(list)
    for i, x in enumerate(q.arcs): step[x[0]].append(i)
    W = np.zeros((q.states, G + X), dtype=np.int16); known = [False] * q.states; known[0] = True; todo = [0]; tree = set(); M = [None] * q.states; M[0] = np.eye(8, dtype=complex)
    for x in todo:
        for i in step[x]:
            _, c, y, _, _ = q.arcs[i]
            if not known[y]: known[y] = True; W[y] = W[x]; W[y, of[i]] += 1; W[y, G:] += w[i]; M[y] = M[x] @ block[q.reps[x][1]][c]; todo.append(y); tree.add(i)
    rest = [i for i in range(len(q.arcs)) if i not in tree]; L = np.zeros((len(rest), G + X), dtype=np.int16)
    for j, i in enumerate(rest):
        x, c, y, _, _ = q.arcs[i]; L[j] = W[x] - W[y]; L[j, of[i]] += 1; L[j, G:] += w[i]
        z = np.trace(M[x] @ block[q.reps[x][1]][c] @ M[y].conj().T).real / 8; assert abs(abs(z) - 1) < 1e-6; L[j, -1] = 0 if z > 0 else 2
    return names, L, G


if __name__ == '__main__':
    short = '-s' in sys.argv
    for calls in [a for a in sys.argv[2:] if a != '-s']:
        names, L, G = table(sys.argv[1], calls, short); t = np.ones(L.shape[1], dtype=np.int16); t[G:] = 0; A, t, ok = reduce4(np.unique(L % 4, axis=0), range(G), t); one = (-t[G:]) % 4; D = basis4(A[:, G:])
        print(sys.argv[1], calls, 'possible' if ok else 'IMPOSSIBLE: not all rows once'); print('          ', ' '.join(f'{n:>2}' for n in names)); print('one       ', ' '.join(f'{x:2}' for x in one))
        for d in D: print('difference', ' '.join(f'{x:2}' for x in d))
