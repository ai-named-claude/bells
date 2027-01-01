"""How a solid cut into cones comes apart: exact computation.

Q is a convex solid with vertices c_i (one per piece). A motion moves piece i by p_i with
p_j - p_i = s_ij (c_j - c_i), s_ij >= 0, for every edge ij of Q (Bell and Ma, Bridges 2026, p. 221).
All numbers are a + b*sqrt(D) with rational a, b: nothing is rounded.
"""
import itertools, sys
from fractions import Fraction as F
from math import gcd

class N:
    """a + b*sqrt(D)"""
    __slots__ = ("a", "b"); D = 5
    def __init__(s, a, b=0): s.a = F(a); s.b = F(b)
    def __add__(s, o): return N(s.a + o.a, s.b + o.b)
    def __sub__(s, o): return N(s.a - o.a, s.b - o.b)
    def __neg__(s): return N(-s.a, -s.b)
    def __mul__(s, o): return N(s.a*o.a + N.D*s.b*o.b, s.a*o.b + s.b*o.a)
    def inv(s):
        n = s.a*s.a - N.D*s.b*s.b
        return N(s.a/n, -s.b/n)
    def sign(s):
        a, b = s.a, s.b
        if a >= 0 and b >= 0: return 1 if (a > 0 or b > 0) else 0
        if a <= 0 and b <= 0: return -1
        t = a*a - N.D*b*b            # a and b have opposite signs
        return (1 if t > 0 else -1) if a > 0 else (1 if t < 0 else -1)
    def zero(s): return s.a == 0 and s.b == 0
    def __eq__(s, o): return s.a == o.a and s.b == o.b
    def __hash__(s): return hash((s.a, s.b))
    def __float__(s): return float(s.a) + float(s.b)*N.D**0.5
    def __repr__(s): return f"({s.a}+{s.b}r)"

O, I = N(0), N(1)
def sub(u, v): return tuple(x - y for x, y in zip(u, v))
def dot(u, v):
    t = O
    for x, y in zip(u, v): t = t + x*y
    return t
def cross(u, v): return (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])

def faces_edges(V):
    """faces (as sorted lists of vertex numbers) and edges of the convex hull; every point must be a vertex"""
    n = len(V); faces = set()
    for i, j, k in itertools.combinations(range(n), 3):
        m = cross(sub(V[j], V[i]), sub(V[k], V[i]))
        if all(x.zero() for x in m): continue
        sg = [dot(m, sub(V[l], V[i])).sign() for l in range(n)]
        if min(sg) >= 0 or max(sg) <= 0:
            faces.add(tuple(l for l in range(n) if sg[l] == 0))
    faces = sorted(faces)
    edges = sorted({tuple(sorted(set(f) & set(g))) for f, g in itertools.combinations(faces, 2) if len(set(f) & set(g)) == 2})
    assert n - len(edges) + len(faces) == 2, (n, len(edges), len(faces))
    return faces, edges

def nullspace(rows, m):
    rows = [r[:] for r in rows]; piv = []; r = 0
    for c in range(m):
        p = next((i for i in range(r, len(rows)) if not rows[i][c].zero()), None)
        if p is None: continue
        rows[r], rows[p] = rows[p], rows[r]
        q = rows[r][c].inv(); rows[r] = [x*q for x in rows[r]]
        for i in range(len(rows)):
            if i != r and not rows[i][c].zero():
                t = rows[i][c]; rows[i] = [x - t*y for x, y in zip(rows[i], rows[r])]
        piv.append(c); r += 1
        if r == len(rows): break
    free = [c for c in range(m) if c not in piv]; basis = []
    for f in free:
        v = [O]*m; v[f] = I
        for i, c in enumerate(piv): v[c] = -rows[i][f]
        basis.append(v)
    return basis

def ring(face, edges):
    """the vertices of a face in order round it"""
    nb = {v: [w for e in edges for w in e if v in e and w != v and w in face] for v in face}
    r = [face[0], nb[face[0]][0]]
    while len(r) < len(face): r.append(next(w for w in nb[r[-1]] if w != r[-2]))
    return r

def stretch_space(V, faces, edges):
    """basis of all s (one number per edge) for which every face still closes"""
    pos = {e: k for k, e in enumerate(edges)}; rows = []
    for f in faces:
        r = ring(f, edges)
        for x in range(3):
            row = [O]*len(edges)
            for i in range(len(r)):
                a, b = r[i], r[(i+1) % len(r)]
                row[pos[tuple(sorted((a, b)))]] = V[b][x] - V[a][x]
            rows.append(row)
    return nullspace(rows, len(edges))

def rank(rows):
    rows = [r[:] for r in rows]; r = 0
    if not rows: return 0
    for c in range(len(rows[0])):
        p = next((i for i in range(r, len(rows)) if not rows[i][c].zero()), None)
        if p is None: continue
        rows[r], rows[p] = rows[p], rows[r]
        q = rows[r][c].inv()
        for i in range(r+1, len(rows)):
            if not rows[i][c].zero():
                t = rows[i][c]*q; rows[i] = [x - t*y for x, y in zip(rows[i], rows[r])]
        r += 1
        if r == len(rows): break
    return r

