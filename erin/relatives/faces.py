"""faces.py : the five-bell relatives of Erin (erin/small.py) as walks on an icosahedron. Even rows on five bells = its 60 rotations; six = face (start = face and one of its corners).
For both ways to match rows and rotations: how far (steps from face to neighbouring face) a plain and a bob go. Also Hamilton's Icosian game, where both calls go to a neighbour."""
import itertools, sys
EV = [p for p in itertools.permutations(range(5)) if not sum(p[i] > p[j] for i in range(5) for j in range(i + 1, 5)) % 2]; mul = lambda r, p: tuple(r[i] for i in p)
def inv(p):
    q = [0] * 5
    for i, v in enumerate(p): q[v] = i
    return tuple(q)
T = (1, 2, 0, 3, 4); face = lambda r: frozenset((r, mul(r, T), mul(r, mul(T, T)))); FACES = sorted({face(r) for r in EV}, key=sorted)
# neighbours: a move H of order 2 that leads to three different faces from the three starts, so that the faces form the graph of the dodecahedron
def graph(H): return {f: {face(mul(r, H)) for r in f} for f in FACES}
def dist(G, a):
    d = {a: 0}; todo = [a]
    for x in todo:
        for y in G[x]:
            if y not in d: d[y] = d[x] + 1; todo.append(y)
    return d
def girth5(G):                                                                        # each edge in exactly two pentagons, no shorter cycles: the dodecahedron
    d = dist(G, FACES[0]); return len(d) == 20 and sorted(d.values()) == [0] + [1] * 3 + [2] * 6 + [3] * 6 + [4] * 3 + [5]
GOOD = [H for H in EV if mul(H, H) == tuple(range(5)) and H != tuple(range(5)) and all(len(v) == 3 for v in graph(H).values()) and girth5(graph(H))]
GR = {}
for H in GOOD: GR.setdefault(tuple(tuple(sorted(FACES.index(y) for y in graph(H)[f])) for f in FACES), []).append(H)
if __name__ == '__main__':
    print('ways to see the faces as an icosahedron:', len(GR), [len(v) for v in GR.values()])
    D = [dist({f: {FACES[j] for j in g[i]} for i, f in enumerate(FACES)}, face(tuple(range(5)))) for g in GR]
    for l in open(sys.argv[1]):
        d, P = [tuple(int(c) - 1 for c in w) for w in l.split()[:2]]; B = mul(inv(d), P)
        print(l.split('|')[0], '| steps plain/bob', ' or '.join(f"{x[face(P)]}/{x[face(B)]}" for x in D), '|', '|'.join(l.strip().split('|')[1:]))
