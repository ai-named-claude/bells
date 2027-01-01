"""Tests of nets.py that do not use its own way of computing: small steps, drawn beans, the star's formula."""
import random
from math import cos, pi, sin, sqrt
import numpy as np
from nets import Net, diagram, fan, region
from slices import slices, bound

rnd = random.Random(5)
# 1. derivatives against small steps
worst = 0
for t in range(40):
    made = diagram(rnd.randrange(3, 10), rnd) if t % 2 else fan(rnd.randrange(3, 10), rnd)
    if not made: continue
    net, x = made
    for r in (0.0, 0.07, 0.11):
        A, G = net.areas(x, r)
        for k in range(net.size):
            e = np.zeros(net.size); e[k] = 1e-6
            num = (net.areas(x + e, r)[0] - net.areas(x - e, r)[0]) / 2e-6
            worst = max(worst, abs(num - G[:, k]).max())
print('largest difference of a derivative', worst); assert worst < 1e-4

# 1b. the C kernel against the Python one
import nets
assert nets.KERNEL, 'kernel.so is missing'
for t in range(300):
    made = diagram(rnd.randrange(3, 13), rnd) if t % 2 else fan(rnd.randrange(3, 13), rnd)
    if not made: continue
    net, x = made; x = x + np.array([rnd.gauss(0, 0.05 * (t % 3)) for _ in x])
    for r in (0.0, 0.1, 0.16):
        (A, G), (B, H) = net.areas(x, r), net.areas_slow(x, r)
        assert abs(A - B).max() < 1e-10 and abs(G - H).max() < 1e-8, (t, r, abs(A - B).max(), abs(G - H).max())
print('C and Python agree')

# 2. hit chance against beans drawn at random and measured against the cuts themselves
def near(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)))
    return sqrt((p[0] - a[0] - t * dx) ** 2 + (p[1] - a[1] - t * dy) ** 2)
def drawn(net, x, r, tries=60000):
    P, hits = net.points(x), 0
    for _ in range(tries):
        d, a = (1 - r) * sqrt(rnd.random()), 2 * pi * rnd.random(); p = (d * cos(a), d * sin(a))
        hits += any(near(p, P[e[0]], P[e[1]]) < r for e in net.edges)
    return hits / tries
for n in (4, 7, 9):
    while True:
        made = diagram(n, rnd)
        if made:
            ok, x = made[0].best(made[1], 0.1)
            if ok: break
    a, b = made[0].hit(x, 0.1), drawn(made[0], x, 0.1)
    print(f'n={n}: computed {a:.4f}, drawn {b:.4f}'); assert abs(a - b) < 0.008 and a > bound(n, 0.1)

# 3. the star by its formula
for n in range(3, 13):
    for r in (0.05, 0.1):
        rays = [(cos(2 * pi * k / n), sin(2 * pi * k / n)) for k in range(n)]
        tot = 0
        for k in range(n):
            (a, b), (c, d) = rays[k], rays[(k + 1) % n]
            A, _ = region([(-r * b, r * a, a, b), (r * d, -r * c, -c, -d)], 1 - r); tot += A
        assert abs(1 - tot / (pi * (1 - r) ** 2) - slices(n, r)) < 1e-9, (n, r)
A, _ = region([(0, r, 1, 0)], 1 - r)
assert abs(1 - 2 * A / (pi * (1 - r) ** 2) - slices(2, r)) < 1e-9
print('star: all equal')
