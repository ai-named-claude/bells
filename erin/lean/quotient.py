"""quotient.py N OUT: Erin Triples with plain, bob and single, one part of an exact N-part (N = 5 or 7), as a system for ../../years/cool/weave.cpp:
the rows that the part end carries into each other count as one. Part end: 1 to N turned in a ring."""
import sys
from itertools import permutations
N, out = int(sys.argv[1]), sys.argv[2]; ID = (1, 2, 3, 4, 5, 6, 7)
def ch(r, *fixed):
    r = list(r); i = 0
    while i < 7:
        if i+1 in fixed: i += 1
        else: r[i], r[i+1] = r[i+1], r[i]; i += 2
    return tuple(r)
def far(r):                                              # the other end of the six
    for p in (3, 1, 3, 1, 3): r = ch(r, p)
    return r
turns = lambda r: [tuple((x-1+k) % N + 1 if x <= N else x for x in r) for k in range(N)]
R = list(permutations(ID)); rep = {}
first = [ID, ch(ID, 3), ch(ch(ID, 3), 1), far(ID), ch(far(ID), 3), ch(ch(far(ID), 3), 1)]     # the six of rounds keeps its own rows
for r in first+R:
    if r not in rep:
        for x in turns(r): rep[x] = r
ends = sorted(set(rep.values()), key=lambda r: (r not in first, r)); no = {r: i for i, r in enumerate(ends)}; assert len(ends) == 5040//N
def six(r):
    l = [r]
    for p in (3, 1, 3, 1, 3): l.append(ch(l[-1], p))
    return frozenset(rep[x] for x in l)
fam = {}; ways = []
for r in ends:
    a, b = no[r], no[rep[far(r)]]; q = fam.setdefault(six(r), len(fam))
    if a < b: ways.append((q, a, b))
assert len(fam) == 840//N and len(ways) == 2520//N; ways.sort()
J = [[no[rep[ch(r, *p)]] for p in ((7,), (5,), (5, 6, 7))] for r in ends]
g = [-1]*len(ends); at = g[:]; ng = 0
for i in range(len(ends)):
    if g[i] < 0:
        todo = [i]; g[i] = ng; n = 0
        while todo:
            x = todo.pop(); at[x] = n; n += 1
            for y in J[x]:
                if g[y] < 0: g[y] = ng; todo.append(y)
        assert n == 12; ng += 1
with open(out, "w") as o:
    print(len(fam), len(ways), len(ends), ng, file=o)
    for w in ways: print(*w, 6, file=o)
    for i in range(len(ends)): print(g[i], at[i], *J[i], file=o)
    for r in ends: print("".join(map(str, r)), 0, file=o)
