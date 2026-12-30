#!/usr/bin/env python3
"""every.py [N] : builds a labyrinth on n x n squares with the best possible mirror score, 2nn - 2n - 8, for every multiple of 4 from 8 to N (60 if nothing is said), and prints them, one a line, as moves from the entrance.
every.py why : checks the two reasons why this never ends (README.md, "Every multiple of 4"). By Claude, an AI, 30 December 2026. CC0."""
import sys
STEP = dict(u=(-1, 0), d=(1, 0), l=(0, -1), r=(0, 1))
# 8 x 8 and 12 x 12 as they are; the other two are 8 squares wide, and in them rows and columns are repeated
SMALL = {8: 'urdrrruuuuuuullldlullldddddddrruluurdrrrdruullurruuldlllulddrrd', 12: 'urdrrrrruuuuulddddluuuuuuuuurddddruuuuullllldlullllldddddruuuurdddddddddluuuuldddddrrrruluuuuuuuuurdrrrurdddddddddlulllurrruuuuulllddddrruuuldd'}
TALL = {16: 'urdrrruuuuuuuuuuuuuuullldlullldddddddddddddddrruluuuruluurdrdddldrrrdruuuldluuurdruullurruuldluuurdruuuldllluldddrurdddlulddrrd', 20: 'urdrrruuuuuuuuuuuuuuuuuuullldlullldddddddddddddddddddrruluuuruluuuuuuuuurdruuuldluuurdrrrurdddluldddrurdddddddddluldddrurdddlullluruuulurrruuuuulllddddrruuuldd'}
BLOCK = {16: 9, 20: 13}                               # the four rows after this one are repeated, and in the upper half the four rows that are their mirror image
def read(s, rows, cols):
    """moves -> the squares in their order and the set of steps"""
    P = [(rows, cols // 2)]
    for c in s: P.append((P[-1][0] + STEP[c][0], P[-1][1] + STEP[c][1]))
    return P, {frozenset(e) for e in zip(P, P[1:])}
def write(E, rows, cols):
    """the set of steps -> moves; an error if it is not one path through all squares from the entrance to the goal"""
    at = {}
    for e in E:
        for p in e: at.setdefault(p, set()).update(e - {p})
    p, old, s = (rows, cols // 2), None, ''
    while True:
        on = at[p] - {old}
        if s and not on: break
        assert len(on) == 1 and len(s) < rows * cols; q = on.pop(); s += next(k for k, v in STEP.items() if (p[0] + v[0], p[1] + v[1]) == q); old, p = p, q
    assert len(s) == rows * cols - 1 == len(E) and p == (rows // 2 + 1, cols // 2) and s[0] == 'u' and s[-1] == 'd'; return s
def lost(E, rows, cols):
    """how many squares do not agree with their image, left-right and top-bottom"""
    at = {}
    for e in E:
        for p in e: at.setdefault(p, set()).update(e - {p})
    return [sum({f(q) for q in at[p]} != at[f(p)] for p in at) for f in (lambda p: (p[0], cols + 1 - p[1]), lambda p: (rows + 1 - p[0], p[1]))]
def taller(E, rows, cols, r, k):
    """the rows r+1 to r+4, and the four that are their image, k more times"""
    a = rows - r - 4; order = [*range(1, a + 1), *[*range(a + 1, a + 5)] * (k + 1), *range(a + 5, r + 1), *[*range(r + 1, r + 5)] * (k + 1), *range(r + 5, rows + 1)]; new = set()
    for i, x in enumerate(order, 1):
        for c in range(1, cols + 1):
            if frozenset(((x, c), (x, c + 1))) in E: new.add(frozenset(((i, c), (i, c + 1))))
            if i < len(order) and frozenset(((x, c), (x + 1, c))) in E: new.add(frozenset(((i, c), (i + 1, c))))
    return new, len(order)
def wider(E, rows, cols, j):
    """2j new columns after the first one and as many before the last one. A step from column 1 to 2 becomes a long one. The rows without such a step stand in pairs, and in every pair the two squares in column 1 are joined: this step goes out and comes back."""
    def left(E, cols):
        no = [r for r in range(1, rows + 1) if frozenset(((r, 1), (r, 2))) not in E]; pairs = set(zip(no[::2], no[1::2])); new = set(); far = 1 + 2 * j; line = lambda r: {frozenset(((r, c), (r, c + 1))) for c in range(1, far)}
        for e in E:
            (r, c), (s, d) = sorted(e)
            if c == d == 1 and (r, s) in pairs: new |= line(r) | line(s) | {frozenset(((r, far), (s, far)))}
            elif c == 1 and d == 2: new |= line(r) | {frozenset(((r, far), (r, far + 1)))}
            else: new.add(frozenset(((r, c if c == 1 else c + 2 * j), (s, d if d == 1 else d + 2 * j))))
        return new
    turn = lambda E, cols: {frozenset((r, cols + 1 - c) for r, c in e) for e in E}
    E = turn(left(turn(left(E, cols), cols + 2 * j), cols + 2 * j), cols + 4 * j); return E, cols + 4 * j
def build(n):
    if n in SMALL: return SMALL[n]
    t = 16 if n % 8 == 0 else 20; E = read(TALL[t], t, 8)[1]; E, rows = taller(E, t, 8, BLOCK[t], (n - t) // 8); E, cols = wider(E, rows, 8, (n - 8) // 4); assert (rows, cols) == (n, n); return write(E, n, n)
def why():
    for t, s in TALL.items():
        P, E = read(s, t, 8); r = BLOCK[t]; a = t - r - 4; has = lambda p, q: frozenset((p, q)) in E
        assert write(E, t, 8) == s and all(1 <= x <= t and 1 <= y <= 8 for x, y in P) and len(set(P)) == 8 * t      # one path through all squares, from the entrance to the goal
        assert t // 2 + 1 <= r and r + 4 < t                                                                       # the block lies between the row of the goal and the row of the entrance
        def border(r, below):
            """which columns cross between row r and r+1, and which of the crossings are joined on the side below or above"""
            joined, start = set(), None
            for i, p in enumerate(P):
                inside = (p[0] > r) == below
                if inside and (i == 0 or (P[i - 1][0] > r) != below): start = p[1] if i else 'entrance'
                if inside and (i == len(P) - 1 or (P[i + 1][0] > r) != below): joined.add(frozenset((start, p[1] if i < len(P) - 1 else 'goal')))
            return {c for c in range(1, 9) if has((r, c), (r + 1, c))}, joined
        assert border(r, True) == border(r + 4, True) and border(a, False) == border(a + 4, False)
        no = [x for x in range(1, t + 1) if not has((x, 1), (x, 2))]; pairs = list(zip(no[::2], no[1::2])); assert len(no) % 2 == 0 and all(y == x + 1 and has((x, 1), (y, 1)) and x not in (a, a + 4, r, r + 4) for x, y in pairs)
        assert {(t + 1 - y, t + 1 - x) for x, y in pairs} == set(pairs)
        at = {p: {q for q in P if has(p, q)} for p in P}; bad = {p[1] for p in P for f in (lambda p: (p[0], 9 - p[1]), lambda p: (t + 1 - p[0], p[1])) if {f(q) for q in at[p]} != at[f(p)]}; assert bad == {3, 4, 5, 6}
        one, two = (lost(taller(E, t, 8, r, k)[0], t + 8 * k, 8) for k in (0, 1)); assert one == [t + 4] * 2 and two == [t + 12] * 2
        print(f'{t} x 8: one path through all squares; the borders of the blocks agree; {len(pairs)} pairs of rows without a step from column 1 to 2, none across a border, the same above and below; all that is lost lies in columns 3 to 6; lost with no and with one repeat: {one}, {two}')
if __name__ == '__main__':
    if sys.argv[1:] == ['why']: why(); sys.exit()
    for n in range(8, int(sys.argv[1] if sys.argv[1:] else 60) + 1, 4): s = build(n); assert lost(read(s, n, n)[1], n, n) == [n + 4, n + 4]; print(s)
