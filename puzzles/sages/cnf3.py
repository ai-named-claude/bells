"""cnf3.py S n FILE [LENGTH [KIND]] : cnf2.py, and of all rules that differ only by the names of the sages, the names of the symbols and the direction of the row only the first in the order of the alphabet (lex-leader, compared over the first LENGTH views).
KIND leaves out demands, for tests. By Claude, an AI, 30 December 2026. CC0."""
import sys, itertools
from sages import *
import cnf2
def order(S):
    """the views in an order in which rows are completed early: always the view that completes the most, then the one with the most rows already begun"""
    R = [[view(r, i) for i in range(S)] for r in rows(S)]; V = views(S); done = set(); o = []; at = {v: [w for w in R if v in w] for v in V}
    while len(o) < len(V):
        v = max((v for v in V if v not in done), key=lambda v: (tuple(sorted((sum(u in done for u in w) for w in at[v]), reverse=True)), v)); o.append(v); done.add(v)
    return o
def symmetries(S, n):
    for p in itertools.permutations(range(S)):
        for q in itertools.permutations(range(n)):
            for turn in (0, 1): yield p, q, turn
def moved(v, p, turn):
    P = list(p) + [-1]; w = (P[v[0]], P[v[1]], P[v[2]]); return (w[0], w[2], w[1]) if turn else w
def leader(S, n, num, C, length):
    x = lambda v, s: num[('x', v, s)]; O = order(S)[:length]; k = 0
    for g, (p, q, turn) in enumerate(symmetries(S, n)):
        if g == 0: continue
        iq = [q.index(s) for s in range(n)]; before = None                   # the moved rule has at v the symbol q[rule at w], w = moved(v)
        for i, v in enumerate(O):
            w = moved(v, p, turn); same = num.setdefault(('eq', g, i), len(num) + 1); b = [] if before is None else [-before]
            for s in range(n):
                for t in range(s): C.append(b + [-x(v, s), -x(w, iq[t])])
                C.append(b + [-x(v, s), -x(w, iq[s]), same])
            before = same; k += 1
if __name__ == '__main__':
    S, n, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; L = int(sys.argv[4]) if len(sys.argv) > 4 else 30; num, C, np = cnf2.build(S, n); leader(S, n, num, C, L)
    with open(out, 'w') as f: f.write(f'p cnf {len(num)} {len(C)}\n' + ''.join(' '.join(map(str, c)) + ' 0\n' for c in C))
    print(len(num), 'variables,', len(C), 'clauses')
