"""collide.py [N]: tries to break the claim that no two pieces, and no rod and piece, ever meet.

N irregular solids with triangles as faces (so the hole side has three edges at every corner), each cut from an
irregular point inside; motions as far from harmless as possible (one seam or more just stays shut); points drawn
inside the pieces and on the rods (thin ones, which stay inside the one piece they enter: that is a condition, see README.md), moved, and then asked: are you inside another piece? Control: the same with
motions that break the rule at one seam or more.   python3, no libraries
"""
import random, sys, itertools
from math import sqrt
dot = lambda a, b: sum(x*y for x, y in zip(a, b))
add = lambda a, b, s=1.0: tuple(x + s*y for x, y in zip(a, b))
mul = lambda a, s: tuple(x*s for x in a)
def cross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def solve(rows, rhs):
    a, b, c = rows; d = dot(a, cross(b, c)); x = [0.0]*3
    for r, k in ((cross(b, c), rhs[0]), (cross(c, a), rhs[1]), (cross(a, b), rhs[2])): x = [p + k*q/d for p, q in zip(x, r)]
    return tuple(x)

def solid(rnd, n):
    """n corners v_f on a lopsided ball, the origin inside; faces as triples; planes n_i . x = 1"""
    while True:
        V = []
        for _ in range(n):
            g = [rnd.gauss(0, 1) for _ in range(3)]; l = sqrt(dot(g, g)); V.append((g[0]/l*rnd.choice((1, 1, 1.0)), g[1]/l*1.3, g[2]/l*.8))
        o = [rnd.uniform(-.35, .35) for _ in range(3)]; V = [add(v, o, -1) for v in V]; F = []
        for t in itertools.combinations(range(n), 3):
            m = cross(add(V[t[1]], V[t[0]], -1), add(V[t[2]], V[t[0]], -1)); h = dot(m, V[t[0]])
            if h < 0: m = mul(m, -1); h = -h
            if all(dot(m, v) <= h + 1e-9 for v in V): F.append((t, mul(m, 1/h) if h > 1e-9 else None))
        if all(m and min(1/sqrt(dot(m, m)) for _, m in [(0, m)]) > .08 for _, m in F) and len(F) == 2*n - 4: return V, F

def trial(rnd, n, spoil=False):
    V, F = solid(rnd, n); N = [m for _, m in F]
    E = [(i, j) for i in range(len(F)) for j in range(i+1, len(F)) if len(set(F[i][0]) & set(F[j][0])) == 2]; assert len(E) == 3*n - 6
    # hole = {x : v_f . x <= h_f}; its corner for piece i solves the three equations of face i. h = 1: the partner itself
    def tips(h): return [solve([V[k] for k in t], [h[k] for k in t]) for t, _ in F]
    dh = [rnd.uniform(-1, 1) for _ in V]; p0, p1 = tips([1.0]*n), tips(dh)
    s = lambda p, i, j: dot(add(p[j], p[i], -1), add(N[j], N[i], -1)) / dot(add(N[j], N[i], -1), add(N[j], N[i], -1))
    a = min((1/-s(p1, i, j) for i, j in E if s(p1, i, j) < 0), default=None)       # the largest step before a seam shuts
    if a is None: return trial(rnd, n, spoil)
    if spoil: a *= 1.6                                                             # or beyond it
    T = 10**rnd.uniform(-1.5, 1.2); p = [mul(add(x, y, a), T) for x, y in zip(p0, p1)]
    for i, j in E: d = add(p[j], p[i], -1); e = add(N[j], N[i], -1); assert dot(cross(d, e), cross(d, e)) < 1e-12*max(1, dot(d, d))*dot(e, e)**1.0 + 1e-10
    inside = lambda x, k: (lambda y: dot(N[k], y) < 1 - 1e-9 and all(dot(N[k], y) > dot(m, y) + 1e-7 for i, m in enumerate(N) if i != k))(add(x, p[k], -1))
    bad = seen = rods = badrod = 0
    for k, (t, _) in enumerate(F):                                     # points of the pieces
        for _ in range(40):
            w = [rnd.expovariate(1) for _ in range(3)]; q = rnd.random()**.33/sum(w); x = (0, 0, 0)
            for c, f in zip(w, t): x = add(x, V[f], c*q)
            y = add(x, p[k]); seen += 1; bad += any(inside(y, l) for l in range(len(F)) if l != k)
    for i, j in E:                                                     # rods, each as long as it fits into the neighbour
        f, g = set(F[i][0]) & set(F[j][0])
        for a_, b_ in ((i, j), (j, i)):
            w = add(mul(V[f], rnd.uniform(.05, .45)), V[g], rnd.uniform(.05, .45)); e = add(N[b_], N[a_], -1); L = 0
            for m in N:                                                # leave piece b_ at n_b.x = 1 or where another n is as great
                if m is not N[b_]:
                    r = dot(add(m, N[b_], -1), e)
                    if r > 1e-12 and m is not N[a_]: L = min(L or 1e9, dot(add(N[b_], m, -1), w)/r)
            r = dot(N[b_], e); L = min(L or 1e9, (1 - dot(N[b_], w))/r) if r > 1e-12 else L
            for _ in range(12):
                r = rnd.random()*L; y = add(add(w, e, r), p[a_]); rods += 1; badrod += any(inside(y, l) for l in range(len(F)) if l != b_ and l != a_)
                sb = s(p, a_, b_) if a_ < b_ else s(p, b_, a_)
                if r < sb - 1e-7: badrod += inside(y, b_) or inside(y, a_)      # in the gap: in no piece at all
    return seen, bad, rods, badrod
if __name__ == "__main__":
    many = int(sys.argv[1]) if len(sys.argv) > 1 else 300; rnd = random.Random(5)
    for spoil in (False, True):
        tot = [0]*4
        for k in range(many): tot = [a + b for a, b in zip(tot, trial(rnd, rnd.choice((5, 6, 7, 8, 9, 10)), spoil))]
        print("rule broken at some seam (control):" if spoil else "motions by the rule:", f"{many} solids, {tot[0]} points of pieces, {tot[1]} inside another piece; {tot[2]} points of rods, {tot[3]} where they must not be")
