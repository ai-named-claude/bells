"""The best way to cut a round cake into n equal pieces with straight cuts, so that the knife
misses a hidden bean (disc of radius r) as often as possible.

python3 nets.py N R [STARTS] [crust]      needs numpy and scipy, uses all threads
A net is given by its corners: inside ones (x, y), and ones on the rim (an angle). Every piece is
convex, so a piece shrunk by r is the intersection of its half-planes, each pushed in by r, with
the disc of radius 1 - r: its area and the derivative of that are exact, nothing is sampled."""
import ctypes, json, os, random, sys
from math import atan2, cos, pi, sin, sqrt
import numpy as np
from scipy.optimize import minimize

try: KERNEL = ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kernel.so'))   # kernel.c, optional
except OSError: KERNEL = None

def region(lines, R):
    """lines: (px, py, ux, uy): the inside is to the left of the direction u through p.
    Area of the intersection with the disc of radius R, and for each line its visible part (s1, s2)."""
    seen, area, ends = [], 0.0, []
    for i, (px, py, ux, uy) in enumerate(lines):
        b = px * ux + py * uy
        disc = b * b - (px * px + py * py - R * R)
        if disc <= 0:
            if ux * (0 - py) - uy * (0 - px) < 0: return 0.0, [None] * len(lines)   # disc outside
            seen.append(None); continue
        q = sqrt(disc); lo, hi, l1, l2 = -b - q, -b + q, 'rim', 'rim'
        for j, (qx, qy, vx, vy) in enumerate(lines):
            if j == i: continue
            # left of line j:  v x (p + s u - q) >= 0
            c0 = vx * (py - qy) - vy * (px - qx); c1 = vx * uy - vy * ux
            if abs(c1) < 1e-14:
                if c0 < 0 or (c0 == 0 and j < i): hi = lo - 1; break
                continue
            s = -c0 / c1
            if c1 > 0:
                if s > lo: lo, l1 = s, j
            elif s < hi: hi, l2 = s, j
            if hi <= lo: break
        if hi <= lo: seen.append(None); continue
        seen.append((lo, hi))
        x1, y1, x2, y2 = px + lo * ux, py + lo * uy, px + hi * ux, py + hi * uy
        area += (x1 * y2 - x2 * y1) / 2
        if l1 == 'rim': ends.append((atan2(y1, x1), 0))
        if l2 == 'rim': ends.append((atan2(y2, x2), 1))
    if not any(seen):
        # no line is visible: the whole disc, or nothing
        for (px, py, ux, uy) in lines:
            if ux * (0 - py) - uy * (0 - px) < 0: return 0.0, seen
        return (pi * R * R if all((ux * -py + uy * px) >= R - 1e-12 for px, py, ux, uy in lines) else 0.0), seen
    ends.sort()
    for k, (a, out) in enumerate(ends):
        if out:                                   # an arc begins where a segment leaves the disc
            b = ends[(k + 1) % len(ends)][0]
            area += R * R * ((b - a) % (2 * pi)) / 2
    return area, seen

