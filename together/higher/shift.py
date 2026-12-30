#!/usr/bin/env python3
"""Plays one stage of the plan "on average log2 n + 6 log2 log2 n + const" (README.md) and checks every step of the proof with numbers.

    python3 shift.py [N ...]    stages with 3000 to 4 million numbers, hidden orders of several kinds
    python3 shift.py plant      the same with mistakes put in; each has to be noticed

A stage: every place i has a grid of its own, the numbers that leave the remainder s[i] when divided by M = 2^k * l, with s[i] drawn by chance.
Guess 0 asks for the grid number in the known range (if there is one), guess j = 1, ..., k for the middle of the cell, which gets half as long each time.
Two places may wish for the same number. Everybody moves by at most d[j]; that this works is what is proved, with a probability of nearly 1."""
import math, sys
import numpy as np

def assign(wish, d, how, rng):
    """different numbers g with |g - wish| <= d, or None"""
    n = len(wish)
    def least(m):                                   # the least x for which moves by at most x are enough, and the order of the places
        o = np.argsort(m, kind='stable'); a = m[o] - np.arange(n); back = int((np.maximum.accumulate(a) - a).max()) if n else 0
        return (back + 1) // 2, o, a
    x, o, a = least(wish)
    if x > d: return None, x
    if how == 'wild' and d > x:                     # shake the wishes as much as is allowed
        for part in (1, .5, .25, 0):
            y = int((d - x) * part); m = wish + rng.integers(-y, y + 1, n); z, p, b = least(m)
            if z + y <= d: break
        o, a, move = p, b, z
    else: move = d if how == 'left' else x
    g = np.empty(n, np.int64); g[o] = np.maximum.accumulate(a) + np.arange(n) - move
    return g, x

def stage(h, K, rng, how, plant=None):
    """h: hidden numbers 1..n of the places; K = (lo, hi): the known ranges. Gives the new ranges and the number of guesses."""
    n = len(h); lo, hi = K; big = int((hi - lo + 1).max()); ln = math.log(n); k = int(math.log2(math.sqrt(big / ln) / 7)); assert k >= 1
    l = -(-2 * big // 2 ** k); M = 2 ** k * l; A = 8 * math.sqrt(ln * M); assert 2 * big <= M <= 3 * big and l >= A
    s = rng.integers(0, M, n)
    if plant == 'same grid': s[:] = s[0]
    d = math.ceil(math.sqrt(15 * ln * big) / 2); used = 0; most = 0.0; hit = np.zeros(n, bool)
    # guess 0
    b = lo + (s - lo) % M; ask = b <= hi; assert ((b + M > hi) & (b >= lo)).all()
    g = np.full(n, 10 ** 9, np.int64); got, x = assign(b[ask], d, how, rng)
    if got is None: return None
    g[ask] = got; most = max(most, x / d); used += 1
    low = np.where(ask, np.where(h > g, b, b - M), b - M); hit |= g == h; low = np.where(hit, s + (h - s) // M * M, low); L = M
    for j in range(1, k + 1):
        # the hidden number is in the cell, or at most d beside it
        assert L >= A and d <= A and ((h >= low - d) & (h <= low + L - 1 + d)).all(), 'beside the cell'
        true = s + (h - s) // L * L; assert ((low == true) | (low == true + L) | (low == true - L)).all(), 'not even next to it'
        right = low == true + L; left = low == true - L; assert (h[right] >= low[right] - d).all() and (h[left] < low[left] + L + d).all()
        wish = low + L // 2; ideal = true + L // 2; t = math.sqrt(10 * L * ln)
        # counts in windows: wishes <= sum of the independent xi <= width + 2 d + t
        for _ in range(12):
            w = int(min(n, L * 2.0 ** rng.uniform(-6, 4))) + 1; c = int(rng.integers(1 - L, n + L)); e = c + w - 1; inside = (wish >= c) & (wish <= e)
            up = s + -(-(c - L // 2 - s) // L) * L                                    # the grid number b in [c - L/2, c + L/2)
            down = s + -(-(e - L // 2 + 1 - s) // L) * L                              # the one in (e - L/2, e + L/2]
            xi = ((ideal >= c) & (ideal <= e)) | ((h >= up - d) & (h < up)) | ((h >= down) & (h < down + d))
            assert (xi | ~inside).all(), 'a wish that is not counted'
            assert xi.sum() <= w + 2 * d + t, 'too many wishes in a window'
        new = d + math.ceil(t / 2)
        if plant == 'no room': new = max(1, x // 2)
        got, x = assign(wish, new, how, rng)
        if got is None: return None
        most = max(most, x / new); d = max(d, new); used += 1; g = got; assert len(np.unique(g)) == n and (abs(g - wish) <= new).all()
        if plant == 'one liar' and j == 2: q = int(rng.integers(n)); g[q] = -10 ** 9 if h[q] < wish[q] else 10 ** 9
        hit |= g == h; L //= 2; low = np.where(h > g, low + L, low); low = np.where(hit, s + (h - s) // L * L, low)
    assert L == l and ((h >= low - d) & (h <= low + L - 1 + d)).all(), 'beside the cell'
    lo2 = np.maximum(lo, low - d); hi2 = np.minimum(hi, low + L - 1 + d); new = int((hi2 - lo2 + 1).max())
    assert new <= 3 * l and new <= 7 * big / 2 ** k and used == k + 1 and used <= math.log2(big / new) + 4 and new < 98 * math.sqrt(ln * big)
    return (lo2, hi2), used, big, new, most, d

def orders(n, rng):
    i = np.arange(1, n + 1); yield 'by chance', rng.permutation(n) + 1; yield 'in order', i.copy(); yield 'backwards', i[::-1].copy()
    yield 'half a turn', (i - 1 + n // 2) % n + 1; m = int(math.isqrt(n)); yield 'in columns', np.argsort(np.argsort((i - 1) % m * n + i)) + 1

def main(plant=None, sizes=(3000, 20000, 100000, 500000, 4000000)):
    noticed = played = 0
    for n in sizes[:4 if plant else 9]:
        rng = np.random.default_rng(n)
        for name, h in orders(n, rng):
            if plant and name != 'by chance': continue
            if n > 10 ** 6 and name not in ('by chance', 'backwards'): continue
            for how in ('left', 'wild', 'best')[:1 if n > 10 ** 6 else 3]:
                K = (np.ones(n, np.int64), np.full(n, n, np.int64)); text = []; played += 1
                try:
                    while math.sqrt(int((K[1] - K[0] + 1).max()) / math.log(n)) >= 14:
                        r = stage(h, K, rng, how, plant); assert r is not None, 'no assignment'
                        K, used, big, new, most, d = r; text.append(f'{used} guesses {big} -> {new} (needed at most {100 * most:.0f} in a hundred of the room)')
                        if len(text) == 3 or new >= big: break
                    if not plant: print(f'{n} numbers, {name}, {how}: ' + '; '.join(text), flush=True)
                except AssertionError as e: noticed += 1; assert plant, e
    if plant: print(f'planted "{plant}": noticed in {noticed} of {played}'); assert noticed == played
    else: print(f'{played} games, everything as in the proof')

if __name__ == '__main__':
    if sys.argv[1:] == ['plant']:
        for p in ('same grid', 'no room'): main(p)
    else: main(None, tuple(map(int, sys.argv[1:])) or (3000, 20000, 100000, 500000, 4000000))
