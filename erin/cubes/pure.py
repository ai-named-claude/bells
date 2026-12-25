"""pure.py OUT [K] : DIMACS for weak solutions of Erin in which every ring is one-to-one (exactly one start, one follower), no symmetry assumed. The start 1234567 is chosen (no loss: relabelling).
K: only the rings of the first K tiles around a tile (0 = all): is there a contradiction in a small part already?"""
import itertools, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tiles import rows, rings, tile
out = sys.argv[1]; K = int(sys.argv[2]) if len(sys.argv) > 2 else 0
order = [tile('1234567')]; nb = {}
for o, i in rings: nb.setdefault(tile(o[0]), set()).add(tile(i[0]))
for t in order: order += sorted((x for x in nb[t] if x not in order), key=lambda t: (sorted(t[0]), t[1]))
use = set(order[:K] if K else order); var = {s: i + 1 for i, s in enumerate(rows)}; C = [[var['1234567']]]; six = {}
for s in rows: six.setdefault(s[3:], []).append(var[s])
one = lambda v: [list(v)] + [[-a, -b] for a, b in itertools.combinations(v, 2)]
for z, v in six.items():
    if tile('000' + z if False else [s for s in rows if s[3:] == z][0]) in use: C += one(v)
n = 0
for o, i in rings:
    if tile(o[0]) not in use or tile(i[0]) not in use: continue
    n += 1; a, b = [var[x] for x in o], [var[x] for x in i]; C += one(a) + one(b) + [[-a[j], b[j], b[(j + 2) % 3]] for j in range(3)] + [[-b[j], a[j], a[(j + 1) % 3]] for j in range(3)]
with open(out, 'w') as f: print('p cnf', len(var), len(C), file=f); [print(*c, 0, file=f) for c in C]
print('tiles', len(use), 'rings', n, 'clauses', len(C))