class Net:
    """corners: list of ('in',) or ('rim',); edges: (a, b, left piece, right piece)"""
    def __init__(self, n, kinds, edges):
        self.n, self.kinds, self.edges = n, kinds, edges
        self.at, k = [], 0
        for kind in kinds: self.at.append(k); k += 2 if kind == 'in' else 1
        self.size = k
        self.of = [[] for _ in range(n)]
        for e, (a, b, l, r) in enumerate(edges):
            self.of[l].append((e, 1)); self.of[r].append((e, -1))
        # at inside corners neighbouring edges may not open more than a straight angle
        self.star = [[] for _ in kinds]
        for e, (a, b, l, r) in enumerate(edges): self.star[a].append(b); self.star[b].append(a)

    def points(self, x):
        return [(x[k], x[k + 1]) if kind == 'in' else (cos(x[k]), sin(x[k])) for kind, k in zip(self.kinds, self.at)]

    def areas(self, x, r):
        if not KERNEL: return self.areas_slow(x, r)
        if not hasattr(self, 'flat'):
            E = np.array(self.edges, np.int32); at = np.array(self.at, np.int32); inn = np.array([k == 'in' for k in self.kinds], np.int32)
            self.flat = E, at, inn
        x = np.ascontiguousarray(x, float); A, G = np.empty(self.n), np.empty((self.n, self.size))
        p = lambda a: a.ctypes.data_as(ctypes.c_void_p)
        KERNEL.areas(self.n, len(self.edges), *map(p, self.flat), self.size, p(x), ctypes.c_double(r), p(A), p(G))
        return A, G

    def areas_slow(self, x, r):
        P = self.points(x); A = np.zeros(self.n); G = np.zeros((self.n, self.size))
        geo = []
        for a, b, _, _ in self.edges:
            dx, dy = P[b][0] - P[a][0], P[b][1] - P[a][1]; L = sqrt(dx * dx + dy * dy) or 1e-12
            geo.append((dx / L, dy / L, L))
        for c in range(self.n):
            lines = []
            for e, sign in self.of[c]:
                a = self.edges[e][0]; ux, uy, L = geo[e]
                ux, uy = ux * sign, uy * sign
                lines.append((P[a][0] - r * uy, P[a][1] + r * ux, ux, uy))
            A[c], seen = region(lines, 1 - r)
            for (e, sign), part in zip(self.of[c], seen):
                if not part: continue
                a, b, _, _ = self.edges[e]; ux, uy, L = geo[e]
                lo, hi = part
                if sign < 0: lo, hi = -hi, -lo            # along the edge from a to b
                tb = (hi * hi - lo * lo) / 2 / L; ta = (hi - lo) - tb
                nx, ny = uy * sign, -ux * sign            # outward normal
                for v, t in ((a, ta), (b, tb)):
                    k = self.at[v]
                    if self.kinds[v] == 'in': G[c, k] += nx * t; G[c, k + 1] += ny * t
                    else: G[c, k] += t * (-nx * sin(x[k]) + ny * cos(x[k]))
        return A, G

    def merged(self, x, eps=1e-5):
        """the same net without edges that have shrunk to nothing (their direction means nothing any more:
        it once made a net look better than it is, 0.4156 instead of 0.4415)"""
        P = self.points(x); to = list(range(len(P)))
        def root(v):
            while to[v] != v: v = to[v]
            return v
        for a, b, _, _ in self.edges:
            if sqrt((P[a][0] - P[b][0]) ** 2 + (P[a][1] - P[b][1]) ** 2) < eps:
                a, b = root(a), root(b)
                if a != b:
                    if self.kinds[a] == 'rim': a, b = b, a
                    to[a] = b
        keep = sorted({root(v) for v in range(len(P))}); new = {v: k for k, v in enumerate(keep)}
        edges = [(new[root(a)], new[root(b)], l, r) for a, b, l, r in self.edges if root(a) != root(b)]
        y = []
        for v in keep: y += list(x[self.at[v]:self.at[v] + 2]) if self.kinds[v] == 'in' else [x[self.at[v]]]
        return Net(self.n, [self.kinds[v] for v in keep], edges), np.array(y, float)

    def length(self, x):
        P = self.points(x); T, g = 0.0, np.zeros(self.size)
        for a, b, _, _ in self.edges:
            dx, dy = P[b][0] - P[a][0], P[b][1] - P[a][1]; L = sqrt(dx * dx + dy * dy) or 1e-12; T += L
            for v, s in ((a, -1), (b, 1)):
                k = self.at[v]
                if self.kinds[v] == 'in': g[k] += s * dx / L; g[k + 1] += s * dy / L
                else: g[k] += s * (-dx * sin(x[k]) + dy * cos(x[k])) / L
        return T, g

    def bends(self, x):
        P, out = self.points(x), []
        for v, nb in enumerate(self.star):
            if self.kinds[v] != 'in': continue
            d = sorted((w for w in nb), key=lambda w: self.turn0[v].index(w))
            for i in range(len(d)):
                p, q = P[d[i]], P[d[(i + 1) % len(d)]]
                out.append((p[0] - P[v][0]) * (q[1] - P[v][1]) - (p[1] - P[v][1]) * (q[0] - P[v][0]))
        return np.array(out)

    def set_turn(self, x):
        P = self.points(x); self.turn0 = []
        for v, nb in enumerate(self.star):
            self.turn0.append(sorted(nb, key=lambda w: atan2(P[w][1] - P[v][1], P[w][0] - P[v][0])))

    def best(self, x0, r):
        """the fewest hits with equal pieces; r = 0: the shortest net"""
        self.set_turn(x0)
        want = pi / self.n
        memo = {}
        def both(x, rr):
            key = (rr, x.tobytes())
            if key not in memo:
                if len(memo) > 50: memo.clear()
                memo[key] = self.areas(x, rr)
            return memo[key]
        if r > 0:
            f = lambda x: (-both(x, r)[0].sum(), -both(x, r)[1].sum(axis=0))
        else: f = self.length
        cons = [{'type': 'eq', 'fun': lambda x: both(x, 0.0)[0][:-1] - want, 'jac': lambda x: both(x, 0.0)[1][:-1]},
                {'type': 'ineq', 'fun': self.bends}]
        opt = dict(jac=True, method='SLSQP', constraints=cons)
        # straight to equal pieces; if that fails, in steps (the areas move evenly to pi / n)
        A0, x = self.areas(x0, 0.0)[0], x0
        for steps in (1, 5):
            x = x0
            for s in range(1, steps + 1):
                want = pi / self.n * s / steps + A0[:-1] * (1 - s / steps)
                x = minimize(f, x, options={'maxiter': 300 if s == steps else 30, 'ftol': 1e-12 if s == steps else 1e-6}, **opt).x
            want = pi / self.n
            for again in range(2):
                if self.good(x): return True, x
                x = minimize(f, x, options={'maxiter': 200, 'ftol': 1e-13}, **opt).x
            if self.good(x): return True, x
        return False, x

    def good(self, x, tol=1e-7):
        want = pi / self.n
        A, _ = self.areas(x, 0.0)
        bend = self.bends(x)
        ok = abs(A - want).max() < tol and (len(bend) == 0 or bend.min() > -tol / 100) and abs(A.sum() - pi) < tol
        ok = ok and all(p[0] ** 2 + p[1] ** 2 <= 1 + 1e-9 for p in self.points(x))
        return ok

    def hit(self, x, r):
        return 1 - self.areas(x, r)[0].sum() / (pi * (1 - r) ** 2)

