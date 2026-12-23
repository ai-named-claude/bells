"""bounds.py : the simple bounds on the number of calls in a peal of Grandsire Triples, from the structure alone.
1. No plain leads: which blocks can bobs and singles join at all? If they stay in c separate worlds, at least (c - 1)/4 Q-sets must be plained, because a plained Q-set touches five blocks.
2. As few calls as possible: 72 plain courses (P-blocks), each bobbed Q-set joins at most five."""
from cover2 import structure
from build import single
import collections
rows, P, B, q, Q, b, even = structure(); ix = {r: i for i, r in enumerate(rows)}; S = [ix[single(r)] for r in rows]
up = list(range(120))
def f(x):
    while up[x] != x: up[x] = up[up[x]]; x = up[x]
    return x
for i in range(720): up[f(b[i])] = f(b[S[i]])
w = collections.defaultdict(list)
for k in range(120): w[f(k)].append(k)
print('bobs and singles only:', len(w), 'worlds of', sorted(map(len, w.values())), 'bob blocks'); W = {k: i for i, l in enumerate(w.values()) for k in l}
inv = collections.defaultdict(set)
for i, r in enumerate(rows): inv[W[b[i]]].add(tuple(sorted(r[5:])))
print('what the lead heads of a world have in common (bells in places 6 and 7, any order):', {k: (len(v), min(v)) for k, v in inv.items()})
for places in ((1, 2), (1, 3), (3, 4), (4, 5), (5, 6), (3, 5), (4, 6), (2, 3), (3, 6), (1, 4), (2, 4), (2, 5), (2, 6), (1, 5), (1, 6)):
    v = collections.defaultdict(set)
    for i, r in enumerate(rows): v[W[b[i]]].add(frozenset(r[p] for p in places))
    if all(len(x) == 1 for x in v.values()): print('kept in every world: the pair of bells in places', places[0] + 1, places[1] + 1, 'of the lead head')
print('worlds touched by one Q-set:', collections.Counter(len({W[b[x]] for x in o}) for o in Q)); c = len(w); K = -(-(c - 1) // 4); print(f'so at least {K} Q-sets plained = {5 * K} plain leads, at most {360 - 5 * K} calls')
seen = set(); n = 0
for i in range(360):
    if i not in seen:
        n += 1
        while i not in seen: seen.add(i); i = P[i]
evenleads = [i for i in range(720) if even[i]]; seen = set(); n = 0
for i in evenleads:
    if i not in seen:
        n += 1
        while i not in seen: seen.add(i); i = P[i]
print('plain courses in course:', n, '| at least', -(-(n - 2) // 4), 'Q-sets bobbed =', 5 * -(-(n - 2) // 4), 'calls if two singles or none join the last two blocks')
