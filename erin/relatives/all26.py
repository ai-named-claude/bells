"""all26.py FILE : full search for peals (closed tours) in every five-bell relative of Erin, not from lists of complete sets. And the open tours of L / RRR by the group, as a second way beside hard.py."""
import sys
from faces import *
from words import tours
from table import L, R, pw
if __name__ == '__main__':
    for l in open(sys.argv[1]):
        d, P = [tuple(int(c) - 1 for c in w) for w in l.split()[:2]]; t = tours(P, mul(inv(d), P)); print(l.split('|')[0], len(t), 'closed tours from a start, so', len(t) * 3, 'peals; list said', l.split('PEALS')[1].split()[0]) if t or 'PEALS 0' not in l else None
    num = {f: i for i, f in enumerate(FACES)}
    for name, a, b in (('L or RRR', L, pw(R, 3)), ('LLL or RR', pw(L, 3), pw(R, 2)), ('L or RR', L, pw(R, 2)), ('L or R', L, R)):
        out = []
        def go(r, seen, w):
            k = num[face(r)]
            if k in seen: return
            if len(w) == 19: out.append(w); return
            go(mul(r, a), seen | {k}, w + 'a'); go(mul(r, b), seen | {k}, w + 'b')
        go(tuple(range(5)), frozenset(), ''); print(name, 'open tours', len(out), out[:2])
