#!/usr/bin/env python3
"""collect.py FILE... : of all touches in these files (lines as in ring.py) the one with the fewest calls for each number (a single counts ten), sorted, to touches.txt"""
import sys, os, glob
best = {}
for f in sys.argv[1:]:
    for l in open(f):
        w = l.split()
        if len(w) == 4 and w[0].isdigit(): c = w[3].count('b') + 10 * w[3].count('s'); n = int(w[0]); best[n] = min(best.get(n, (9e9, '')), (c, ' '.join(w)))
open(os.path.dirname(os.path.abspath(__file__)) + '/touches.txt', 'w').write('\n'.join(best[n][1] for n in sorted(best)) + '\n'); print(len(best), 'numbers')
