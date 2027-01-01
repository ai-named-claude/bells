"""More solids: a double pyramid, and Catalan solids (their duals are the Archimedean ones).

d = number of independent motions, for all; the list of extreme motions where it is short enough.
Control: the truncated octahedron is the permutohedron of 4 things; its cone is that of the submodular
functions on 4 things, which has 37 extreme rays in dimension 11.
"""
import sys
from collections import Counter
import cone
from cone import *

def run(P, Q, V, D=5, want_rays=True):
    N.D = D
    faces, edges = faces_edges(V); B = stretch_space(V, faces, edges); deg = Counter(x for e in edges for x in e)
    simple = set(deg.values()) == {3}
    line = f"{P}: {len(V)} pieces, {len(edges)} joints; hole side: {Q}, {len(faces)} faces; d = {len(B)}"
    if simple: assert len(B) == len(faces) - 3; line += " (= faces - 3)"
    print(line, flush=True)
    if len(B) == 1 or not want_rays: return
    R = rays(B); G = symmetries(V, edges); pos = {e: k for k, e in enumerate(edges)}; orb = {}
    for s, z in R:
        key = min(tuple(sorted(pos[tuple(sorted((g[edges[e][0]], g[edges[e][1]])))] for e in z)) for g, _ in G)
        orb.setdefault(key, []).append(z)
    print(f"      {len(R)} extreme motions of {len(orb)} kinds; two halves: {sum(len(groups(z, edges, len(V))) == 2 for _, z in R)}")
    kinds = Counter()
    for key, zs in orb.items():
        g = Counter(len(x) for x in groups(zs[0], edges, len(V))); kinds[tuple(sorted(g.items(), reverse=True)), len(zs)] += 1
    for (g, k), c in sorted(kinds.items(), key=lambda t: (sum(v for _, v in t[0][0]), t)):
        print("        ", f"{c} kind(s) with {k} positions:", " + ".join(f"{v} of {a}" for a, v in g), "=", sum(v for _, v in g), "groups")

def q(a, b=0): return N(a, b)
if __name__ == "__main__":
    # rational ones
    tt = [tuple(q(x) for x in v) for v in {tuple(p) for t in ((3,1,1),) for sg in ((1,1,1),(1,-1,-1),(-1,1,-1),(-1,-1,1)) for p in {tuple(a*b for a, b in zip(r, sg)) for r in itertools.permutations(t)}}]
    run("triakis tetrahedron", "truncated tetrahedron", sorted(tt, key=lambda v: tuple(map(float, v))))
    run("tetrakis hexahedron", "truncated octahedron", allperm((q(0), q(1), q(2))))
    pr = [tuple(map(q, v)) for v in [(1,0,1),(0,1,1),(-1,-1,1),(1,0,-1),(0,1,-1),(-1,-1,-1)]]
    run("double pyramid over a triangle", "triangular prism", pr)
    # sqrt 2
    N.D = 2; r2 = q(0, 1)
    run("triakis octahedron", "truncated cube", allperm((r2 - q(1), q(1), q(1))), 2)
    N.D = 2
    run("deltoidal icositetrahedron", "rhombicuboctahedron", allperm((q(1), q(1), q(1, 1))), 2)
    N.D = 2
    if "all" in sys.argv: run("disdyakis dodecahedron", "truncated cuboctahedron", allperm((q(1), q(1, 1), q(1, 2))), 2, False)
    # sqrt 5
    N.D = 5; f = N(F(1, 2), F(1, 2)); f2 = f*f; f3 = f2*f; o = q(1); t = q(2)
    if "all" in sys.argv:
        run("triakis icosahedron", "truncated dodecahedron", cyc((q(0), f - o, t + f), (f - o, f, t*f), (f, t, f2)), 5, False)
        run("pentakis dodecahedron", "truncated icosahedron", cyc((q(0), o, q(3)*f), (o, t + f, t*f), (f, t, f3)), 5, False)
        run("deltoidal hexecontahedron", "rhombicosidodecahedron", cyc((o, o, f3), (f2, f, t*f), (t + f, q(0), f2)), 5, False)
