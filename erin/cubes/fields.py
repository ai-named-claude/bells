"""fields.py KINDS : how many different patterns of ring numbers have the known kinds, up to the 5040 maps? Kinds with the same pattern stand together. (Numbers do not depend on the setting of the exchanges.)"""
import sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from field_sym import maps, rings, num
K = [set(num[x] for x in l.split()) for l in open(sys.argv[1])]; F = [tuple(sum(num[x] in S for x in o) for o, i in rings) for S in K]; best = [None] * len(F)
for g, z, m, r in maps():
    inv = [0] * 840
    for a, b in enumerate(r): inv[b] = a
    for k, n in enumerate(F):
        b = best[k]; x = None
        for j in range(840):                                  # compare digit by digit, stop early
            v = n[inv[j]]
            if b is None or v < b[j]: x = tuple(n[inv[q]] for q in range(840)); break
            if v > b[j]: break
        if x is not None: best[k] = x
d = collections.defaultdict(list)
for k, b in enumerate(best): d[b].append(k + 1)
print(len(d), 'patterns:', ' | '.join(' '.join(map(str, v)) for v in d.values()))
