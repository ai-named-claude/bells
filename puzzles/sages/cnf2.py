"""cnf2.py S n FILE [SYMMETRY ...] : the same question as cnf.py, written another way: every row has exactly one bag, and in no view two rows have the same bag. By Claude, an AI, 30 December 2026. CC0.
Symmetry of the symbols can be broken with fix=VIEWINDEX=SYMBOL,..."""
import sys, itertools
from sages import *
def build(S, n, sym=(), fix=()):
    V = views(S); R = rows(S); num = {}; C = []
    def var(*k): return num.setdefault(k, len(num) + 1)
    x = lambda v, s: var('x', v, s)
    for v in V: C.append([x(v, s) for s in range(n)]); C += [[-x(v, a), -x(v, b)] for a, b in itertools.combinations(range(n), 2)]
    bags = list(itertools.combinations_with_replacement(range(n), S))
    for r in R:
        W = [view(r, i) for i in range(S)]; B = [var('b', r, b) for b in bags]; C.append(B)
        for w in itertools.product(range(n), repeat=S): C.append([-x(v, s) for v, s in zip(W, w)] + [var('b', r, tuple(sorted(w)))])     # slips -> bag
        for b in bags:
            for s in range(n):
                k = b.count(s)
                if k == 0: C += [[-var('b', r, b), -x(v, s)] for v in W]
                else:                                                                        # exactly k slips with s: among any S-k+1 there is one, no k+1 have it
                    C += [[-var('b', r, b)] + [x(v, s) for v in T] for T in itertools.combinations(W, S - k + 1)]
                    C += [[-var('b', r, b)] + [-x(v, s) for v in T] for T in itertools.combinations(W, k + 1)]
        C += [[-p, -q] for p, q in itertools.combinations(B, 2)]
    pairs = {tuple(sorted(p)) for g in groups(S).values() for p in itertools.combinations(g, 2)}
    for a, b in sorted(pairs): C += [[-var('b', a, t), -var('b', b, t)] for t in bags]
    for t in sym:
        f = t.split(':'); p = [int(c) for c in f[0]] + [-1]; q = [int(c) for c in f[1]]; turn = len(f) > 2
        for v in V:
            w = (p[v[0]], p[v[1]], p[v[2]]); w = (w[0], w[2], w[1]) if turn else w
            for s in range(n): C.append([-x(v, s), x(w, q[s])])
    for v, s in fix: C.append([x(v, s)])
    return num, C, len(pairs)
if __name__ == '__main__':
    S, n, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; num, C, np = build(S, n, sys.argv[4:])
    with open(out, 'w') as f: f.write(f'p cnf {len(num)} {len(C)}\n' + ''.join(' '.join(map(str, c)) + ' 0\n' for c in C))
    print(len(num), 'variables,', len(C), 'clauses')