def rays(basis):
    """extreme rays of {s in span(basis), s >= 0}: double description, exact.
    Returns a list of (s, set of edges with s = 0)."""
    d, m = len(basis), len(basis[0])
    ineq = [tuple(basis[k][e] for k in range(d)) for e in range(m)]      # s_e = ineq[e] . y
    # start with d independent inequalities: a simplicial cone
    start = []
    for e in range(m):
        if rank([list(ineq[i]) for i in start] + [list(ineq[e])]) == len(start) + 1: start.append(e)
        if len(start) == d: break
    R = []
    for e in start:
        others = [list(ineq[i]) for i in start if i != e]
        y = nullspace(others, d) if others else [[I]]
        y = y[0]
        if dot(ineq[e], y).sign() < 0: y = [-x for x in y]
        R.append(y)
    done = list(start)
    val = lambda e, y: dot(ineq[e], y)
    R = [(tuple(y), frozenset(e for e in done if val(e, y).zero())) for y in R]
    for e in range(m):
        if e in done: continue
        v = [val(e, y) for y, _ in R]; sg = [x.sign() for x in v]
        plus = [i for i in range(len(R)) if sg[i] > 0]; minus = [i for i in range(len(R)) if sg[i] < 0]
        new = [(R[i][0], R[i][1] | {e}) if sg[i] == 0 else R[i] for i in range(len(R)) if sg[i] >= 0]
        for i in plus:
            for j in minus:
                Z = R[i][1] & R[j][1]
                if len(Z) < d - 2: continue
                if any(Z <= R[k][1] for k in range(len(R)) if k != i and k != j): continue
                y = [v[i]*b - v[j]*a for a, b in zip(R[i][0], R[j][0])]
                lead = next(x for x in y if not x.zero())
                q = lead.inv() if lead.sign() > 0 else (-lead).inv()
                new.append((tuple(x*q for x in y), Z | {e}))
        R = new; done.append(e)
    out = []
    for y, _ in R:
        s = [val(e, y) for e in range(m)]
        assert all(x.sign() >= 0 for x in s)
        z = frozenset(e for e in range(m) if s[e].zero())
        assert rank([list(ineq[e]) for e in z]) == d - 1 if d > 1 else True
        out.append((s, z))
    assert len({z for _, z in out}) == len(out)
    return out

def groups(z, edges, n):
    """pieces that stay together when the edges in z do not open"""
    p = list(range(n))
    def f(x):
        while p[x] != x: x = p[x]
        return x
    for e in z: p[f(edges[e][0])] = f(edges[e][1])
    g = {}
    for x in range(n): g.setdefault(f(x), []).append(x)
    return sorted(g.values(), key=lambda t: (-len(t), t))

def symmetries(V, edges):
    """all isometries of the vertex set as permutations of the vertices, with their determinant's sign"""
    n = len(V); G = {}
    for i in range(n):
        for j in range(n): G[i, j] = dot(V[i], V[j])
    base = next(t for t in itertools.combinations(range(n), 3)
                if not dot(V[t[0]], cross(V[t[1]], V[t[2]])).zero())
    d0 = dot(V[base[0]], cross(V[base[1]], V[base[2]])).sign()
    sigs = [tuple(G[i, b] for b in base) for i in range(n)]
    out = []
    for im in itertools.permutations(range(n), 3):
        if any(G[base[a], base[b]] != G[im[a], im[b]] for a in range(3) for b in range(3)): continue
        look = {tuple(G[i, b] for b in im): i for i in range(n)}
        try: perm = [look[s] for s in sigs]
        except KeyError: continue
        dt = dot(V[im[0]], cross(V[im[1]], V[im[2]])).sign()
        out.append((tuple(perm), 1 if dt == d0 else -1))
    return out

def cyc(*pts):
    s = set()
    for p in pts:
        for signs in itertools.product((1, -1), repeat=3):
            q = tuple(x if g > 0 else -x for x, g in zip(p, signs))
            for r in range(3): s.add(q[r:] + q[:r])
    return sorted(s, key=lambda v: tuple(map(float, v)))
def allperm(*pts):
    s = set()
    for p in pts:
        for signs in itertools.product((1, -1), repeat=3):
            q = tuple(x if g > 0 else -x for x, g in zip(p, signs))
            for r in itertools.permutations(q): s.add(r)
    return sorted(s, key=lambda v: tuple(map(float, v)))

phi = N(F(1, 2), F(1, 2)); one = N(1)
def solids():
    ph1 = phi - one                       # 1/phi
    yield "tetrahedron", "tetrahedron", [tuple(N(x) for x in v) for v in ((1,1,1),(1,-1,-1),(-1,1,-1),(-1,-1,1))]
    yield "cube", "octahedron", allperm((one, O, O))
    yield "octahedron", "cube", allperm((one, one, one))
    yield "dodecahedron", "icosahedron", cyc((O, one, phi))
    yield "rhombic dodecahedron", "cuboctahedron", allperm((one, one, O))
    yield "icosahedron", "dodecahedron", cyc((one, one, one), (O, ph1, phi))
    yield "rhombic triacontahedron", "icosidodecahedron", cyc((N(2)*phi, O, O), (one, phi, phi*phi))

if __name__ == "__main__":
    from collections import Counter
    for P, Q, V in solids():
        faces, edges = faces_edges(V); B = stretch_space(V, faces, edges)
        R = rays(B); G = symmetries(V, edges); pos = {e: k for k, e in enumerate(edges)}
        orb = {}
        for s, z in R:
            key = min(tuple(sorted(pos[tuple(sorted((g[edges[e][0]], g[edges[e][1]])))] for e in z)) for g, _ in G)
            orb.setdefault(key, []).append(z)
        print(f"{P}: {len(V)} pieces, {len(edges)} edges; dual {Q}, {len(faces)} faces; d = {len(B)}, {len(R)} extreme rays, {len(G)} symmetries, {len(orb)} kinds")
        for key, zs in sorted(orb.items(), key=lambda t: len(t[1])):
            g = groups(zs[0], edges, len(V)); print("    ", len(zs), "x", "{" + ",".join(str(len(x)) for x in g) + "}", len(g), "groups")
