"""Where the crossings go: the patches flat, the weavings on a sphere. Writes shapes.json. Needs numpy. python3 layout.py"""
import json, cmath, math, sys
import numpy as np
from patches import step, turns, faces_of, strands, ROUND
from classes import check
P = json.load(open('patches.json')); W6 = cmath.exp(1j * math.pi / 3)
def regular(m, sense):
    """the matrix that takes m points to the nearest regular m-gon walked with the given sense"""
    w = np.exp(sense * 2j * math.pi * np.arange(m) / m); return (np.ones((m, m)) + np.outer(w, w.conj())) / m
def corner(n, k): return cmath.exp(2j * math.pi * (k / n + (1 / 4 if n == 3 else 1 / 6)))
def flat(mate, n, side=0.35, spring=0.0):
    """least squares: every face as regular as it can be. Half edges are read clockwise and corners counterclockwise:
    then a thread goes first into the face on its right, as in the paper"""
    V = len(mate) // 4; c = [corner(n, k) for k in range(n)]
    mid = [(c[k] + c[(k + 1) % n]) / 2 for k in range(n)]; rows, right = [], []
    for f in faces_of(mate):
        v = [h // 4 for h in f]; R = np.eye(len(v)) - regular(len(v), 1)
        for r in R: row = np.zeros(V, complex); row[v] += r; rows.append(row); right.append(0)
    hexa = [W6 ** j for j in range(6)]                # the hexagons cut by the sides: vertex 0 in the corner, the side through the middle of 2-3
    for k in range(n):
        # inside is on the left of the way from corner k to k + 1
        for a, b, who in ((c[k], mid[k], {1: 3 * k, 2: 3 * k + 1}), (c[(k + 1) % n], mid[k], {3: 3 * k + 1, 4: 3 * k + 2, 5: 3 * ((k + 1) % n)})):
            best = None
            for s in (1, -1):
                h = [x if s > 0 else x.conjugate() for x in hexa]; q = (b - a) / ((h[2] + h[3]) / 2 - h[0]); at = {j: a + q * (h[j] - h[0]) for j in who}
                d = sum(abs(x) for x in at.values())
                if best is None or d < best[0]: best = (d, at)   # the one that lies inside
            for j, v in who.items(): row = np.zeros(V, complex); row[v] = side; rows.append(row); right.append(side * best[1][j])
    if spring:
        for h, g in enumerate(mate):
            if g > h: row = np.zeros(V, complex); row[h // 4] = spring; row[g // 4] = -spring; rows.append(row); right.append(0)
            if g < 0: row = np.zeros(V, complex); row[h // 4] = spring; rows.append(row); right.append(spring * (c if h // 4 % 3 == 0 else mid)[h // 12])
    z, *_ = np.linalg.lstsq(np.array(rows), np.array(right), rcond=None); return z, c, mid
def wachspress(q, c):
    n = len(c); x = lambda a, b: (a.conjugate() * b).imag
    w = [x(c[k] - c[k - 1], c[(k + 1) % n] - c[k]) / (x(c[k] - c[k - 1], q - c[k - 1]) * x(c[(k + 1) % n] - c[k], q - c[k])) for k in range(n)]
    return np.array(w) / sum(w)
def closed_faces(mate):
    seen = [0] * len(mate); out = []
    for h in range(len(mate)):
        if seen[h]: continue
        f, g = [], h
        while not seen[g]: seen[g] = 1; f.append(g); k = mate[g]; g = k // 4 * 4 + (k + 1) % 4
        out.append(f)
    return out
def sphere(mate, pos, patch, rounds):
    """one step, with places: the patch is laid into the face, then all faces are made as regular as they get"""
    new = step(mate, patch); pts = [np.array(p) for p in pos]; shapes = {n: flat(patch[n], n) for n in patch}
    for f in closed_faces(mate):                     # the same order as in step
        z, c, _ = shapes[len(f)]; C = np.array([pos[e // 4] for e in f])
        for q in z: w = wachspress(q, c); pts.append(w @ C)
    X = np.array(pts); X /= np.linalg.norm(X, axis=1)[:, None]; F = closed_faces(new); by = {}
    for f in F: by.setdefault(len(f), []).append([h // 4 for h in f])
    for r in range(rounds):
        S = np.zeros_like(X); n = np.zeros(len(X))
        for m, fs in by.items():
            I = np.array(fs); Y = X[I]; M = Y.mean(1); N = M / np.linalg.norm(M, axis=1)[:, None]
            a = Y[:, 0] - M; a -= (a * N).sum(1)[:, None] * N; a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(N, a)
            z = ((Y - M[:, None]) * a[:, None]).sum(2) + 1j * ((Y - M[:, None]) * b[:, None]).sum(2)
            best = z @ regular(m, 1).T; other = z @ regular(m, -1).T
            if r == 0: print('   faces with', m, 'sides: walked counterclockwise', int((abs(best - z).sum(1) < abs(other - z).sum(1)).sum()), 'of', len(fs))
            T = M[:, None] + best.real[..., None] * a[:, None] + best.imag[..., None] * b[:, None]
            np.add.at(S, I, T); np.add.at(n, I, 1)
        Z = S / n[:, None]; Z /= np.linalg.norm(Z, axis=1)[:, None]; move = abs(Z - X).max(); X = Z
    # test: the turn round every crossing must be clockwise seen from outside
    bad = 0; E = []
    for v in range(len(X)):
        d = [X[new[4 * v + i] // 4] - X[v] for i in range(4)]; E += [np.linalg.norm(x) for x in d]
        bad += any(np.dot(np.cross(d[i], d[(i + 1) % 4]), X[v]) >= 0 for i in range(4))
    print('   ', len(X), 'crossings, last move %.4f, edges %.3f to %.3f, crossings with a wrong turn %d' % (move, min(E), max(E), bad)); return new, X
if __name__ == '__main__':
    out = {'patches': {}, 'balls': {}}
    for name, mate in P.items():
        n = 3 if name == 'triangle' else 6; z, c, mid = flat(mate, n)
        e = [abs(z[h // 4] - z[g // 4]) for h, g in enumerate(mate) if g >= 0]; print(name, 'edges %.3f to %.3f' % (min(e), max(e)))
        out['patches'][name] = {'n': n, 'mate': mate, 'at': [[round(x.real, 4), round(x.imag, 4)] for x in z]}
    # the octahedron: half edges were listed counterclockwise, so look at it in the mirror
    O = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], float) * [1, 1, -1]
    one, X1 = sphere(ROUND, O, {3: P['triangle']}, 400)
    out['balls']['first'] = (one, X1); out['balls']['round'] = (ROUND, O)
    for name in ('three', 'burkholder'): out['balls']['second-' + name] = sphere(one, X1, {3: P['triangle'], 6: P[name]}, 300)
    out['balls'] = {k: {'mate': list(map(int, m)), 'at': np.round(X, 4).tolist()} for k, (m, X) in out['balls'].items()}
    json.dump(out, open('shapes.json', 'w'))
