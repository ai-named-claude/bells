"""Ordinary slices: how often does the knife hit the bean?

Cake radius 1, bean a disc of radius r, all of it inside the cake.
slices(n, r)  centre of the bean anywhere with equal chance
rim(n, r)     bean pushed against the rim (centre at distance 1 - r)
bound(n, r)   no way of cutting n equal pieces can do better
Everything a second time by drawing beans at random (python3 slices.py)."""
from math import asin, atan2, cos, pi, sin, sqrt, tan
import random

def slices(n, r):
    """Each slice shrunk by r is a smaller sector-like piece with its tip at r/sin(half angle)."""
    R, h = 1 - r, pi / n                      # h: half the angle of a slice (n >= 2)
    tip = r / sin(h)
    if tip >= R: return 1.0
    # in the direction a (from the middle line of the slice) a centre at distance d is safe
    # when d * sin(h - |a|) >= r, so the safe part runs from r / sin(h - a) to R
    amax = h - asin(r / R)
    # area = 2 * integral_0^amax (R^2 - r^2 / sin(h - a)^2) / 2 da
    area = R * R * amax - r * r * (1 / tan(h - amax) - 1 / tan(h))
    return 1 - n * area / (pi * R * R)

def rim(n, r):
    return min(1.0, n * asin(r / (1 - r)) / pi)

def bound(n, r):
    return 1 - (max(0.0, 1 - r * sqrt(n)) / (1 - r)) ** 2

def drawn(n, r, tries, where, seed=1):
    rnd, hits = random.Random(seed), 0
    for _ in range(tries):
        d = (1 - r) * (sqrt(rnd.random()) if where == 'anywhere' else 1)
        a = rnd.random() * 2 * pi
        x, y = d * cos(a), d * sin(a)
        for k in range(n):                     # distance from the ray number k
            c, s = cos(2 * pi * k / n), sin(2 * pi * k / n)
            along, across = x * c + y * s, abs(-x * s + y * c)
            if (across if along > 0 else d) < r: hits += 1; break
    return hits / tries

if __name__ == '__main__':
    print('  n    r   anywhere (drawn)    at the rim (drawn)   nothing beats')
    for r in (0.06, 0.10):
        for n in (2, 3, 4, 5, 6, 7, 8, 10, 12):
            a, b = drawn(n, r, 40000, 'anywhere'), drawn(n, r, 40000, 'rim')
            assert abs(a - slices(n, r)) < 0.0125 and abs(b - rim(n, r)) < 0.0125, (n, r, a, b)   # five standard errors
            print(f'{n:3} {r:5.2f}   {slices(n,r):.4f}  ({a:.4f})    {rim(n,r):.4f}  ({b:.4f})      {bound(n,r):.4f}')
    print('all beans fall as computed')
