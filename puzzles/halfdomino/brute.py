"""brute.py N ... : half-domino motifs of Douglas McKenna (Bridges 2016, pp. 119-126), straight from the definition and without any trick: paths of n*n squares on a board n wide and 2n high,
from the lower left to the lower right square, edge to edge, that use exactly one of any two squares opposite each other through the centre of the board. Counts motifs and their shapes (sets of squares, 'prototiles'),
and those whose shape is not the plain n x n square. By Claude, an AI. CC0."""
import sys
def go(n):
    W, H = n, 2 * n; use = [[False] * H for _ in range(W)]; shapes = {}; path = []
    def step(x, y):
        path.append((x, y)); use[x][y] = True
        if (x, y) == (n - 1, 0):
            if len(path) == n * n: k = frozenset(path); shapes[k] = shapes.get(k, 0) + 1
        elif len(path) < n * n:
            for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= a < W and 0 <= b < H and not use[a][b] and not use[W - 1 - a][H - 1 - b]: step(a, b)
        path.pop(); use[x][y] = False
    step(0, 0); return shapes
if __name__ == '__main__':
    for n in map(int, sys.argv[1:]):
        s = go(n); sq = frozenset((x, y) for x in range(n) for y in range(n)); mir = lambda k: frozenset((n - 1 - x, y) for x, y in k)
        print('order', n, 'motifs', sum(s.values()), 'shapes', len(s), 'in the plain square', s.get(sq, 0), 'shapes with one motif only', sum(v == 1 for v in s.values()), 'shapes up to mirror', len({min(tuple(sorted(k)), tuple(sorted(mir(k)))) for k in s}), flush=True)
