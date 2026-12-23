"""half.py K N FILE : CNF: at least K Q-sets plained, exactly N of the 120 bob blocks rung out of course, no block with plains of both kinds."""
import sys
from cover2 import atmost, structure
K, N = int(sys.argv[1]), int(sys.argv[2]); rows, P, B, q, Q, b, even = structure(); side = lambda k: 145 + k; cl = [[-q[x] - 1, side(b[x]) * (-1 if even[x] else 1)] for x in range(720)]; nv = 264
nv = atmost([-x for x in range(1, 145)], 144 - K, nv, cl); nv = atmost([side(k) for k in range(120)], N, nv, cl); nv = atmost([-side(k) for k in range(120)], 120 - N, nv, cl); cl.append([1])
with open(sys.argv[3], 'w') as f: print('p cnf', nv, len(cl), file=f); [print(*x, 0, file=f) for x in cl]
