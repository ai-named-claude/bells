"""expected.py KINDS LIST... : for each group NAME=GENS of the lists: the known kinds whose ring numbers (in the stored setting of the exchanges) are kept by a group of that class. These a run of numsym.cpp has to find by itself."""
import itertools, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from field_sym import maps, rings, num
K = [set(num[x] for x in l.split()) for l in open(sys.argv[1])]; F = [[sum(num[x] in S for x in o) for o, i in rings] for S in K]; keep = [set() for _ in K]
for g, z, m, r in maps():
    for k, n in enumerate(F):
        if all(n[r[x]] == n[x] for x in range(840)): keep[k].add(g)
def conj(h, g): # h g h^-1
    o = [''] * 7
    for a in range(7): o[int(h[a]) - 1] = h[int(g[a]) - 1]
    return ''.join(o)
S7 = [''.join(p) for p in itertools.permutations('1234567')]
for f in sys.argv[2:]:
    for l in open(f):
        n, g = l.strip().split('='); G = g.split('+'); C = {tuple(conj(h, x) for x in G) for h in S7}
        print(n, ' '.join(str(k + 1) for k in range(len(K)) if any(all(x in keep[k] for x in c) for c in C)), flush=True)
