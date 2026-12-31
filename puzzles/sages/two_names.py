"""two_names.py KIND S n FILE : is there a rule for S sages with n symbols in which everybody looks at the same two of the three names?
KIND: row-lr, row-lx, circle-lr, circle-lx, with l = the left neighbour, r = the right one, x = the own name. (Own and right is the mirror image of left and own.)
The two sages at the ends of a row may write what they like. As a formula for a SAT solver.
two_names.py KIND S n check ANSWER : reads the solver's answer and checks the rule with the words of the puzzle. By Claude, an AI, 30 December 2026. CC0."""
import sys, itertools
def seatings(kind, S):
    if kind.startswith('row'): return list(itertools.permutations(range(S)))
    return [(0,) + p for p in itertools.permutations(range(1, S))]
def view(kind, t, i):
    if kind.startswith('row'): return t[i], t[i - 1] if i else -1, t[i + 1] if i + 1 < len(t) else -1
    return t[i], t[i - 1], t[(i + 1) % len(t)]
def key(kind, v):
    x, l, r = v
    if -1 in v: return ('end',) + v
    return ('lr', l, r) if kind.endswith('lr') else ('lx', l, x)
def build(kind, S, n):
    num = {}; C = []; R = seatings(kind, S)
    def var(*k): return num.setdefault(k, len(num) + 1)
    K = sorted({key(kind, view(kind, t, i)) for t in R for i in range(S)}); x = lambda k, s: var('x', k, s); g = {}
    for k in K: C.append([x(k, s) for s in range(n)]); C += [[-x(k, a), -x(k, b)] for a, b in itertools.combinations(range(n), 2)]
    # the names of the symbols: the first symbol of the list is 0, and a new one is always the smallest unused one
    P = [k for k in K if k[0] != 'end']
    for i in range(min(n - 1, len(P))):
        for s in range(i + 1, n): C.append([-x(P[i], s)] + ([x(P[j], s - 1) for j in range(i)] if i else []))
    for t in R:
        W = [key(kind, view(kind, t, i)) for i in range(S)]
        for i in range(S): g.setdefault(view(kind, t, i), []).append(t)
        for s in range(n):
            for k in range(1, S + 1):
                e = var('ge', t, s, k)
                for T in itertools.combinations(W, k): C.append([-x(v, s) for v in T] + [e])
                for T in itertools.combinations(W, S - k + 1): C.append([x(v, s) for v in T] + [-e])
    pairs = sorted({tuple(sorted(p)) for h in g.values() for p in itertools.combinations(h, 2)})
    for a, b in pairs:
        D = []
        for s in range(n):
            for k in range(1, S + 1):
                d = var('d', a, b, s, k); p, q = var('ge', a, s, k), var('ge', b, s, k); C += [[-d, p, q], [-d, -p, -q]]; D.append(d)
        C.append(D)
    return num, C, len(pairs), K
if __name__ == '__main__':
    kind, S, n, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; num, C, np, K = build(kind, S, n)
    if out != 'check':
        with open(out, 'w') as f: f.write(f'p cnf {len(num)} {len(C)}\n' + ''.join(' '.join(map(str, c)) + ' 0\n' for c in C))
        print(kind, S, 'sages,', n, 'symbols:', len(K), 'things to write about,', np, 'pairs of seatings,', len(num), 'variables,', len(C), 'clauses')
    else:
        t = open(sys.argv[5]).read(); head = f'{kind} {S} sages, {n} symbols: '
        if 's UNSATISFIABLE' in t: print(head + 'no such rule'); sys.exit()
        if 's SATISFIABLE' not in t: print(head + 'no answer'); sys.exit()
        on = {int(a) for l in t.splitlines() if l.startswith('v') for a in l[1:].split() if int(a) > 0}
        rule = {k: [s for s in range(n) if num['x', k, s] in on] for k in K}; assert all(len(s) == 1 for s in rule.values())
        R = seatings(kind, S); g = {}
        for r in R:
            for i in range(S): g.setdefault(view(kind, r, i), []).append(tuple(sorted(rule[key(kind, view(kind, r, j))][0] for j in range(S))))
        assert all(len(set(h)) == len(h) for h in g.values()), 'the rule does not work'
        print(head + 'there is a rule, checked;', len(g), 'views')
