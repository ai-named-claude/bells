#!/usr/bin/env python3
"""check.py FILE N : reads labyrinths written as moves (u d l r, one to a line) and works everything out again from the picture alone: is it one path through all N x N squares from the bottom square left of the middle to the
goal just below the middle, are they all different, and how many squares agree with their mirror images and quarter turns. Prints how often each result comes. SHOW=340 prints those with that total of all three."""
import os, sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from functools import partial
D = dict(u=(-1, 0), d=(1, 0), l=(0, -1), r=(0, 1)); BACK = dict(u='d', d='u', l='r', r='l')
def scores(line, n):
    r, c = n - 1, n // 2 - 1; at = {(r, c): ''}; came = ''
    for m in line:
        at[r, c] += m; r += D[m][0]; c += D[m][1]; assert 0 <= r < n and 0 <= c < n and (r, c) not in at, 'leaves the board or crosses itself'; at[r, c] = BACK[m]
    assert len(at) == n * n and (r, c) == (n // 2, n // 2 - 1) and line[0] == 'u' and line[-1] == 'd'
    at = {p: frozenset(s) for p, s in at.items()}; two = {p for p in at if len(at[p]) == 2}; sw = lambda s, a: frozenset(a.get(x, x) for x in s)
    lr = sum(at[r, n - 1 - c] == sw(at[r, c], dict(l='r', r='l')) for r, c in two); tb = sum(at[n - 1 - r, c] == sw(at[r, c], dict(u='d', d='u')) for r, c in two); q = 0
    for r, c in two:
        x, y, s, ok = r, c, at[r, c], True
        for _ in range(3): x, y = y, n - 1 - x; s = sw(s, dict(u='r', r='d', d='l', l='u')); ok = ok and at[x, y] == s
        q += ok
    return lr, tb, q
if __name__ == '__main__':
    L = open(sys.argv[1]).read().split(); n = int(sys.argv[2]); assert L and len(set(L)) == len(L)
    with ProcessPoolExecutor(len(os.sched_getaffinity(0)) // 2 or 1) as ex: S = list(ex.map(partial(scores, n=n), L, chunksize=500))
    H = Counter(S)
    if os.environ.get('SHOW'): print(*sorted(l for l, s in zip(L, S) if sum(s) == int(os.environ['SHOW'])), sep='\n'); sys.exit()
    print(len(L), 'labyrinths, all different, each one path through all squares'); print('left-right + top-bottom:', sorted(Counter((a + b) for a, b, _ in H.elements()).items(), reverse=True)[:8]); print('quarter turns:', sorted(Counter(q for *_, q in H.elements()).items(), reverse=True)[:5]); print('all three:', sorted(Counter(sum(x) for x in H.elements()).items(), reverse=True)[:5])
