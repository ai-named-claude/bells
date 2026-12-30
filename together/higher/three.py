#!/usr/bin/env python3
"""three.py : the plan of the proof. Higher or lower with n bells takes at most 3p rings, p = the smallest whole number with 3 * 2^p - 2 >= n (for n >= 4).
One phase: every place knows an interval of at most 2q bells for its hidden bell. Ring an order a that is still possible; then a + q in every place where that is still inside the interval; then a - q likewise. Afterwards every interval has at most q - 1 bells (or 1).
Here all orders of 4 to 8 bells and random ones of up to 1000 are played, and every single claim of the proof is asserted on the way."""
import heapq, itertools, random, sys
def possible(lo, hi):                                         # an order that is still possible: bell after bell, always to the open place that has to be served first
    n = len(lo); at = [[] for _ in range(n)]; h = []; a = [None] * n
    for i in range(n): at[lo[i]].append(i)
    for b in range(n):
        for i in at[b]: heapq.heappush(h, (hi[i], i))
        e, i = heapq.heappop(h); assert e >= b; a[i] = b
    return a
def fill(want, n):                                            # the places without a wish get the bells that are left
    used = {b for b in want if b is not None}; assert len(used) == sum(b is not None for b in want); rest = iter(b for b in range(n) if b not in used); return [next(rest) if b is None else b for b in want]
def play(h):
    n = len(h); lo, hi = [0] * n, [n - 1] * n; rings = 0; first = True
    def ring(g):
        nonlocal rings
        assert sorted(g) == list(range(n)); rings += 1
        for i in range(n):
            if h[i] > g[i]: lo[i] = max(lo[i], g[i] + 1)
            elif h[i] < g[i]: hi[i] = min(hi[i], g[i] - 1)
            else: lo[i] = hi[i] = g[i]
        return g == h
    while True:
        L = max(b - a + 1 for a, b in zip(lo, hi)); l, r = lo[:], hi[:]; a = possible(l, r); q = (L + 1) // 2           # l, r: the intervals before this phase
        if ring(a): return rings
        assert L > 1; up = [a[i] + q if a[i] + q <= r[i] else None for i in range(n)]; down = [a[i] - q if a[i] - q >= l[i] else None for i in range(n)]
        assert all(u is None or d is None for u, d in zip(up, down))
        if first:                                             # the first time the places know nothing yet, and both wishes fit into one ring
            first = False
            if ring(fill([d if u is None else u for u, d in zip(up, down)], n)): return rings
        else:
            for w in (up, down):
                if ring(fill(w, n)): return rings
        assert all(y - x + 1 <= max(1, q - 1) for x, y in zip(lo, hi))
def phases(n):
    p, m = 0, 1
    while m < n: p, m = p + 1, 2 * m + 2
    return p
if __name__ == '__main__':
    rnd = random.Random(7)
    for n in range(4, 9): r = [play(list(h)) for h in itertools.permutations(range(n))]; assert max(r) <= 3 * phases(n); print(f'{n:4d} bells, all {len(r)} orders: at most {max(r)} rings, on average {sum(r) / len(r):.2f} | proved: {3 * phases(n)}')
    for n in (10, 11, 22, 23, 46, 94, 190, 382, 1000):
        r = []
        for k in range(max(6, 6000 // n)):
            h = list(range(n))
            if k % 3 == 0: rnd.shuffle(h)
            elif k % 3 == 1: s = rnd.randrange(1, n); h = h[s:] + h[:s]                                                  # turned
            else: h = [b for j in range(0, n, w) for b in reversed(range(j, min(n, j + w)))] if (w := rnd.randrange(2, n + 1)) else h    # blocks read backwards
            r.append(play(h))
        assert max(r) <= 3 * phases(n); print(f'{n:4d} bells, {len(r)} orders: at most {max(r)} rings | proved: {3 * phases(n)}')
