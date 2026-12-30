#!/usr/bin/env python3
"""The rule to remember: sort the places by the middle of what is still possible there, and write 1, 2, 3, ... in this order
(of equal middles the place further left comes first).

    python3 middle.py small [N]        all orders of 2 to N numbers (9): average, longest game
    python3 middle.py large [SHARE]    games with orders drawn by chance, up to 2^20 numbers
    python3 middle.py file NAME        plays the orders in a file, one per line (bad-orders.txt)

In every guess it is checked that a range which doesn't lie strictly inside another one (beyond it at both ends) gets a number of its own;
so there is something new in every guess, and the rule always comes to an end."""
import itertools, math, sys
import numpy as np

def play(h, look=False):
    """h: many orders of the same length, one per line. Gives the number of guesses for each."""
    k, n = h.shape; at = np.arange(k)[:, None]; lo = np.ones((k, n), np.int32); hi = np.full((k, n), n, np.int32); need = np.zeros(k, np.int32); r = 0; outside = 0
    while (need == 0).any():
        r += 1; order = np.argsort(lo + hi, axis=1, kind='stable'); g = np.empty((k, n), np.int32); g[at, order] = np.arange(1, n + 1, dtype=np.int32)
        need[(need == 0) & (g == h).all(axis=1)] = r; wrong = (g < lo) | (g > hi); outside += int(wrong.sum())
        if look:                                                    # is every range with a number from outside strictly inside another one?
            for i in range(n):
                w = wrong[:, i]
                if w.any(): assert ((lo[w] < lo[w, i][:, None]) & (hi[w] > hi[w, i][:, None])).any(axis=1).all()
        e = g == h; lo = np.where(e, h, np.where(h > g, np.maximum(lo, g + 1), lo)); hi = np.where(e, h, np.where(h < g, np.minimum(hi, g - 1), hi))
        assert (lo <= h).all() and (h <= hi).all() and r < 10 * n + 10
    return need, outside

def small(top):
    for n in range(2, top + 1):
        h = np.array(list(itertools.permutations(range(1, n + 1))), np.int32); need, out = play(h, look=n <= 8)
        print(f'{n} numbers, all {len(h)} orders: {need.sum()} guesses, on average {need.mean():.4f}, longest game {need.max()}, found within 1, 2, ...: {[int((need <= r).sum()) for r in range(1, need.max() + 1)]}', flush=True)

def large(share):
    for n, k in ((16, 40000), (32, 20000), (64, 10000), (128, 5000), (256, 2400), (512, 1200), (1024, 600), (4096, 160), (16384, 40), (65536, 12), (2 ** 18, 4), (2 ** 20, 3)):
        k = max(1, int(k * share)); rng = np.random.default_rng(n); need, out = play(np.array([rng.permutation(n) + 1 for _ in range(k)], np.int32))
        print(f'{n} numbers, {k} games: on average {need.mean():.2f}, that is log2 + {need.mean() - math.log2(n):.2f}, longest game {need.max()}, numbers from outside the range {100 * out / need.sum() / n:.1f} in a hundred', flush=True)

def file(name):
    for line in open(name):
        h = np.array([[int(x) for x in line.split()]], np.int32); n = h.shape[1]; assert sorted(h[0]) == list(range(1, n + 1)); print(f'{n} numbers: {play(h)[0][0]} guesses', flush=True)

if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'small'
    if what == 'small': small(int(sys.argv[2]) if len(sys.argv) > 2 else 9)
    elif what == 'file': file(sys.argv[2])
    else: large(float(sys.argv[2]) if len(sys.argv) > 2 else 1)
