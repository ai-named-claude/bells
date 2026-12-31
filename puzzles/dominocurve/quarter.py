#!/usr/bin/env python3
"""quarter.py : tests of QUARTER.md and of the "rule for the eye" in README.md.  About a minute.
1. The rule for the eye, on every covering of small boards: the three conditions hold exactly if the diagonals can be chosen with an even number
   of ends in every crossing except start and goal.
2. The steps of QUARTER.md, on every covering that a half turn leaves alone and that has odd numbers in all rows and columns, with a drawing or without.
3. The short cut that is wrong: right on small boards, and wrong in the 12 x 8 example of QUARTER.md.
PLANT=1..4 spoils one thing each, and then the test must fail.  By Claude, an AI, 31 December 2026. CC0."""
import os, sys
from concurrent.futures import ProcessPoolExecutor
P = int(os.environ.get('PLANT', '0'))
def coverings(W, H, half=False):
    """every covering, as a tuple of (x, y, lying); with half only those that a half turn leaves alone"""
    cell = [[0] * W for _ in range(H)]; cur = []
    def put(x, y, h, k): cell[y][x] = cell[y + 1 - h][x + h] = k
    def rec(i):
        while i < W * H and cell[i % H][i // H]: i += 1
        if i == W * H: yield tuple(cur); return
        x, y = divmod(i, H)
        for h in (1, 0):
            if (x + 1 < W and not cell[y][x + 1]) if h else (y + 1 < H and not cell[y + 1][x]):
                u, v = W - 1 - x - h, H - 2 - y + h; put(x, y, h, 1); two = half and (u, v) != (x, y); ok = True
                if two:
                    ok = not cell[v][u] and not cell[v + 1 - h][u + h]
                    if ok: put(u, v, h, 1); cur.append((u, v, h))
                if ok: cur.append((x, y, h)); yield from rec(i + 1); cur.pop()
                if ok and two: cur.pop(); put(u, v, h, 0)
                put(x, y, h, 0)
    yield from rec(0)
def drawing(W, H, c):
    """the forced diagonals (1 = from the lower left), or None if a crossing has a wrong number of ends"""
    deg = {(0, 0): 1}; s = {}
    for x, y, h in sorted(c, key=lambda q: (q[1], q[0])):                        # row by row from below, each from the left
        s[x, y] = k = deg.get((x, y), 0) & 1; w, t = (2, 1) if h else (1, 2)
        for p in (((x, y), (x + w, y + t)) if k else ((x + w, y), (x, y + t))): deg[p] = deg.get(p, 0) + 1
    deg[W, H] = deg.get((W, H), 0) + 1
    return s if all(v % 2 == 0 for v in deg.values()) else None
def rows(W, H, c): return [sum(h and y == j for x, y, h in c) for j in range(H)], [sum(not h and x == i for x, y, h in c) for i in range(W)]
def eye(W, H, c):
    st = [(x, y) for x, y, h in c if not h]; ly = [(x, y) for x, y, h in c if h]; L, V = rows(W, H, c)
    a = all((sum(p == x and q < y for p, q in st) + sum(p == x + 1 and q < y for p, q in st)) % 2 == 0 for x, y in ly)
    b = P == 1 or all((sum(q == y and p < x for p, q in ly) + sum(q == y + 1 and p < x for p, q in ly)) % 2 == 0 for x, y in st)
    return a and b and (P == 2 or all(l % 2 != W % 2 for l in L) and all(v % 2 != H % 2 for v in V))
def one(W, H): return 'eye', W, H, [(eye(W, H, c), drawing(W, H, c) is not None) for c in coverings(W, H)]
def two(W, H):
    c4, d4 = W // 4, H // 4; out = []
    for c in coverings(W, H, True):
        L, V = rows(W, H, c)
        if not all(v % 2 for v in L + V): continue
        n = sum(not h and y == 2 * d4 - 1 and x < 2 * c4 for x, y, h in c); m = sum(h and x == 2 * c4 - 1 and y < 2 * d4 for x, y, h in c)
        N = sum(x + h < 2 * c4 and y + 1 - h < 2 * d4 for x, y, h in c); D = drawing(W, H, c) is not None
        ok = (n == sum((-1) ** j * L[j] for j in range(2 * d4)) and (sum(L) - 4 * d4 - 2 * n) % 8 == 0 and (sum(V) - 4 * c4 - 2 * m) % 8 == 0
              and (m + n - 2 * (c4 + d4) - 2 * (P == 3)) % 4 == 0 and (N - c4 - d4) % 2 == 0)
        out.append((ok, N % 2, D))
    return 'half', W, H, out
def three(W, H):
    good = bad = 0
    for c in coverings(W, H):
        if drawing(W, H, c) is None: continue
        at = {}
        for x, y, h in c: at[x, y] = at[x + h, y + 1 - h] = (x, y)
        for X in range(2, W, 2):
            for Y in range(2, H, 2):
                if len({at[X - 1, Y - 1], at[X, Y - 1], at[X - 1, Y], at[X, Y]}) == 4:
                    k = sum(x + h < X and y + 1 - h < Y for x, y, h in c) % 2; bad += k; good += 1 - k
    return 'four', W, H, (good, bad)
def example():
    """the picture in QUARTER.md: one walk through all, four dominoes meet at (8, 6), 23 lie wholly between there and the start"""
    g = open(os.path.dirname(os.path.abspath(__file__)) + '/QUARTER.md', encoding='utf-8').read().split('```')[1].split()[::-1]; H, W = len(g), len(g[0])
    c = [(x, y, 1) for y in range(H) for x in range(W) if g[y][x] == '<'] + [(x, y, 0) for y in range(H) for x in range(W) if g[y][x] == 'v']
    at = {q: (x, y) for x, y, h in c for q in ((x, y), (x + h, y + 1 - h))}; assert len(at) == W * H == 2 * len(c) == 96
    assert all(g[y][x + 1] == '>' if h else g[y + 1][x] == '^' for x, y, h in c); s = drawing(W, H, c); assert s; near = {}
    for x, y, h in c:
        w, t = (2, 1) if h else (1, 2); a, b = ((x, y), (x + w, y + t)) if s[x, y] else ((x + w, y), (x, y + t)); near.setdefault(a, []).append(b); near.setdefault(b, []).append(a)
    seen = {(0, 0)}; todo = [(0, 0)]
    while todo:
        for q in near[todo.pop()]:
            if q not in seen: seen.add(q); todo.append(q)
    return W, H, len(seen) == len(near) and len({at[7, 5], at[8, 5], at[7, 6], at[8, 6]}) == 4, sum(x + h < 8 and y + 1 - h < 6 for x, y, h in c)
def do(job): return job[0](*job[1:])
if __name__ == '__main__':
    wrong = 0; jobs = [(one, W, H) for W in range(1, 9) for H in range(1, 7) if W * H % 2 == 0 and W * H <= 36] + [(two, W, H) for W, H in ((4, 4), (8, 4), (12, 4), (16, 4), (8, 8))] + [(three, W, H) for W, H in ((4, 4), (8, 4), (12, 4))]
    with ProcessPoolExecutor(6) as ex:
        seen = {}
        for kind, W, H, r in ex.map(do, jobs):
            if kind == 'eye':
                q = seen.setdefault(kind, [0, 0, 0]); q[0] += 1; q[1] += len(r); q[2] += sum(b for a, b in r); wrong += sum(a != b for a, b in r)
            elif kind == 'half':
                assert r, (W, H); wrong += sum(not a for a, k, d in r); odd = {k for a, k, d in r if d}; wrong += odd not in (set(), {1 if P == 4 else 0})
                print(f'{W} x {H}: {len(r)} coverings with a half turn and odd numbers, {sum(d for a, k, d in r)} of them with a drawing; N odd in {sum(k for a, k, d in r)}, with a drawing in {sum(k for a, k, d in r if d)}')
            else: print(f'{W} x {H}: {sum(r)} times four dominoes meet at an even crossing of a drawing, N odd in {r[1]}'); wrong += r[1]
    e = example(); wrong += e != (12, 8, True, 23); print('the picture in QUARTER.md:', e)
    print('rule for the eye: {} boards, {} coverings, {} with a drawing'.format(*seen['eye'])); print('all right' if not wrong else f'WRONG {wrong}'); sys.exit(wrong > 0)
