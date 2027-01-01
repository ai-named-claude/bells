"""collide_more.py [N]: a second attempt to make pieces and rods collide, written by another reader (an instance of Claude) without sharing code with collide.py.

The hole side is Q = A + B, the Minkowski sum of two random convex solids, where A may be flat or only a line: so there are faces with many sides, pieces that share a tip, and seams that stay shut.
The motion is the A-part of every corner of Q. Checked: pieces (as cones without an end), rods kept inside the cone of the one piece they enter, rods in the slits against all other rods (as thick as their wall),
and, to see that the condition is needed, rods continued past that cone. Control: the motion A - 0.6 B, which breaks the rule at many seams.   python3, no libraries
By Claude, an AI. CC0.
"""
import random, itertools, sys
from math import sqrt
dot = lambda a, b: a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
add = lambda a, b, s=1.0: (a[0]+s*b[0], a[1]+s*b[1], a[2]+s*b[2])
mul = lambda a, s: (a[0]*s, a[1]*s, a[2]*s)
def cross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def rp(rnd): 
    g = [rnd.gauss(0,1) for _ in range(3)]; l = sqrt(dot(g,g)); return (g[0]/l, g[1]/l*1.2, g[2]/l*.8)
def build(rnd, ka, kb):
    A = [rp(rnd) for _ in range(ka)]; B = [mul(rp(rnd), .9) for _ in range(kb)]
    S = [(add(a, b), i, j) for i, a in enumerate(A) for j, b in enumerate(B)]
    wts = [rnd.random()+.2 for _ in S]; tot = sum(wts); c = (0,0,0)
    for (x,_,_), w in zip(S, wts): c = add(c, x, w/tot)
    S = [(add(x, c, -1), i, j) for x, i, j in S]
    planes = {}
    for t in itertools.combinations(range(len(S)), 3):
        x0, x1, x2 = (S[k][0] for k in t); m = cross(add(x1,x0,-1), add(x2,x0,-1))
        if dot(m,m) < 1e-10: continue
        h = dot(m, x0)
        if abs(h) < 1e-9: continue
        v = mul(m, 1/h)
        if all(dot(v, x) <= 1+1e-9 for x,_,_ in S): planes[tuple(round(y, 6) for y in v)] = v
    Vf = list(planes.values())               # corners of P
    on = [[f for f, v in enumerate(Vf) if abs(dot(v, x)-1) < 1e-7] for x,_,_ in S]
    idx = [k for k in range(len(S)) if len(on[k]) >= 3]
    N = [S[k][0] for k in idx]; pa = [A[S[k][1]] for k in idx]; pb = [B[S[k][2]] for k in idx]; inc = [set(on[k]) for k in idx]
    E = [(i, j, sorted(inc[i] & inc[j])) for i in range(len(N)) for j in range(i+1, len(N)) if len(inc[i] & inc[j]) >= 2]
    nf, ne, nv = len(Vf), len(E), len(N)
    assert nv - ne + nf == 2, (nv, ne, nf)
    for i, j, c in E: assert len(c) == 2
    return N, Vf, E, pa, pb, inc
