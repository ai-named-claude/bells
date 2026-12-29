"""glue_in.py FILE LINE OUT : input for glue.cpp"""
import sys
from glue import Glue
from join9 import PATTERN
line = open(sys.argv[1]).read().split('\n')[int(sys.argv[2])].strip(); g = Glue(line)
with open(sys.argv[3], 'w') as o:
    print(line, file=o); print(len(g.E), file=o)
    for r in g.E: print(*r, file=o)
    print(len(g.S), g.p, file=o)
    for r, k in zip(g.S, g.piece): print(*r, k, file=o)
    print(len(PATTERN), file=o)
    for p in PATTERN:
        for q, nm in p.items(): print(*sorted(q), *nm, file=o)
