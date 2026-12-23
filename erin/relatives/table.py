"""table.py : all games 'i times left or j times right' on the dodecahedron (i, j = 1 to 4; five times is standing still). For each: tours from one start (times 3 = directed tours), essentially different ones (up to the 60 turns; and up to turning, mirroring
and walking backwards where that is a symmetry of the game), and whether the game has Erin's shape: L^i R^-j of order 3, and its ring meets no town twice."""
from faces import *
from words import tours
H = GOOD[0]; L, R = mul(T, H), mul(mul(T, T), H); I = tuple(range(5))
def pw(p, k):
    q = I
    for _ in range(k): q = mul(q, p)
    return q
def order(p):
    k, q = 1, p
    while q != I: q = mul(q, p); k += 1
    return k
canon = lambda w: min(w[i:] + w[:i] for i in range(len(w)))
if __name__ == '__main__':
    for i in range(1, 5):
        for j in range(1, 5):
            P, B = pw(L, i), pw(R, j); t = tours(P, B); d = mul(P, inv(B)); ring = {face(x) for x in (I, d, mul(d, d))}; W = sorted({canon(x) for x in t})
            print(f'L{i} R{j}: {len(t):3} tours from a start, round words {len(W)} {W[:3]} | plain/bob differ by order {order(d)}', '| ERIN SHAPE' if order(d) == 3 and len(ring) == 3 else '| ring = town' if order(d) == 3 else '')