def run(seed, many, spoil):
    rnd = random.Random(seed); tot = dict(solids=0, nonsimple=0, piece=0, piecebad=0, rod=0, rodbad=0, far=0, farbad=0, rr=0, rrbad=0, deg=0, shut=0, seams=0)
    for _ in range(many):
        ka = rnd.choice((2, 3, 4, 5, 6)); kb = rnd.choice((3, 4, 5, 6))
        try: N, Vf, E, pa, pb, inc = build(rnd, ka, kb)
        except AssertionError: continue
        n = len(N); tot['solids'] += 1; tot['nonsimple'] += any(len(c) > 3 for c in inc)
        mix = rnd.choice((0, 0, .3))
        if spoil: P0 = [add(a, b, -.6) for a, b in zip(pa, pb)]
        else: P0 = [add(a, x, mix) for a, x in zip(pa, N)]
        T = 10**rnd.uniform(-1.5, 1.2); p = [mul(x, T) for x in P0]
        sv = {}
        for i, j, _ in E:
            d = add(p[j], p[i], -1); e = add(N[j], N[i], -1); cr = cross(d, e)
            assert dot(cr, cr) < 1e-12*max(1, dot(d,d))*dot(e,e) + 1e-12
            sv[i, j] = sv[j, i] = dot(d, e)/dot(e, e); tot['seams'] += 1; tot['shut'] += abs(sv[i, j]) < 1e-9
            if not spoil: assert sv[i, j] > -1e-9
        tot['deg'] += len({tuple(round(y, 7) for y in x) for x in p}) < n
        def incone(y, k, eps=1e-7):          # strictly inside the infinite cone of piece k
            a = dot(N[k], y); return all(a > dot(m, y) + eps for i, m in enumerate(N) if i != k)
        for _ in range(60*n//4):             # points of pieces, also outside the solid
            u = rp(rnd); i = max(range(n), key=lambda k: dot(N[k], u)); u = mul(u, rnd.random()**.33*1.5/dot(N[i], u))
            y = add(u, p[i]); tot['piece'] += 1; tot['piecebad'] += any(incone(add(y, p[l], -1), l) for l in range(n) if l != i)
        def reach(w, a, b):                  # how far the rod from a stays in the cone of b
            e = add(N[b], N[a], -1); L = 1e9
            for k, m in enumerate(N):
                if k != b and k != a:
                    r = dot(add(m, N[b], -1), e)
                    if r > 1e-12: L = min(L, dot(add(N[b], m, -1), w)/r)
            return e, L
        def wallpoint(c): 
            al, be = rnd.uniform(.03, .6), rnd.uniform(.03, .6); return add(mul(Vf[c[0]], al), Vf[c[1]], be)
        rods = []
        for i, j, c in E:
            for a, b in ((i, j), (j, i)):
                for _ in range(6):
                    w = wallpoint(c); e, L = reach(w, a, b); L = min(L, 30.0)
                    r = rnd.random()*L; y = add(add(w, e, r), p[a]); tot['rod'] += 1
                    bad = any(incone(add(y, p[l], -1), l) for l in range(n) if l != b and l != a)
                    if r < sv[a, b] - 1e-7: bad = bad or incone(add(y, p[b], -1), b) or incone(add(y, p[a], -1), a); rods.append((a, b, y))
                    tot['rodbad'] += bad
                    if L < 29:               # the same rod continued past the cone of b (into a third piece's cone)
                        r = L*(1 + rnd.random()); y = add(add(w, e, r), p[a]); tot['far'] += 1
                        tot['farbad'] += any(incone(add(y, p[l], -1), l) for l in range(n) if l != b and l != a)
        for a, b, y in rods:                 # slit points against every other full-wall rod
            for i, j, c in E:
                for k, l in ((i, j), (j, i)):
                    if {k, l} == {a, b}: continue
                    e = add(N[l], N[k], -1); z = add(y, p[k], -1); r = dot(z, e)/dot(e, e)
                    if r <= 1e-7: continue
                    w = add(z, e, -r); m = dot(N[k], w)
                    if not all(m > dot(q, w) + 1e-7 for t, q in enumerate(N) if t != k and t != l): continue
                    _, L = reach(w, k, l); tot['rr'] += 1
                    if r < L - 1e-7: tot['rrbad'] += 1
    return tot
if __name__ == "__main__":
    many = int(sys.argv[1]) if len(sys.argv) > 1 else 120
    for seed, spoil in ((11, False), (12, True)):
        k = run(seed, many, spoil)
        print("rule broken (control):" if spoil else "motions by the rule:", f"{k['solids']} solids, {k['nonsimple']} with corners of the hole side where more than three edges meet, {k['deg']} with pieces that share a tip, {k['shut']} of {k['seams']} seams shut;",
              f"{k['piece']} points of pieces, {k['piecebad']} inside another; {k['rod']} points of rods, {k['rodbad']} where they must not be; {k['rr']} times a rod in a slit near another rod, {k['rrbad']} meet; {k['far']} points of rods too long for their neighbour, {k['farbad']} inside a third piece")
