"""family_ones.py ALLFAM OUT TEST : for numfield.cpp: all three colours at every corner of the cubes whose four last bells W satisfy TEST (a Python expression in W, a string of four digits; e.g. "'7' in W"); the other cubes are free.
A joint (X;u,v) belongs to the out corner u of cube X+u and to the in corner v of cube X+v: its number is 1 if one of the two is in the class."""
import sys
allf, out, test = sys.argv[1:]; f = eval('lambda W: ' + test); n = []; left = 1.0
with open(out, 'w') as o:
    for l in open(allf):
        X, *m = l.split(); four = [b for b in '1234567' if b not in X]; pos = [(u, v) for u in four for v in four if u != v]
        one = [bool(f(X + u) or f(X + v)) for u, v in pos]; k = [w for w in m if all(w[i] == '1' for i in range(12) if one[i])]; n.append(len(k)); assert k
        o.write(X + ' ' + ' '.join(k) + '\n')
from collections import Counter
print('matrices left per table:', dict(Counter(n)))
