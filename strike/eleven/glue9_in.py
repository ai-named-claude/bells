"""glue9_in.py PAIRS OUT : input for glue9.cpp. PAIRS = "5,6 3,4": the pairs whose courses ring the three blocks."""
import sys
from arrange import kinds, sites, pairs
from join9 import PATTERN
with open(sys.argv[2], 'w') as o:
    B = kinds(sys.argv[1]); print(len(B), file=o)
    for K in B:
        S = sites(K); print(len(S), len(K), file=o)
        for r, k, i in S: print(*r, k, file=o)
    for q in pairs(sys.argv[1]): print(*q, file=o)
    print(len(PATTERN), file=o)
    for p in PATTERN:
        for q, nm in p.items(): print(*sorted(q), *nm, file=o)
