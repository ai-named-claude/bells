"""sites7.py : stretches of 24 rows without swap 4 in the seven-bell extent (D = 3), at both ends (mirrored: swap 3 not used) and in both directions; what comes before and after"""
import os
from collections import Counter
def load():
    line = next(l for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'extents.txt')) if l.startswith('7 ')); n, parts, k, word = line.split(); S = []
    for c in word.split('.')*int(parts):
        m = []; i = 1; c = '' if c == 'x' else c
        while i <= 7:
            if str(i) in c: i += 1
            else: m.append(i); i += 2
        S.append(tuple(m))
    return S
def rows(S):
    r = tuple(range(7)); out = []
    for m in S:
        out.append(r); l = list(r)
        for i in m: l[i-1], l[i] = l[i], l[i-1]
        r = tuple(l)
    assert r == tuple(range(7)) and len(set(out)) == 5040; return out
if __name__ == '__main__':
    S = load(); rows(S); f = lambda w: '.'.join(''.join(map(str, m)) for m in w)
    for mirror in (0, 1):
        for back in (0, 1):
            Q = [tuple(sorted(7-i for i in m)) if mirror else m for m in S]; Q = Q[::-1] if back else Q; N = len(Q); at = [i for i in range(N) if 4 in Q[i]]; c = Counter()
            for j, i in enumerate(at):
                e = at[(j+1) % len(at)]
                if (e-i) % N == 24: c[(f(Q[(i+x) % N] for x in range(-2, 1)), f(Q[(i+x) % N] for x in range(1, 24)), f(Q[(i+x) % N] for x in range(24, 27)))] += 1
            print('mirrored' if mirror else 'as it is', 'backwards' if back else 'forwards', sum(c.values()), 'stretches of', len(c), 'kinds'); 
            for (a, b, d), k in list(c.items())[:3]: print('  ', k, 'x', a, '|', b, '|', d)
