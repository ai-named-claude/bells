"""cnf.py S n FILE [SYMMETRY ...] : is there a rule for S sages in a row with n symbols? As a formula for a SAT solver. By Claude, an AI, 30 December 2026. CC0.
SYMMETRY = permutation of the names : permutation of the symbols [: r], e.g. 12340:012 or 10234:102 ; with r the row is turned round as well. The rule then has to stay the same under it."""
import sys, itertools
from sages import *
def build(S, n, sym=()):
    V = views(S); R = rows(S); num = {}; C = []
    def var(*k): return num.setdefault(k, len(num) + 1)
    x = lambda v, s: var('x', v, s)
    for v in V:
        C.append([x(v, s) for s in range(n)]); C += [[-x(v, a), -x(v, b)] for a, b in itertools.combinations(range(n), 2)]
    # ge(r, s, k): at least k of the slips of row r carry s. Both directions, over all subsets of the S views
    for r in R:
        W = [view(r, i) for i in range(S)]
        for s in range(n):
            for k in range(1, S + 1):
                g = var('ge', r, s, k)
                for T in itertools.combinations(W, k): C.append([-x(v, s) for v in T] + [g])
                for T in itertools.combinations(W, S - k + 1): C.append([x(v, s) for v in T] + [-g])
    pairs = {tuple(sorted(p)) for g in groups(S).values() for p in itertools.combinations(g, 2)}
    for a, b in sorted(pairs):
        D = []
        for s in range(n):
            for k in range(1, S + 1):
                d = var('d', a, b, s, k); p, q = var('ge', a, s, k), var('ge', b, s, k); C += [[-d, p, q], [-d, -p, -q]]; D.append(d)
        C.append(D)
    for t in sym:
        f = t.split(':'); p = [int(c) for c in f[0]] + [-1]; q = [int(c) for c in f[1]]; turn = len(f) > 2
        for v in V:
            w = (p[v[0]], p[v[1]], p[v[2]]); w = (w[0], w[2], w[1]) if turn else w
            for s in range(n): C.append([-x(v, s), x(w, q[s])])
    return num, C, len(pairs)
if __name__ == '__main__':
    S, n, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; num, C, np = build(S, n, sys.argv[4:])
    with open(out, 'w') as f: f.write(f'p cnf {len(num)} {len(C)}\n' + ''.join(' '.join(map(str, c)) + ' 0\n' for c in C))
    print(len(views(S)), 'views,', np, 'pairs of rows,', len(num), 'variables,', len(C), 'clauses')
