"""Chance of the I-th child out among N by trying every k modulo lcm(N-I+1..N). Prints count x n / total for each place (the control for unfair.cpp)."""
import sys
from math import lcm
from fractions import Fraction as F
n, I = map(int, sys.argv[1:3]); a = n - I + 1; L = lcm(*range(a, n + 1)); c = [0] * n
for k in range(L):
    x = (k - 1) % a
    for m in range(a + 1, n + 1): x = (x + k) % m
    c[x] += 1
print(n, I, 'EQUAL' if len(set(c)) == 1 else 'NOT EQUAL', [float(F(y * n, L)) for y in c][:8])
