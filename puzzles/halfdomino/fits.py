#!/usr/bin/env python3
"""fits.py : checks the steps of "Why it always fits" (README.md) on every walk of width 2 to 5 (and 6, if walks6.txt is there): 221 (8,335) walks and their twins.
Corners: the way always comes in through a main corner and goes out through one that is not, and the point where it goes out is the one where it comes in to the next square. Closed lines: the bottom row belongs to the walker.
1: a wall lies on the same hand of both ways; outer walls are on the left where they are upright, on the right where they are level. 2: a copy can reach over exactly one wall of its square, the one that is level and on the left, or upright and on the right.
3: the neighbour's copy reaches back over the same wall, and half a turn about the middle of this wall takes one copy to the other, beginning to beginning; nothing reaches out of the room. By Claude, an AI. CC0."""
import os
from grow import paths
S = {(0, 1): 'top', (0, -1): 'bottom', (1, 0): 'right', (-1, 0): 'left'}; RIGHT = {(0, 1): (1, 0), (1, 0): (0, -1), (0, -1): (-1, 0), (-1, 0): (0, 1)}; LEFT = {k: (-v[0], -v[1]) for k, v in RIGHT.items()}; neg = lambda d: (-d[0], -d[1])
def corner(side, main):                 # the one corner of this side that lies on the main diagonal (00, 11), or the one on the other (10, 01)
    c = [(x, y) for x in (0, 1) for y in (0, 1) if (x == y) == main and (x if side[0] else y) == (1 if side[0] + side[1] > 0 else 0)]; assert len(c) == 1; return c[0]
def look(p, first, last):
    """for every square of the way: its walls with the hand on which they lie, and the wall that the small copy reaches over. first: the side where the way comes in (the closing line), last: where it goes out"""
    res = {}; n = len(p); out = None
    for i, q in enumerate(p):
        a = neg((q[0] - p[i - 1][0], q[1] - p[i - 1][1])) if i else first; b = (p[i + 1][0] - q[0], p[i + 1][1] - q[1]) if i + 1 < n else last; w = {}                    # a, b: sides where the way comes in and goes out
        for side in S:
            if side in (a, b): continue
            h = {('right' if RIGHT[d] == side else 'left') for d in (neg(a), b) if side in (RIGHT[d], LEFT[d])}; assert len(h) == 1; w[side] = h.pop()
        e, o = corner(a, True), corner(b, False); u = (o[0] - e[0], o[1] - e[1]); assert abs(u[0]) + abs(u[1]) == 1; over = ((0, 1 - 2 * e[1]) if u[0] else (1 - 2 * e[0], 0)); assert over in w
        assert [s for s in w if (w[s] == 'left') == (s[0] == 0)] == [over]      # step 2
        E, O = (q[0] + e[0], q[1] + e[1]), (q[0] + o[0], q[1] + o[1]); assert e[0] == e[1] and o[0] != o[1] and out in (None, E); out = O; res[q] = (w, over, E, O)      # corners (E, O: points of the room)
    return res
def check(n, walks):
    for p in walks:
        t = [(n - 1 - x, 2 * n - 1 - y) for x, y in p]; A = look(p, (0, -1), (0, -1)); B = look(t, (0, 1), (0, 1)); assert len(A) == len(B) == n * n and not set(A) & set(B); own = set(p); assert all((x, 0) in own for x in range(n)); R = {**A, **B}      # closed lines: the bottom row
        for (x, y), (w, over, E, O) in R.items():
            for s, h in w.items():
                r = (x + s[0], y + s[1])
                if r in R: assert R[r][0][neg(s)] == h      # step 1
                else: assert h == ('left' if s[0] else 'right') and over != s      # outer walls
            r = (x + over[0], y + over[1]); X, Y = 2 * x + 1 + over[0], 2 * y + 1 + over[1]      # (X, Y): twice the middle of the wall
            assert R[r][1] == neg(over) and R[r][2:] == ((X - E[0], Y - E[1]), (X - O[0], Y - O[1]))      # step 3
    return len(walks)
if __name__ == '__main__':
    k = sum(check(n, paths(n)) for n in (2, 3, 4, 5)); H = os.path.dirname(os.path.abspath(__file__)) + '/walks6.txt'
    if os.path.exists(H):
        W = []; D = dict(R=(1, 0), L=(-1, 0), U=(0, 1), D=(0, -1))
        for s in open(H).read().split():
            q = [(0, 0)]
            for c in s: q.append((q[-1][0] + D[c][0], q[-1][1] + D[c][1]))
            W.append(q)
        k += check(6, W)
    print(k, 'walks\nall right')
