"""twin.py K G FILE : half of the leads out of course, and the relabelling G (which turns in course into out of course) keeps the peal: at least K Q-sets on each side. G e.g. 1234576 (exchange 6 and 7)."""
import sys
from cover2 import atmost, structure
K, g = int(sys.argv[1]), [int(c) - 1 for c in sys.argv[2]]; rows, P, B, q, Q, b, even = structure(); ix = {r: i for i, r in enumerate(rows)}; side = lambda k: 145 + k; cl = [[-q[x] - 1, side(b[x]) * (-1 if even[x] else 1)] for x in range(720)]; nv = 264
m = {x: ix[tuple(g[v] for v in rows[x])] for x in range(720)}; assert all(even[x] != even[m[x]] for x in m)
for x in range(720): cl += [[-q[x] - 1, q[m[x]] + 1], [side(b[x]), side(b[m[x]])], [-side(b[x]), -side(b[m[x]])]]
cl = [list(c) for c in dict.fromkeys(map(tuple, cl))]; ev = [i + 1 for i, o in enumerate(Q) if even[o[0]]]; nv = atmost([-x for x in ev], 72 - K, nv, cl)
with open(sys.argv[3], 'w') as f: print('p cnf', nv, len(cl), file=f); [print(*x, 0, file=f) for x in cl]