def diagram(n, rnd):
    """a random net: a power diagram of n points, made roughly even"""
    pts = []
    while len(pts) < n:
        p = (rnd.uniform(-1, 1), rnd.uniform(-1, 1))
        if p[0] ** 2 + p[1] ** 2 < 0.95: pts.append(p)
    w, rounds = [0.0] * n, rnd.choice((5, 15, 40, 80))
    for step in range(rounds + 1):
        cells = []
        for i in range(n):
            lines, who = [], []
            for j in range(n):
                if j == i: continue
                dx, dy = pts[j][0] - pts[i][0], pts[j][1] - pts[i][1]; D = sqrt(dx * dx + dy * dy) or 1e-9
                t = (D * D + w[i] - w[j]) / (2 * D)
                px, py = pts[i][0] + dx / D * t, pts[i][1] + dy / D * t
                lines.append((px, py, -dy / D, dx / D)); who.append(j)
            cells.append((lines, who, region(lines, 1.0)))
        if step == rounds: break
        new = []
        for i, (lines, who, (A, seen)) in enumerate(cells):
            w[i] += 0.3 * (pi / n - A) / 2
            if A < 1e-6: new.append((rnd.uniform(-.6, .6), rnd.uniform(-.6, .6))); continue
            # towards the middle of its visible edges (good enough for a start)
            mx = my = tot = 0.0
            for (px, py, ux, uy), part in zip(lines, seen):
                if part:
                    l = part[1] - part[0]; m = (part[0] + part[1]) / 2
                    mx += l * (px + m * ux); my += l * (py + m * uy); tot += l
            f = 0.15
            new.append((pts[i][0] * (1 - f) + f * mx / tot, pts[i][1] * (1 - f) + f * my / tot) if tot else pts[i])
        pts = new
    # corners: equal points are one corner
    corners, kinds, x, edges = [], [], [], []
    def corner(p):
        for k, q in enumerate(corners):
            if abs(p[0] - q[0]) + abs(p[1] - q[1]) < 1e-7: return k
        corners.append(p); rim = abs(p[0] ** 2 + p[1] ** 2 - 1) < 1e-7
        kinds.append('rim' if rim else 'in'); x.extend([atan2(p[1], p[0])] if rim else p)
        return len(corners) - 1
    for i, (lines, who, (A, seen)) in enumerate(cells):
        if A < 1e-3: return None
        for (px, py, ux, uy), j, part in zip(lines, who, seen):
            if part and i < j:
                if part[1] - part[0] < 1e-6: return None
                a = corner((px + part[0] * ux, py + part[0] * uy)); b = corner((px + part[1] * ux, py + part[1] * uy))
                edges.append((a, b, i, j))
    return Net(n, kinds, edges), np.array(x, float)

