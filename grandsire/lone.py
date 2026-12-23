"""lone.py FILE : case K2 = 1 of split.py for 30 Q-sets, posed better. One Q-set is plained out of course (all are alike, so it may be any one); its five blocks are out of course, the other 115 in course, and 29 Q-sets that avoid those five must join them.
Writes FILE (formula), FILE.st, FILE.sy for two_sat."""
import subprocess, sys
from cover2 import atmost, structure
rows, P, B, q, Q, b, even = structure(); o = next(i for i, x in enumerate(Q) if not even[x[0]]); dead = {b[x] for x in Q[o]}; side = lambda k: 145 + k; cl = [[o + 1]]; nv = 264
free = [i for i, x in enumerate(Q) if even[x[0]] and not {b[y] for y in x} & dead]
cl += [[-i - 1] for i in range(144) if i != o and i not in free] + [[side(k) if k in dead else -side(k)] for k in range(120)]
for k in range(120):
    if k not in dead: cl.append([i + 1 for i in free if k in {b[y] for y in Q[i]}])
nv = atmost([i + 1 for i in free], 29, nv, cl)
with open(sys.argv[1], 'w') as f: print('p cnf', nv, len(cl), file=f); [print(*x, 0, file=f) for x in cl]
subprocess.run([sys.executable, 'structure2.py', sys.argv[1], str(o)], check=True); print('free Q-sets', len(free))
