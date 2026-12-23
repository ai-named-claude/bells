"""explain.py METHOD CALLS PART-END MODULUS : law.py says NONE. Is there a counter against it that one can say in words?
Looks for f among sums of simple features of the row at the call: A [x before y], B [x in place i], C the sign of the row, K the kind of the block (Stedman); then D [x in place i and y in place j].
Then drops features one by one as long as the counter still forbids, and prints what is left. Needs numpy, and law.py beside it."""
import sys
import numpy as np
from law import METHODS, Quotient, part_ends, span


def sign(r): return sum(r[i] > r[j] for i in range(len(r)) for j in range(i + 1, len(r))) % 2


def features(family, bells, g):
    F = {}
    if 'P' in family:                                                                  # D, but only for two bells of one cycle of the part end
        def cyc(x):
            o = [x]
            while g[o[-1]] != x: o.append(g[o[-1]])
            return o
        F.update({f'{x+1} in {i+1}, {y+1} in {j+1}': (lambda r, k, x=x, i=i, y=y, j=j: r[i] == x and r[j] == y) for x in range(bells) for y in cyc(x) if y > x for i in range(bells) for j in range(bells) if i != j})
    if 'S' in family:                                                                  # P, only for rows of odd sign (counted beside P)
        F.update({'odd: ' + n: (lambda r, k, f=f: sign(r) and f(r, k)) for n, f in features('P', bells, g).items()})
    if 'A' in family: F.update({f'{x+1} before {y+1}': (lambda r, k, x=x, y=y: r.index(x) < r.index(y)) for x in range(bells) for y in range(x + 1, bells)})
    if 'B' in family: F.update({f'{x+1} in place {i+1}': (lambda r, k, x=x, i=i: r[i] == x) for x in range(bells) for i in range(bells)})
    if 'C' in family: F['sign'] = lambda r, k: sign(r)
    if 'K' in family: F['kind'] = lambda r, k: k
    if 'D' in family: F.update({f'{x+1} in {i+1}, {y+1} in {j+1}': (lambda r, k, x=x, i=i, y=y, j=j: r[i] == x and r[j] == y) for x in range(bells) for y in range(x + 1, bells) for i in range(bells) for j in range(bells) if i != j})
    return F


def forward(A, E, m, cols):
    """elimination in the first E rows of A over the given columns; the rows after them are reduced along"""
    r = 0
    for c in cols:
        q = np.nonzero(A[r:E, c])[0]
        if not len(q): continue
        q = q[0] + r
        if q != r: A[[r, q]] = A[[q, r]]
        A[r] = A[r] * pow(int(A[r, c]), -1, m) % m; o = np.nonzero(A[r + 1:, c])[0] + r + 1
        if len(o): A[o] = (A[o] - np.outer(A[o, c], A[r])) % m
        r += 1
        if r == E: break
    return r


class Problem:
    def __init__(self, name, calls, g, m, family):
        self.m = m; q = Quotient(name, calls, g); self.G, of = q.classes(); full = [None] * q.states; self.names, fs = zip(*features(family, q.bells, g).items())
        phi = {s: np.array([f(*s) for f in fs], dtype=np.int16) for s in q.orb}; G = self.G; rows = []
        at = {v: s for s, v in q.orb.items()}
        for i, (a, _, b, sh, _) in enumerate(q.arcs):
            for t in range(q.n):
                row = np.zeros(len(fs) + G + 1, dtype=np.int16); row[G:-1] = phi[at[b, (t + sh) % q.n]] - phi[at[a, t]]; row[of[i]] -= 1; rows.append(row)
        for a in range(q.states):
            for t in range(q.n): row = np.zeros(len(fs) + G + 1, dtype=np.int16); row[G:-1] = phi[at[a, (t + 1) % q.n]] - phi[at[a, t]]; row[-1] = -1; rows.append(row)
        # the classes stand first: once they are eliminated only the features and c are left, and T is written with them
        A = np.unique(np.array(rows) % m, axis=0); A = np.vstack([A, np.zeros((1, A.shape[1]), dtype=np.int16)]); A[-1, :G] = 1
        r = forward(A, len(A) - 1, m, range(G)); assert not A[-1, :G].any(); self.T = A[-1, G:].copy(); self.M = np.unique(A[r:-1, G:], axis=0)

    def kills(self, keep):
        """is there a counter with these features only, c = 1 and T = 0 (or c = 0 and T = 1)?"""
        keep = list(keep) + [len(self.names)]; m = self.m; A = np.vstack([np.unique(self.M[:, keep], axis=0), self.T[keep][None], np.eye(1, len(keep), len(keep) - 1, dtype=np.int16)]); E = len(A) - 2
        forward(A, E, m, range(len(keep))); zero = [(x, y) for x in range(m) for y in range(m) if not ((x * A[-2] + y * A[-1]) % m).any()]
        sp = span([(c, T) for c in range(m) for T in range(m) if all((x * T + y * c) % m == 0 for x, y in zero)], m); return (0, 1) in sp or (1, 0) in sp

    def values(self, keep):
        "the coefficients, if there is one solution with c = 1, T = 0 on a minimal set"
        keep = list(keep) + [len(self.names)]; m = self.m; B = np.vstack([self.M[:, keep], self.T[keep][None]]) % m; B = np.unique(B, axis=0); r = forward(B, len(B), m, range(len(keep) - 1)); B = B[:r]; x = np.zeros(len(keep), dtype=int); x[-1] = 1
        for row in B[::-1]: p = np.nonzero(row)[0][0]; x[p] = -int(row[p + 1:] @ x[p + 1:]) % m
        return x[:-1]


if __name__ == '__main__':
    name, calls, pe, m = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]); bells, treble, kinds = METHODS[name]
    g = next(g for t, g in part_ends(bells, treble) if '+'.join(map(str, t)) == pe)
    print(name, calls, 'part end', pe, 'modulo', m, '| 1..7 go to', *(x + 1 for x in g))
    for family in sys.argv[5:] or ['C', 'A', 'B', 'AC', 'ABCK', 'D', 'DCK']:
        P = Problem(name, calls, g, m, family); keep = list(range(len(P.names))); k = P.kills(keep); print('  family', family, len(keep), 'features:', 'a counter against it' if k else 'none', flush=True)
        if k:
            size = len(keep) // 2
            while size:
                i = 0
                while i < len(keep):
                    rest = keep[:i] + keep[i + size:]
                    if P.kills(rest): keep = rest
                    else: i += size
                size //= 2
            print('   ', ' + '.join(f'{v}*[{P.names[i]}]' for i, v in zip(keep, P.values(keep)))); break
