"""The shapes of the hole in the middle: one line for each kind of extreme motion."""
import sys
from collections import Counter
from cone import *

def hole(V, edges, s):
    """corner positions p_i of the hole, from the stretches s (p_0 = 0)"""
    nb = {}
    for k, (a, b) in enumerate(edges): nb.setdefault(a, []).append((b, k)); nb.setdefault(b, []).append((a, k))
    p = {0: (O, O, O)}; todo = [0]
    while todo:
        a = todo.pop()
        for b, k in nb[a]:
            q = tuple(x + s[k]*(y - z) for x, y, z in zip(p[a], V[b], V[a]))
            if b in p: assert p[b] == q
            else: p[b] = q; todo.append(b)
    return [p[i] for i in range(len(V))]

def shape(P):
    pts = sorted(set(P), key=lambda t: tuple(map(float, t)))
    if len(pts) == 2: return pts, None, None
    f, e = faces_edges(pts); return pts, f, e

if __name__ == "__main__":
    for name, Q, V in solids():
        faces, edges = faces_edges(V); R = rays(stretch_space(V, faces, edges)); G = symmetries(V, edges)
        pos = {e: k for k, e in enumerate(edges)}; seen = {}
        for s, z in R:
            key = min(tuple(sorted(pos[tuple(sorted((g[edges[e][0]], g[edges[e][1]])))] for e in z)) for g, _ in G)
            seen.setdefault(key, [s, z, 0])[2] += 1
        print(name)
        for s, z, n in seen.values():
            P = hole(V, edges, s); pts, f, e = shape(P)
            g = Counter(len(x) for x in groups(z, edges, len(V)))
            st = Counter(round(float(x)/max(float(y) for y in s), 4) for x in s)
            if f is None: print("   ", n, "x", dict(g), "hole: a segment"); continue
            print("   ", n, "x", dict(g), "hole:", len(pts), "corners,", len(e), "edges,", len(f), "faces", dict(Counter(map(len, f))), "edge lengths", sorted(st.items()))
