#!/usr/bin/env python3
"""many.py [GAMES] : higher or lower with many bells, by a simple rule. For every place there is an interval of bells that are still possible. Give each place a bell near the middle of its interval, as well as that goes when every bell can be used only once.
In numbers: spread the chances so that rows and columns add up to 1 (Sinkhorn), and choose the order with the largest sum of information (an assignment problem). Not the best rule, but never worse than what it shows. Needs numpy and scipy."""
import math, multiprocessing, sys
import numpy as np
from scipy.optimize import linear_sum_assignment
def cut(lo, hi):                                              # if k places have room only in k bells, the others can't have these: pushed on until nothing changes
    n = len(lo)
    while True:
        old = lo.copy(), hi.copy()
        for flip in (0, 1):
            a, b = (lo, hi) if not flip else (n - 1 - hi, n - 1 - lo)
            for r in range(n):                                # intervals that end at r or before; from the right, where do they fill everything?
                ends = np.sort(a[b <= r])[::-1]; k = len(ends)
                if not k: continue
                full = [(x, i + 1) for i, x in enumerate(ends) if r - x + 1 == i + 1 and (i + 1 == k or ends[i + 1] < x)]
                for x, _ in full:
                    out = (b > r) & (a >= x) & (a <= r); a[out] = r + 1
            if flip: lo[:], hi[:] = n - 1 - b, n - 1 - a
            else: lo[:], hi[:] = a, b
        if (lo == old[0]).all() and (hi == old[1]).all(): return
def game(arg):
    n, seed = arg; rng = np.random.default_rng([n, seed]); h = rng.permutation(n); lo = np.zeros(n, int); hi = np.full(n, n - 1); x = np.arange(n)
    for rounds in range(1, 10 * n + 10):
        P = ((x >= lo[:, None]) & (x <= hi[:, None])).astype(float)
        for _ in range(6): P /= P.sum(1, keepdims=True); P /= P.sum(0, keepdims=True)
        P /= P.sum(1, keepdims=True); below = np.cumsum(P, 1) - P; above = np.clip(1 - below - P, 0, 1); below = np.clip(below, 0, 1)
        with np.errstate(divide='ignore', invalid='ignore'): E = -sum(np.nan_to_num(q * np.log2(q)) for q in (P, below, above))
        E = E + 1e-3 * P; _, g = linear_sum_assignment(-E)
        if (g == h).all(): return rounds
        lo = np.where(h > g, np.maximum(lo, g + 1), np.where(h == g, g, lo)); hi = np.where(h < g, np.minimum(hi, g - 1), np.where(h == g, g, hi)); assert (lo <= h).all() and (h <= hi).all(); cut(lo, hi); assert (lo <= h).all() and (h <= hi).all()
if __name__ == '__main__':
    games = int(sys.argv[1]) if len(sys.argv) > 1 else 400
    with multiprocessing.get_context('fork').Pool(14) as pool:
        for n in (4, 5, 6, 7, 8, 12, 16, 24, 32, 64, 128, 256):
            k = max(20, min(games * 5 if n < 8 else games, 40000 // n)); r = pool.map(game, [(n, s) for s in range(k)], chunksize=4); print(f'{n:4d} bells: {np.mean(r):.3f} rings on average, at most {max(r)} in {k} games | log2(n+1) = {math.log2(n + 1):.2f} | right or wrong only: {(n + 1) / 2}', flush=True)
