"""threelead.py : the blocks for the 24 part ends xxxx678 (PLANS 024.26). Which are three-lead courses, that is: every third lead plain and no other? Which can be joined completely by exchanging bobs and singles?"""
import collections
from join import *; from qjoin import blocks; from recount import PLANS
G = group(PLANS['024.26']); B = blocks(G, 15); inv = lambda g: ''.join(str(g.index(str(i)) + 1) for i in range(1, 8)); low = {}; count = collections.Counter(); ex = {}
def rep(r):
    if r not in low: low[r] = min(rename(g, r) for g in G)
    return low[r]
seen = set()
for start, part in B:
    hs = [start]
    for c in part: hs.append(lead(hs[-1], c)[-1])
    key = frozenset((rep(h), c) for h, c in zip(hs, part))
    if key in seen: continue
    seen.add(key); place = {rep(h): i for i, h in enumerate(hs[:-1])}; gens = [rename(hs[-1], inv(start))]
    for i, c in enumerate(part):
        if c == 'p': continue
        t = lead(hs[i], 's')[-1]; z = rename(t, inv(lead('1234567', 'b')[-1]))   # the lead that a bob takes to t
        assert lead(z, 'b')[-1] == t; j = place.get(rep(z))
        if j is not None and part[j] == c: gens.append(rename(z, inv(hs[j])))
    n = len(group(gens)); three = any(all((c == 'p') == (i % 3 == k) for i, c in enumerate(part)) for k in range(3)); count[three, n] += 1; ex[three, n] = part
for k, v in sorted(count.items()): print('three-lead course' if k[0] else 'other', '| parts that hang together:', k[1], '| blocks:', v, '| e.g.', ex[k])
