"""way11.py ONE THREE PAIRS PLAN OUT : from the plan of glue11.cpp to the input of ring11.cpp: for each course its pair, its kind and its nine bells, then for each way of a join where it begins (course, block, place), where it leads, its first row and its changes."""
import sys, ast
from glue11_in import load, sites, view
from join9 import JOINS
mir = lambda m: sum(1 << (9-k-1) for k in range(1, 9) if m >> (k-1) & 1)         # swap k of the join on nine bells -> swap 9-k
if __name__ == '__main__':
    S = [sites(load(f)) for f in sys.argv[1:3]]; special = {tuple(map(int, x.split(','))) for x in sys.argv[3].split()}; P = ast.literal_eval(open(sys.argv[4]).read()); kind = lambda q: int(q in special)
    Q = sorted(P['names']); num = {q: k for k, q in enumerate(Q)}; assert len(Q) == 55; W = []; used = set()
    for front, beta, where, k in P['joins']:
        far = set()
        for f, five, js, zf, zfive in JOINS[k]:
            q, z = (tuple(sorted(beta[x] for x in w[3:])) for w in (five, zfive)); r, b, i = S[kind(q)][where[q]]; r2, b2, i2 = S[kind(z)][where[z]]; v = [P['names'][q][x] for x in view(r)]
            assert tuple(v[:7]) == front+tuple(beta[x] for x in five[:3]) and (q, b, i) not in used; used.add((q, b, i)); far.add(frozenset(v[7:])); W.append((num[q], b, i, num[z], b2, i2, (front+tuple(beta[x] for x in five))[::-1], [mir(m) for m in js]))
        assert len(far) == 1 and not far.pop() & set(front+beta)
    with open(sys.argv[5], 'w') as o:
        print(len(Q), file=o)
        for q in Q: assert sorted(q+P['names'][q]) == list(range(11)); print(kind(q), *q, *P['names'][q], file=o)
        print(len(W), file=o)
        for q, b, i, z, b2, i2, start, js in W: print(q, b, i, z, b2, i2, *start, len(js), *js, file=o)
    print(len(P['joins']), 'joins,', len(W), 'ways')
