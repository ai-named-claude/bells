"""stedman_numbers.py FILE ... : is the pattern of ring numbers of a bobs-only Stedman peal symmetric, like that of all known Erin solutions?
FILE: lines "1234567s b" (start of a six, slow or quick, call). For each file: how many of the 5040 maps (relabellings; odd ones with reading backwards) keep the numbers, how many keep the solution, and how many rings differ at the best map of each cycle type."""
import sys, os, itertools, collections
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'expect'))
import problem as P
from field_sym import cycles, orbits
M = P.stedman(); T = len(M['types']); rows = [p for p in itertools.permutations(range(1, 8)) if P.even(p)]
states = [(t, r) for t in range(T) for r in rows]; num = {s: i for i, s in enumerate(states)}
suc = [[num[(M['types'][t][c][1], P.move(r, M['types'][t][c][0]))] for c in ('plain', 'bob')] for t, r in states]
bybob = {b: i for i, (a, b) in enumerate(suc)}; out = [-1] * len(states); inn = [-1] * len(states); rings = []
for a in range(len(states)):
    if out[a] < 0:
        b = bybob[suc[a][0]]; c = bybob[suc[b][0]]; o = (a, b, c); i = tuple(suc[x][0] for x in o); k = len(rings); rings.append((o, i))
        for x in o: out[x] = k
        for x in i: inn[x] = k
Q = [P.changes(7, [(1,), (3,), (1,), (3,), (1,)]), P.changes(7, [(3,), (1,), (3,), (1,), (3,)])]        # row at the end of a quick, slow six
kind = [0, 1]                                                                                                      # type 0 of problem.py is the quick six
def back(s): t, r = states[s]; return t, P.move(r, Q[kind[t]])
def maps():
    for g in itertools.permutations(range(1, 8)):
        z = not P.even(g); m = []
        for s in range(len(states)):
            t, r = back(s) if z else states[s]; m.append(num[(t, tuple(g[b - 1] for b in r))])
        q = [(inn if z else out)[m[o[0]]] for o, i in rings]; yield g, z, m, q
sets = []
for f in sys.argv[1:]:
    S = set()
    for l in open(f): w = l.split()[0]; S.add(num[(0 if w[7:] == 'q' else 1, tuple(map(int, w[:7])))])
    n = [sum(x in S for x in o) for o, i in rings]; assert len(S) == 840 and n == [sum(x in S for x in i) for o, i in rings], f; sets.append((f, S, n))
res = [collections.defaultdict(lambda: 9999) for _ in sets]; keep = [[] for _ in sets]; own = [0] * len(sets); test = 0
for g, z, m, q in maps():
    if test < 40: test += 1; assert all((inn if z else out)[m[x]] == q[k] for k, (o, i) in enumerate(rings) for x in o)     # a ring stays together
    for k, (f, S, n) in enumerate(sets):
        d = sum(n[q[r]] != n[r] for r in range(len(rings))); c = cycles(''.join(map(str, g))); res[k][c] = min(res[k][c], d)
        if d == 0: keep[k].append(''.join(map(str, g))); own[k] += all(m[s] in S for s in S)
for k, (f, S, n) in enumerate(sets):
    print(os.path.basename(f), 'numbers', dict(collections.Counter(n)), 'kept by', len(keep[k]), 'bells in classes', orbits(keep[k]), 'solution itself by', own[k], '| fewest rings that differ:', ' '.join('%s:%d' % x for x in sorted(res[k].items(), key=lambda x: x[1])[1:9]))
