#!/usr/bin/env python3
"""refit.py SYSTEM SEED MANY "WAY a,b,c" TOUCHES... > SETS : starts for weave.cpp with STAY. Takes MANY touches (lines of ring.py) at random, puts the six of rounds in WAY, takes the sixes a,b,c out, and gives every six that was out before some way at random.
The result has loose ends at these few places only"""
import sys, os, random
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')]
from toset_fun import Sets
T = Sets(sys.argv[1]); rnd = random.Random(int(sys.argv[2])); h, a = sys.argv[4].split(); a = {int(x) for x in a.split(',')}; L = sorted({l.strip() for x in sys.argv[5:] for l in open(x) if len(l.split()) == 4})
size = [0] * T.nq
for w in T.W: size[w[0]] += 1
isout = lambda q, x: T.W[T.first[q] + x][1] < 0
for l in rnd.sample(L, min(len(L), int(sys.argv[3]))):
    s = list(T.cut(l)); s[0] = int(h)
    for q in range(1, T.nq):
        o = size[q] - 1; assert isout(q, o)
        if q in a: s[q] = o
        elif s[q] == o: s[q] = rnd.randrange(o)
    print(sum(T.W[T.first[q] + s[q]][3] for q in range(T.nq)), 0, *s)
