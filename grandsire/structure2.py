"""structure2.py FILE FIXED... : writes FILE.st (leads: next after a plain, after a bob, Q-set, bob block, out of course) and FILE.sy (the relabellings of the bells that keep the Q-sets FIXED, as permutations of the 144 Q-sets)."""
import itertools, sys
from cover2 import structure
rows, P, B, q, Q, b, even = structure(); ix = {r: i for i, r in enumerate(rows)}; fixed = set(map(int, sys.argv[2:]))
print(*(f'{P[i]} {B[i]} {q[i]} {b[i]} {int(not even[i])}' for i in range(720)), sep='\n', file=open(sys.argv[1] + '.st', 'w')); n = 0
with open(sys.argv[1] + '.sy', 'w') as f:
    for g in itertools.permutations(range(1, 7)):
        g = (0,) + g; m = [q[ix[tuple(g[x] for x in rows[o[0]])]] for o in Q]
        if {m[x] for x in fixed} == fixed: print(*m, file=f); n += 1
print('symmetries', n, 'Q-set 0 is', 'in course' if even[Q[0][0]] else 'out of course')
