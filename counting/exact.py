"""exact.py FILE M1 M2 ... : puts the counts of unfair.cpp together, checks that they add up to lcm(M), and tells how equal they are.
exact.py brute M1 M2 ... : the same counts by trying every k."""
import sys
from math import lcm, gcd, prod
from fractions import Fraction as F
P = (2305843009213693951, 2305843009213693921, 2305843009213693907)
M = list(map(int, sys.argv[2:])); L = lcm(*M); n = M[-1]
def small_factor(p): return any(p % q == 0 for q in range(2, 100000))
if sys.argv[1] == 'brute':
    c = [0] * n
    for k in range(L):
        x = (k - 1) % M[0]
        for m in M[1:]: x = (x + k) % m
        c[x] += 1
else:
    Q = prod(P); assert all(gcd(a, b) == 1 for a in P for b in P if a != b) and Q > L, 'modulus too small'
    lines = open(sys.argv[1]).read().split('\n'); assert lines[0].startswith('D '); c = []
    for l in lines[1:n + 1]:
        r = list(map(int, l.split())); c.append(sum(a * (Q // p) * pow(Q // p, -1, p) for a, p in zip(r, P)) % Q)
    assert len(c) == n
assert sum(c) == L, 'the counts do not add up'
lo, hi = min(c), max(c); print('L =', L, 'different counts:', len(set(c)), 'EQUAL' if lo == hi else f'NOT EQUAL: least {lo} ({c.count(lo)} places, first {c.index(lo) + 1}), most {hi} ({c.count(hi)} places, first {c.index(hi) + 1}), (most-least)/mean = {float(F((hi - lo) * n, L)):.3g}')
if n <= 24: print(c)
