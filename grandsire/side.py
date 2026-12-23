"""side.py K1 K2 N FILE : CNF: at least K1 Q-sets plained in course, at least K2 out of course, exactly N blocks out of course."""
import sys
from cover2 import atmost, structure
K1, K2, N = map(int, sys.argv[1:4]); rows, P, B, q, Q, b, even = structure(); side = lambda k: 145 + k; cl = [[-q[x] - 1, side(b[x]) * (-1 if even[x] else 1)] for x in range(720)]; nv = 264
ev = [i + 1 for i, o in enumerate(Q) if even[o[0]]]; od = [i + 1 for i, o in enumerate(Q) if not even[o[0]]]
if K1: nv = atmost([-x for x in ev], 72 - K1, nv, cl); cl.append([1])
if K2: nv = atmost([-x for x in od], 72 - K2, nv, cl)
nv = atmost([side(k) for k in range(120)], N, nv, cl); nv = atmost([-side(k) for k in range(120)], 120 - N, nv, cl)
with open(sys.argv[4], 'w') as f: print('p cnf', nv, len(cl), file=f); [print(*x, 0, file=f) for x in cl]