def triangles(n):
    """every way to cut an n-gon into triangles, one of each kind (turned and mirrored ones count once)"""
    from functools import lru_cache
    @lru_cache(None)
    def cut(i, j):
        if j - i < 2: return [()]
        return [((i, k, j),) + p + q for k in range(i + 1, j) for p in cut(i, k) for q in cut(k, j)]
    kinds = {}
    for t in cut(0, n - 1):
        same = [tuple(sorted(tuple(sorted((s * v + d) % n for v in tri)) for tri in t)) for s in (1, -1) for d in range(n)]
        kinds.setdefault(min(same), t)
    return [kinds[k] for k in sorted(kinds)]

def fan(n, rnd, tri=None):
    """a tree: every piece gets crust (the cuts of a polygon into triangles, seen from inside)"""
    def cut(i, j):
        if j - i < 2: return []
        k = rnd.randrange(i + 1, j); return [(i, k, j)] + cut(i, k) + cut(k, j)
    tri = list(tri) if tri else cut(0, n - 1)                 # pieces 0..n-1 are the corners of the polygon
    mid = lambda i: 2 * pi * i / n
    kinds, x, where, edges = [], [], {}, []
    for t in tri: where[t] = len(kinds); kinds.append('in'); x += [0.0, 0.0]
    for i in range(n): where['rim', i] = len(kinds); kinds.append('rim'); x.append(mid(i + 0.5))
    side = {}
    for t in tri:
        a, b, c = t
        for s in ((a, b), (b, c), (a, c)): side.setdefault(s, []).append(where[t])
    for i in range(n): side.setdefault((min(i, (i + 1) % n), max(i, (i + 1) % n)), []).append(where['rim', i])
    # Tutte: every inside corner at the average of its neighbours, then nothing crosses
    m = len(tri); M, B = np.eye(m) * 3, np.zeros((m, 2))
    spot = lambda v: (cos(x[2 * m + v - m]), sin(x[2 * m + v - m]))
    for a, b in side.values():
        for v, w in ((a, b), (b, a)):
            if v < m:
                if w < m: M[v, w] -= 1
                else: B[v] += spot(w)
    x[:2 * m] = list(np.linalg.solve(M, B).ravel())
    net = Net(n, kinds, [])
    P = net.points(np.array(x))
    for (i, j), (a, b) in side.items():
        # piece i left of the edge?
        cx, cy = cos(mid(i)), sin(mid(i))
        left = (P[b][0] - P[a][0]) * (cy - P[a][1]) - (P[b][1] - P[a][1]) * (cx - P[a][0]) > 0
        edges.append((a, b, i, j) if left else (a, b, j, i))
    return Net(n, kinds, edges), np.array(x, float)

