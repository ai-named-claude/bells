"""Ribbon patterns on a maypole.   n pairs: leaders L[0..n-1] go one way round, followers F[0..n-1] the other. Unrolled, turned by 45 degrees,
leader i is a row and follower j a column. In the cell (i, j) the leader lies on top if D[(j - i) mod len(D)] is 1.
Ordinary dance: D = 10 (over, under). New dance of von Renesse and Campbell: D = 100 (leaders over, under, under).
Same pattern: one picture becomes the other by shifting, turning, mirroring and by exchanging the names of the colours.
   python3 maypole.py"""
import sys
from itertools import product, permutations
from math import gcd
def picture(L, F, D, N): n, k = len(L), len(D); return tuple(tuple(L[i % n] if D[(j-i) % k] else F[j % n] for j in range(N)) for i in range(N))
def recolour(p):
    m = {}; return tuple(tuple(m.setdefault(v, len(m)) for v in r) for r in p)
def images(p):
    N = len(p); out = []
    for a in range(8):
        q = p
        for _ in range(a % 4): q = tuple(zip(*q[::-1]))
        if a > 3: q = tuple(r[::-1] for r in q)
        out.append(q)
    return out
def canon(p):
    N = len(p); best = None
    for q in images(p):
        for a in range(N):
            for b in range(N):
                r = recolour(tuple(tuple(q[(i+a) % N][(j+b) % N] for j in range(N)) for i in range(N)))
                if best is None or r < best: best = r
    return best
def lcm(a, b): return a*b//gcd(a, b)
def classes(n, colours, D):
    """words (up to renaming colours) with exactly `colours` colours -> their class"""
    N = lcm(n, len(D)); out = {}
    for w in product(range(colours), repeat=2*n):
        seen = []; [seen.append(v) for v in w if v not in seen]
        if seen != list(range(colours)): continue                       # first come, first named
        L, F = w[0::2], w[1::2]; out.setdefault(canon(picture(L, F, D, N)), []).append(w)
    return out
name = lambda w: ' '.join('BWRGYPO'[w[2*i]]+'BWRGYPO'[w[2*i+1]] for i in range(len(w)//2))
if __name__ == '__main__':
    for D, t in (((1, 0), 'ordinary dance'), ((1, 0, 0), 'new dance: over, under, under')):
        print(t)
        for c in range(1, 7):
            K = classes(3, c, D); print(f'  6 ribbons, exactly {c} colours: {len(K)} patterns:', ', '.join(name(v[0]) for v in K.values()) if len(K) < 30 else '')
