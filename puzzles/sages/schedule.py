#!/usr/bin/env python3
"""schedule.py : rules that come from a colouring of the pairs of names (schedules.txt), checked with the words of the puzzle alone (check.py). By Claude, an AI, 30 December 2026. CC0.
In a row: a sage at an end writes the colour of the pair (myself, my neighbour), a sage in the middle the colour of the pair (left neighbour, right neighbour). On a circle: the colour of the pair (myself, my left neighbour).
The slips are then the colours of a closed round trip through all names. Also: how many round trips have the same colours, the 10 + 20 + 30 of the schedule for six, and the step from the trip back to the row."""
import itertools, math, os, sys
from collections import Counter, defaultdict
from check import check, must
H = os.path.dirname(os.path.abspath(__file__)); pair = lambda a, b: (min(a, b), max(a, b))
def read():
    for l in open(os.path.join(H, 'schedules.txt')):
        if l[0] == '#' or not l.strip(): continue
        h, t = l.split(':'); shape, S, n = h.split()[0], int(h.split()[1]), int(h.split()[2]); col = {}
        for k, c in enumerate(t.split('|')):
            for p in c.split(): q = pair(int(p[0]), int(p[1])); must(q not in col, 'a pair twice'); col[q] = k
        must(len(col) == S * (S - 1) // 2 and set(col.values()) == set(range(n)), 'the pairs'); yield shape, S, n, col
def rule(shape, S, col):
    r = {}
    for x, a, b in itertools.permutations(range(S), 3): r[x, a, b] = col[pair(a, b)] if shape == 'R' else col[pair(x, a)]
    if shape == 'R':
        for x, a in itertools.permutations(range(S), 2): r[x, -1, a] = r[x, a, -1] = col[pair(x, a)]
    return r
def trips(S): return ((0,) + p for p in itertools.permutations(range(1, S)) if p[0] < p[-1])
def legs(t): return [pair(a, b) for a, b in zip(t, t[1:] + t[:1])]
def trip_of_row(p): S = len(p); return [pair(p[0], p[1]), pair(p[-1], p[-2])] + [pair(p[i - 1], p[i + 1]) for i in range(1, S - 1)]
if __name__ == '__main__':
    for shape, S, n, col in read():
        if shape == 'T':                                                                                    # every round trip has its own collection of colours: then it is a rule for the row and for the circle as well
            D = set(); k = 0
            for t in trips(S): D.add(tuple(sorted(col[p] for p in legs(t)))); k += 1
            must(k == math.factorial(S - 1) // 2, 'the number of trips'); print(f'{S} islands, {n} colours: {k} round trips, {len(D)} collections:', 'every trip is known by its colours' if len(D) == k else 'NOT ENOUGH'); continue
        b = check(shape, S, n, rule(shape, S, col)); T = Counter(tuple(sorted(col[p] for p in legs(t))) for t in trips(S)); many = sum(T.values()); alone = sum(v == 1 for v in T.values())
        print(f'{S} {"in a row" if shape == "R" else "on a circle"}, {n} colours:', 'works;' if not b else f'does NOT work ({b});', f'{many} round trips, {alone} of them have colours that no other has')
        if (S, n) == (6, 5): six = col, T
    col, T = six; kinds = Counter(tuple(sorted(Counter(b).values(), reverse=True)) for b in T); print('six, five colours:', ', '.join(f'{k}: {v}' for k, v in sorted(kinds.items(), reverse=True)))
    must(kinds == {(3, 3): 10, (3, 1, 1, 1): 20, (2, 2, 1, 1): 30}, 'the kinds'); swap = [1, 0, 3, 2, 5, 4]; turn = [1, 2, 3, 4, 0, 5]
    for name, g in (('0-1, 2-3, 4-5 change places', swap), ('0>1>2>3>4>0', turn)):
        q = defaultdict(set)
        for (a, b), k in col.items(): q[k].add(col[pair(g[a], g[b])])
        must(all(len(v) == 1 for v in q.values()), 'the schedule is not kept'); print(f'   {name}: the days', ' '.join(map(str, range(5))), 'become', ' '.join(str(*q[k]) for k in range(5)))
    for t in ((0, 1, 2, 4, 5, 3), (0, 1, 2, 4, 3, 5), (0, 1, 2, 3, 4, 5)): print('   the trip', *t, 'has the days', *(col[p] for p in legs(t)))
    P = list(itertools.combinations(range(6), 2)); M = [c for c in itertools.combinations(P, 3) if len({x for p in c for x in p}) == 6]; plans = [c for c in itertools.combinations(M, 5) if len({p for m in c for p in m}) == 15]; must(len(plans) == 6, 'six plans'); sorts = set()
    for t in trips(6):                                                                                      # the days of all six plans on one trip
        k = [tuple(sorted((c for c in (sum(e in m for e in legs(t)) for m in plan) if c), reverse=True)) for plan in plans]; must(Counter(k) == {(3, 3): 1, (3, 1, 1, 1): 2, (2, 2, 1, 1): 3}, 'one, two, three'); sorts.add(tuple(k))
    fs = [set(map(frozenset, plan)) for plan in plans]; must(all(len(f & g) == 1 for f, g in itertools.combinations(fs, 2)), 'two plans share one day')
    for t in trips(6):                                                                                      # the days of every plan, named after the other plans: what the label says about them
        k = [Counter(x for x in range(6) if x != y for e in legs(t) if e in next(iter(fs[x] & fs[y]))) for y in range(6)]; A = next(y for y in range(6) if sorted(k[y].values()) == [3, 3]); B = [y for y in range(6) if sorted(k[y].values()) == [1, 1, 1, 3]]
        for y in range(6): must(k[y] == ({b: 3 for b in B} if y == A else {x: 3 if x == A else 1 for x in range(6) if x != y and x not in B} if y in B else {x: 1 if x in B else 2 for x in range(6) if x not in (y, A)}), 'the label')
    must(len(sorts) == 60, 'sixty sortings'); print('   every trip sorts the six plans into one (3 3), two (3 1 1 1) and three (2 2 1 1), and no two trips in the same way')
    for S in range(4, 8):                                                                                   # the trip, and what one sage sees, fix the row
        seen = {}
        for p in itertools.permutations(range(S)):
            e = frozenset(trip_of_row(p)); must(len(e) == S and e in set(map(frozenset, [legs(p[:1] + p[1::2] + p[2::2][::-1])])), 'not the trip 1 2 4 .. 5 3')
            for i in range(S): v = (p[i], p[i - 1] if i else -1, p[i + 1] if i < S - 1 else -1, e); must(seen.setdefault(v, p) == p, 'two rows'); 
        print(f'   {S} in a row: the trip and what one sage sees always leave one row')
