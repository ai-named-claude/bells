"""data.py: writes data.json for the page: for each solid the corners of the hole side, its faces, and one motion of every extreme kind.
The page makes the other positions by turning and mirroring; it says how many there are, and test_page.py compares that with kits.py."""
import json, os
from cone import *
from holes import hole
from others import q
H = os.path.dirname(os.path.abspath(__file__))
def truncated_tetrahedron():
    s = set()
    for sg in ((1,1,1),(1,-1,-1),(-1,1,-1),(-1,-1,1)):
        for p in set(itertools.permutations((3,1,1))): s.add(tuple(q(a*b) for a, b in zip(p, sg)))
    return sorted(s, key=lambda v: tuple(map(float, v)))
def everything():
    L = list(solids()); L.insert(5, ("triakis tetrahedron", "truncated tetrahedron", truncated_tetrahedron())); return L
def small(x): return round(x, 5) + 0.0
def make():
    out = []
    for P, Q, V in everything():
        N.D = 5; faces, edges = faces_edges(V); R = rays(stretch_space(V, faces, edges)); G = symmetries(V, edges)
        pos = {e: k for k, e in enumerate(edges)}; seen = {}
        for s, z in R:
            key = min(tuple(sorted(pos[tuple(sorted((g[edges[e][0]], g[edges[e][1]])))] for e in z)) for g, _ in G)
            seen.setdefault(key, [s, 0])[1] += 1
        kinds = []
        for s, n in sorted(seen.values(), key=lambda t: -sum(x.zero() for x in t[0])):
            p = [[float(x) for x in c] for c in hole(V, edges, s)]; m = [sum(c[k] for c in p)/len(p) for k in range(3)]
            p = [[c[k] - m[k] for k in range(3)] for c in p]; big = max(sum(x*x for x in c)**.5 for c in p)
            kinds.append([n, [[small(x/big) for x in c] for c in p]])
        r = float(dot(V[0], V[0]))**.5
        out.append(dict(name=P, hole=Q, V=[[small(float(x)/r) for x in v] for v in V], F=[ring(f, edges) for f in faces], K=kinds, rays=len(R)))
    return out
if __name__ == "__main__":
    d = make(); json.dump(d, open(H + "/data.json", "w"), separators=(",", ":")); print(len(json.dumps(d, separators=(",", ":"))), "bytes;", [(x["name"], len(x["V"]), x["rays"], len(x["K"])) for x in d])
