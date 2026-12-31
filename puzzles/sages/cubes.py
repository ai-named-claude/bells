"""cubes.py KIND S n DIR : the question of two_names.py in pieces. The names 1 .. S-1 can be exchanged, and the symbols, so for the symbols of
the arrows 0 -> 1, ..., 0 -> S-1 it is enough to try each way to split S-1 things into at most n parts once; then every choice for 1 -> 0, 2 -> 0, 3 -> 0"""
import sys, itertools, os
from two_names import build
kind, S, n, d = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; num, C, np, K = build(kind, S, n); os.makedirs(d, exist_ok=True); t = kind[-2:]
def parts(m, most, k):
    if m == 0: yield (); return
    if k == 0: return
    for a in range(min(m, most), 0, -1):
        for r in parts(m - a, a, k - 1): yield (a,) + r
body = ''.join(' '.join(map(str, c)) + ' 0\n' for c in C); i = 0
for p in parts(S - 1, S - 1, n):
    first = [s for s, a in enumerate(p) for _ in range(a)]
    for w in itertools.product(range(n), repeat=3):
        U = [num['x', (t, 0, j + 1), s] for j, s in enumerate(first)] + [num['x', (t, j + 1, 0), s] for j, s in enumerate(w)]
        with open(f'{d}/{i:03}.cnf', 'w') as f: f.write(f'p cnf {len(num)} {len(C) + len(U)}\n' + ''.join(f'{u} 0\n' for u in U) + body)
        i += 1
print(kind, S, n, i, 'pieces')