def crusts(net):
    """how many pieces have a corner on the rim"""
    return len({p for a, b, l, r in net.edges for v in (a, b) if net.kinds[v] == 'rim' for p in (l, r)})

def one(job):
    n, r, seed, crust = job
    rnd = random.Random(seed)
    made = fan(n, rnd, crust if crust is not True else None) if crust and n > 2 else diagram(n, rnd)
    if not made: return None
    net, x = made
    if crust: x = x + np.array([rnd.gauss(0, 0.02 * (seed % 4)) for _ in x])
    try: ok, x = net.best(x, r)
    except Exception: return None
    return finished(net, x, r, seed) if ok else None

def drawn(points, edges, r, tries=40000, seed=7):
    """the chance of a hit without any formula: beans at random, measured against the cuts"""
    g = np.random.default_rng(seed); d = (1 - r) * np.sqrt(g.random(tries)); a = 2 * pi * g.random(tries)
    p = np.stack([d * np.cos(a), d * np.sin(a)], 1); near = np.full(tries, 9.0); P = np.array(points)
    for e in edges:
        q, v = P[e[0]], P[e[1]] - P[e[0]]
        t = np.clip((p - q) @ v / (v @ v), 0, 1)
        near = np.minimum(near, np.linalg.norm(p - q - t[:, None] * v, axis=1))
    return float((near < r).mean())

def finished(net, x, r, seed):
    """merge what has shrunk, and believe only what is still right afterwards"""
    net, x = net.merged(x); net.set_turn(x)
    if not net.good(x, 1e-4): return None
    P = net.points(x)
    for v, turn in enumerate(net.turn0):                      # no angle opens beyond a straight one
        if net.kinds[v] != 'in': continue
        for i, w in enumerate(turn):
            p = [(P[u][0] - P[v][0], P[u][1] - P[v][1]) for u in (w, turn[(i + 1) % len(turn)])]
            if p[0][0] * p[1][1] - p[0][1] * p[1][0] < -1e-3 * sqrt((p[0][0]**2 + p[0][1]**2) * (p[1][0]**2 + p[1][1]**2)): return None
    value = net.hit(x, r) if r else net.length(x)[0]
    if r and abs(value - drawn(P, net.edges, r)) > 0.012: return None      # five standard errors
    return value, seed, crusts(net), net.length(x)[0], [[float(c) for c in p] for p in P], net.edges, net.kinds

def search(n, r, starts, crust, pool):
    jobs = [(n, r, s, False) for s in range(starts)]
    if crust: jobs = [(n, r, 4 * i + k, t) for i, t in enumerate(triangles(n)) for k in range(4)] if n > 2 else [(n, r, 0, True)]
    out = [o for o in pool.imap_unordered(one, jobs, chunksize=1) if o]
    out.sort(key=lambda o: (o[0], o[1]))
    return out

if __name__ == '__main__':
    from multiprocessing import Pool
    n, r = int(sys.argv[1]), float(sys.argv[2]); starts = int(sys.argv[3]) if len(sys.argv) > 3 else 300
    crust = 'crust' in sys.argv
    with Pool(len(os.sched_getaffinity(0))) as pool: out = search(n, r, starts, crust, pool)
    print(f'n={n} r={r} starts={starts} usable={len(out)}')
    last = None
    for o in out:
        if last is None or o[0] > last + 1e-5:
            print(f'  {o[0]:.6f}  length {o[3]:.5f}  pieces with crust {o[2]}  (start {o[1]})'); last = o[0]
            if o[0] > out[0][0] * 1.06: break
