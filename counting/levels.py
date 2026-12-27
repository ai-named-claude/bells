"""Which games are good? A game: n children in a ring (places 1..n, the count begins at place 1), some rhymes (numbers of words), a wish.
Before each round the player picks a rhyme. chance = part of the random plays that win; careful = part when the player only never counts out somebody who has to stay."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations
def play(ring, at, k): i = (at + k - 1) % len(ring); return ring[:i] + ring[i+1:], (i % (len(ring) - 1) if len(ring) > 1 else 0), ring[i]
def judge(n, cards, last):
    """last: the children who have to be the last ones, as many as named"""
    @lru_cache(None)
    def f(ring, at, careful):
        if len(ring) == len(last): return (F(1), 1)
        r = []
        for k in cards:
            q, a, out = play(ring, at, k)
            if out in last:
                if not careful: r.append((F(0), 0))
                continue
            r.append(f(q, a, careful))
        return (sum(x[0] for x in r) / len(r), sum(x[1] for x in r)) if r else (F(0), 0)
    a = f(tuple(range(1, n + 1)), 0, False); b = f(tuple(range(1, n + 1)), 0, True); return a[0], a[1], b[0]
if __name__ == '__main__':
    W = [7, 8, 12, 13, 15, 16, 17, 18, 20, 21, 23]
    for n, m, t in ((5, 2, 1), (6, 2, 1), (7, 2, 1), (8, 2, 1), (6, 2, 2), (7, 3, 2), (8, 3, 2), (8, 3, 3), (9, 3, 3), (10, 3, 3), (10, 4, 4)):
        L = []
        for c in combinations(W, m):
            for last in combinations(range(1, n + 1), t):
                a, w, b = judge(n, c, last)
                if w: L.append((b, a, w, c, last))
        L.sort(); print(n, 'children', m, 'rhymes', t, 'last: solvable', len(L), 'hardest', [(f'{float(b):.3f}', f'{float(a):.4f}', w, c, l) for b, a, w, c, l in L[:4]])
