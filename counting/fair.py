"""Over all rhyme lengths k = 1..lcm(1..n), is every place it equally often? J(1) = 0, J(m) = (J(m-1) + k) mod m, places from 0.
fair.py N : tables for n = 2..N"""
import sys
from math import lcm
N = int(sys.argv[1]) if len(sys.argv) > 1 else 12
for n in range(2, N + 1):
    L = lcm(*range(1, n + 1)); c = [0] * n
    for k in range(1, L + 1):
        J = 0
        for m in range(2, n + 1): J = (J + k) % m
        c[J] += 1
    print(n, L, 'equal' if len(set(c)) == 1 else f'NOT equal, {min(c)} to {max(c)}: {c}')
