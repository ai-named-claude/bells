"""All ways to glue the pieces together so that the puzzle still comes apart (= all faces of the cone).

python3 kits.py [name of the solid]      default: icosahedron (the Dodecahedron Assembly Kit)
"""
import sys
from collections import Counter, defaultdict
from cone import solids, faces_edges, stretch_space, rays, groups, symmetries, rank

def closed_sets(R):
    """all intersections of zero sets of extreme rays (as bit masks)"""
    base = sorted({sum(1 << e for e in z) for _, z in R}); seen = set(base); todo = list(base)
    while todo:
        x = todo.pop()
        for b in base:
            y = x & b
            if y not in seen: seen.add(y); todo.append(y)
    return seen

def study(V, faces, edges):
    B = stretch_space(V, faces, edges); R = rays(B); G = symmetries(V, edges)
    d, m = len(B), len(edges); pos = {e: k for k, e in enumerate(edges)}
    ineq = [[B[k][e] for k in range(d)] for e in range(m)]
    eperm = [([pos[tuple(sorted((g[a], g[b])))] for a, b in edges], det) for g, det in G]
    sets = closed_sets(R)
    bits = lambda x: [e for e in range(m) if x >> e & 1]
    todo = set(sets); classes = []
    while todo:
        x = min(todo); b = bits(x)
        full = {sum(1 << p[e] for e in b) for p, _ in eperm}
        rot = {sum(1 << p[e] for e in b) for p, det in eperm if det > 0}
        assert full <= sets
        todo -= full
        dim = d - rank([ineq[e] for e in b])
        classes.append(dict(set=b, size=len(full), dim=dim, two_hands=len(rot) < len(full),
                            groups=groups(b, edges, len(V))))
    return R, classes, sets, G

if __name__ == "__main__":
    want = sys.argv[1] if len(sys.argv) > 1 else "icosahedron"
    P, Q, V = next(t for t in solids() if t[0] == want)
    faces, edges = faces_edges(V); R, classes, sets, G = study(V, faces, edges)
    f = Counter()
    for c in classes: f[c["dim"]] += c["size"]
    print(f"{P}, {len(V)} pieces: {len(R)} extreme motions; faces of the cone by dimension:", [f[k] for k in sorted(f)], "together", sum(f.values()))
    print("different up to rotation and reflection:", len(classes), " up to rotation only:", sum(1 + c["two_hands"] for c in classes))
    print("sizes of glued groups that occur:", sorted({len(g) for c in classes for g in c["groups"]}))
    tab = defaultdict(list)
    for c in classes: tab[tuple(sorted(Counter(len(g) for g in c["groups"]).items(), reverse=True))].append(c)
    for key, cs in sorted(tab.items(), key=lambda t: (dict(t[0]).get(1, 0), t[0])):
        n = sum(k*v for k, v in key); assert n == len(V)
        print("  ", " + ".join(f"{v} of {k}" for k, v in key), "| pieces", sum(v for _, v in key), "| ways", len(cs), "(with mirror images apart", str(sum(1+c["two_hands"] for c in cs)) + ")", "| dims", sorted(c["dim"] for c in cs) if len(cs) < 12 else "..")
