"""order.py SEED : an order of the 70 halls round a circle. The halls fall into ten classes of seven under the renaming 1->2->...->7->1; each class gets one of ten places in every seventh of the circle, and a turn.
Looks for the order in which the 420 pairs of halls with bridges have as few different distances as possible (sum of squares of how often each occurs as large as possible)."""
import sys, random
from itertools import permutations, combinations
def hall(r): f = r[:4]; return tuple(sorted(f)), sum(f[a] > f[b] for a in range(4) for b in range(a + 1, 4)) % 2
def turn(h): f = [*h[0]]; (f.__setitem__(slice(0, 2), f[1::-1]) if h[1] else None); return hall([x % 7 + 1 for x in f])
halls = [(c, o) for c in combinations(range(1, 8), 4) for o in (0, 1)]; cls = []; pos = {}
for h in halls:
    if h in pos: continue
    k = len(cls); cls.append(h)
    for i in range(7): pos[h] = (i, k); h = turn(h)
E = set()
for r in permutations(range(1, 8)):
    q = (r[0], r[2], r[1], r[4], r[3], r[6], r[5]); a, b = hall(r), hall(q); E.add(frozenset((a, b)))
E = [tuple(e) for e in E]; assert len(cls) == 10 and len(E) == 420
# one of each seven
R = {}
for a, b in E: (i, k), (j, l) = pos[a], pos[b]; (i, k, j, l) if k <= l else (j, l, i, k); R.setdefault((k, l, (j - i) % 7) if k <= l else (l, k, (i - j) % 7), 0)
def value(p, t):
    c = {}
    for k, l, d in R: s = ((d + t[l] - t[k]) * 10 + p[l] - p[k]) % 70; s = min(s, 70 - s); c[s] = c.get(s, 0) + 1
    return sum(x * x for x in c.values()), c
rnd = random.Random(int(sys.argv[1])); best = (0,)
import math
for _ in range(30):
    p = list(range(10)); rnd.shuffle(p); t = [rnd.randrange(7) for _ in range(10)]; v = value(p, t)[0]; T = 12
    for s in range(12000):
        T *= .9996; q, u = p[:], t[:]
        if rnd.random() < .5: a, b = rnd.sample(range(10), 2); q[a], q[b] = q[b], q[a]
        else: u[rnd.randrange(10)] = rnd.randrange(7)
        w = value(q, u)[0]
        if w >= v or rnd.random() < math.exp((w - v) / T): p, t, v = q, u, w
        if v > best[0]: best = (v, p[:], t[:])
print(best, sorted(value(best[1], best[2])[1].items()), len(R))
