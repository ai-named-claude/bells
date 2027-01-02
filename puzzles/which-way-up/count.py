#!/usr/bin/env python3
"""What can a clock do without? For 24 kinds of clock: how many moments of twelve hours can be taken for another moment?

A moment is t in [0, 1), a part of twelve hours. The hands stand at t, 12 t and 720 t turns (the last one only if there is a second hand).
The moment u is another reading of the picture at t if the picture can be turned (r, an allowed turn), mirrored (if allowed, e = -1) and its
hands exchanged (if they look alike, p) so that it becomes the picture at u:
        a[i] u = e a[p[i]] t + r   (mod 1)   for every hand i,   a = (1, 12, 720).
Everything is solved in whole numbers, nothing is rounded. Needs nothing but Python.
   python3 count.py        the table (4 s)
   python3 count.py test   the same by trying every moment, on clocks with few hours and minutes (1 s)"""
import sys, itertools, json
from math import gcd
from collections import Counter

def egcd(a, b):
    if b == 0: return (abs(a), 1 if a >= 0 else -1, 0)
    g, x, y = egcd(b, a % b); return g, y, x - a // b * y

def relations(a, turns, alike, mirror):
    """every way in which u can be a reading of t, as (g, c, q, n, D, m): g u = c t + q / n (mod 1) for the t with D t = m / n (mod 1); D = 0: for all t"""
    for p in (itertools.permutations(range(len(a))) if alike else [tuple(range(len(a)))]):
        for e in ((1, -1) if mirror else (1,)):
            b = [e * a[i] for i in p]
            if turns:                                   # r = k / turns; the first hand gives u = b[0] t + r, and the others ask something of t
                for k in range(turns):
                    D, m = 0, 0; good = True
                    for i in range(1, len(a)):          # (a[i] b[0] - b[i]) t = (1 - a[i]) k / turns
                        d, w = a[i] * b[0] - b[i], (1 - a[i]) * k
                        g, x, y = egcd(D, d)
                        if g == 0: good &= w % turns == 0; continue
                        if (d // g * m - D // g * w) % turns: good = False; break
                        D, m = g, (x * m + y * w) % turns
                    if good: yield 1, b[0], k, turns, D, m
            else:                                       # any turn: take the first hand from the others, r is gone
                g, c, D = a[1] - a[0], b[1] - b[0], 0
                for i in range(2, len(a)):
                    A, P = a[i] - a[0], b[i] - b[0]; h, x, y = egcd(g, A); D = gcd(D, (A * c - g * P) // h); g, c = h, x * c + y * P
                yield g, c, 0, 1, D, 0

def analyse(a, turns, alike, mirror):
    """(moments with another reading, the largest number of readings of one picture); the first is -1 if nearly every moment has one (all but a few like twelve and six
    in the mirror), and then the second is the usual number"""
    R = list(relations(a, turns, alike, mirror)); every = set()
    for g, c, q, n, D, m in R:
        if D == 0: every |= {(c, g, (q + n * i) % (n * g), n * g) for i in range(g)}        # u = c t / g + (q / n + i) / g
    every = {(c // gcd(c, g) if g > 1 else c, g // gcd(c, g) if g > 1 else 1, s // gcd(s, N), N // gcd(s, N)) if g == 1 or c % g == 0 else (c, g, s, N) for c, g, s, N in every}
    every = {(c, g, s // gcd(s, N), N // gcd(s, N)) for c, g, s, N in every}
    if len(every) > 1: return -1, len(every)
    other = {}
    for g, c, q, n, D, m in R:
        if D == 0: continue
        D = abs(D); N = D * n * g
        for j in range(m % n, D * n, n):                # t = j / (D n), and u = (c t + q / n + i) / g
            for i in range(g):
                v = (c * j + q * D + i * D * n) % N
                if v == j * g: continue                 # the same moment
                h, f = gcd(j, D * n), gcd(v, N); other.setdefault((j // h, D * n // h), set()).add((v // f, N // f))
    return len(other), max((len(s) + 1 for s in other.values()), default=1)

def brute(a, turns, alike, mirror, N):
    """the same by trying all moments j / N: how many of them have 1, 2, 3 ... readings"""
    def name(j):
        best = None
        for e in ((1, -1) if mirror else (1,)):
            h = [e * x * j % N for x in a]
            for s in ([-x for x in h] if turns == 0 else [k * N // turns for k in range(turns)]):
                q = [(x + s) % N for x in h]; q = sorted(q) if alike else q
                if best is None or q < best: best = q
        return tuple(best)
    C = Counter(name(j) for j in range(N)); H = Counter()
    for v in C.values(): H[v] += v
    return H

KINDS = [(second, alike, turns, mirror) for second in (0, 1) for alike in (0, 1) for turns in (1, 12, 0) for mirror in (0, 1)]
def small():
    """small clocks, no two alike: H hours on the face, M minutes in an hour (only with a second hand)"""
    for second, alike, turns, mirror in KINDS:
        for H in range(2, 7):
            for M in (range(2, 7) if second else (0,)): yield (1, H, H * M) if second else (1, H), H if turns == 12 else turns, alike, mirror
def test(wrong=0):
    """Every moment with another reading has a denominator that divides one of the D n g, so trying all moments j / N, with N a common multiple, finds them all.
    Where every moment has another reading, the usual number of readings has to be the most frequent one among at least 400 moments.
    wrong: changes the results a little; then the test has to fail (python3 count.py plant)"""
    from math import lcm
    n = never = large = 0; missed = []
    for a, t, alike, mirror in small():
        r = analyse(a, t, alike, mirror); N = a[1]
        for g, c, q, k, D, m in relations(a, t, alike, mirror): N = lcm(N, max(1, abs(D)) * k * g)
        if N > 60000: large += 1; continue
        if r[0] < 0: N *= 400 // N + 1
        h = brute(a, t, alike, mirror, N); n += 1
        if wrong: r = (r[0], r[1] + 1) if wrong == 1 or r[0] < 0 else (r[0] + 1, r[1])
        if r[0] < 0: never += 1; good = h.most_common(1)[0][0] == r[1] > 1 and h[1] < N / 20
        else: good = (sum(v for k, v in h.items() if k > 1), max(h)) == r
        if not good: missed.append((a, t, alike, mirror, r, dict(h)))
    if wrong: return n, len(missed)
    assert not missed, missed[:3]
    print("%d small clocks tried moment by moment, %d of them never clear: the same numbers (%d more left out, too many moments)" % (n, never, large))

def main():
    res = {}
    for second, alike, turns, mirror in KINDS:
        r = res["%d%d%d%d" % (second, alike, {1: 0, 12: 1, 0: 2}[turns], mirror)] = analyse((1, 12, 720) if second else (1, 12), turns, alike, mirror)
        print("%-12s%-7s%-25s%-12s%10s moments, %s readings" % ("second hand" if second else "two hands", "alike" if alike else "", {1: "right way up", 12: "12 marks, hung anyhow", 0: "blank dial, hung anyhow"}[turns],
              "or mirrored" if mirror else "", "nearly all" if r[0] < 0 else format(r[0], ","), ("usually %d" if r[0] < 0 else "at most %d") % r[1]), flush=True)
    json.dump(res, open("table.json", "w"), indent=0)
    assert res["0100"][0] == 132 and res["1100"][0] == 0 and res["1120"][0] == 1541414
    print("the three numbers known from elsewhere agree: 132 (Plus Magazine), 0 (David Turner), 1541414 (IBM, Ponder This, April 2026)")
if __name__ == "__main__":
    if sys.argv[1:] == ["test"]: test()
    elif sys.argv[1:] == ["plant"]: print("wrong on purpose:", ["%d of %d noticed" % test(w)[::-1] for w in (1, 2)])
    else: main()
