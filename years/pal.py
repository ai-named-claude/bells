"""pal.py SETS : touches that read the same backwards when two bells change names (palindromes). The six of rounds keeps its place, so only bells 1, 2, 3 can change names, and the renaming must take the end where the touch begins to the end where it stops.
For each open length and each beginning and end: which renaming does this, and how many of the sets that may stay out (near.cpp, complete lists up to six sixes) stay the same under it?"""
import sys, os
from itertools import permutations
from bend import *
from und import FI, LA, RNO
from climb4 import OPEN
ROW = {n: r for r, n in RNO.items()}
def on_end(p, e): r = ROW[e >> 1]; return 2 * RNO[tuple(p[x - 1] for x in r)] + (e & 1)
def on_six(p):
    m = [None] * 840
    for v in range(10080): r, k = S[v]; m[six[v]] = six[num[tuple(p[x - 1] for x in r), k]]
    return m
INV = [p for p in permutations(HOME) if p != HOME and all(p[p[i] - 1] == i + 1 for i in range(7))]
if __name__ == '__main__':
    import collections
    from fixed2 import allowed
    A = allowed(sys.argv[1]); M = {p: on_six(p) for p in INV}
    for n in OPEN:
        if n not in A: print(n, 'no list'); continue
        for (k, i, k2, j), l, q in A[n]:
            a, b = LA[at(i, k)], FI[at(j, k2)]; P = [p for p in INV if M[p][HOMESIX] == HOMESIX and on_end(p, a) == b]
            print(n, (k, i, k2, j), 'out', l, 'sets', len(q), [(''.join(map(str, p)), sum({M[p][x] for x in s} == s for s in q), dict(collections.Counter(sum(M[p][x] == x for x in s) for s in q if {M[p][x] for x in s} == s))) for p in P])
