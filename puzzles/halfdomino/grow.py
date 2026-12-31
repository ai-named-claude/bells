"""grow.py N ... : puts every half-domino motif of order N into itself (each of its squares is replaced by a small copy of the whole motif, turned or mirrored as the way demands) and looks whether the result is again a path of neighbouring squares
that visits none twice, and whether it and its half turn fill the domino exactly. By Claude, an AI. CC0."""
import sys, random; from brute import *
def paths(n):
    W, H = n, 2 * n; use = set(); path = []; out = []
    def step(x, y):
        path.append((x, y)); use.add((x, y)); use.add((W - 1 - x, H - 1 - y))
        if (x, y) == (n - 1, 0):
            if len(path) == n * n: out.append(list(path))
        elif len(path) < n * n:
            for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= a < W and 0 <= b < H and (a, b) not in use: step(a, b)
        path.pop(); use.discard((x, y)); use.discard((W - 1 - x, H - 1 - y))
    step(0, 0); return out
def grow(motif, n, way):
    """way: a path of squares, from the lower left corner of its first to the lower right corner of its last one. Every square is replaced by a copy of the motif, that begins in the corner where the way comes in and ends in the one where it goes on."""
    res = []; e = (0, 0); last = len(way) - 1                     # corners as (0/1, 0/1)
    for i, (X, Y) in enumerate(way):
        if i < last:
            dx, dy = way[i + 1][0] - X, way[i + 1][1] - Y; side = [(1 if dx > 0 else 0, k) for k in (0, 1)] if dx else [(k, 1 if dy > 0 else 0) for k in (0, 1)]
            o = [c for c in side if abs(c[0] - e[0]) + abs(c[1] - e[1]) == 1]; assert len(o) == 1; o = o[0]
        else: o = (1, 0); assert abs(o[0] - e[0]) + abs(o[1] - e[1]) == 1, 'the last corner does not fit'
        u = (o[0] - e[0], o[1] - e[1]); v = (0, 1 - 2 * e[1]) if u[0] else (1 - 2 * e[0], 0)            # u: along the bottom of the copy, v: up
        ox, oy = X * n + e[0] * (n - 1), Y * n + e[1] * (n - 1); res += [(ox + u[0] * a + v[0] * b, oy + u[1] * a + v[1] * b) for a, b in motif]
        if i < last: e = (o[0] ^ (dx != 0), o[1] ^ (dy != 0))
    return res
def good(way, m):
    s = set(way); t = {(m - 1 - x, 2 * m - 1 - y) for x, y in way}
    return len(s) == len(way) == m * m and all(abs(a - c) + abs(b - d) == 1 for (a, b), (c, d) in zip(way, way[1:])) and way[0] == (0, 0) and way[-1] == (m - 1, 0) and not s & t and all(0 <= x < m and 0 <= y < 2 * m for x, y in s)
if __name__ == '__main__':
    for n in map(int, sys.argv[1:]):
        P = paths(n); bad = [0, 0]; Q = P if len(P) <= 400 else random.Random(1).sample(P, 400); T = Q[:60]
        for p in Q: bad[0] += not good(grow(p, n, p), n * n)
        for p in T: bad[1] += n < 6 and not good(grow(p, n, grow(p, n, p)), n ** 3)
        print('order', n, 'motifs', len(P), 'tried', len(Q), 'not good after one step', bad[0], '| after two steps', bad[1], 'of', len(T) if n < 6 else 0, flush=True)
