"""stage1.py KINDS TABLES OUTDIR : all patterns of NUMBERS on the 30 cubes without bell 7, when every one of these cubes carries the colour pattern 1611 (the one of kinds 1 to 4).
KINDS: its first line, kind 1, has bell 5 in the special part; 5 and 7 (and 1 and 2) are exchanged. It is used only to read the pattern off a cube; every one of the 30 cubes must give the same pattern.
Every table X without 7 has a 4x4 matrix of numbers; allowed: the 138 matrices of ALLFAM. For each cube: the numbers at its corners must be those of one of the 72 colourings. Depth first, no other assumption.
Then: classes under the 720 maps that keep bell 7 (odd ones with reading backwards), and one family file per class for numfield.cpp."""
import collections, itertools, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '..')]
SETF, ALLF, OUT = sys.argv[1:4]; sys.argv = ['x']
from double import plain, bob, ev, S, RL
from tables import where
from field_sym import rings
par = lambda t: sum(t[i] > t[j] for i in range(len(t)) for j in range(i + 1, len(t))) % 2
cube = lambda s: (frozenset(s[3:]), par(s[3:]))
allm = {}
for l in open(ALLF):
    X, *m = l.split(); allm[X] = m
W30 = sorted({cube(s) for s in S if '7' not in s[3:]}, key=lambda c: (sorted(c[0]), c[1])); assert len(W30) == 30
A = {s.translate(str.maketrans('5712', '7521')) for s in open(SETF).readline().split()}
# the pattern, as words on abstract corners 0..3
def word(c, sel):
    b = sorted(c[0]); e = {(b.index(s[4]), b.index(s[3])): s[1] for s in sel if cube(s) == c}; assert len(e) == 12; return e
def images(e):
    out = set()
    for p in itertools.permutations(range(4)):
        for sw in (0, 1):
            f = {((p[j], p[i]) if sw else (p[i], p[j])): c for (i, j), c in e.items()}; cs = sorted(set(e.values()))
            for q in itertools.permutations(range(3)): out.add(tuple(q[cs.index(f[k])] for k in sorted(f)))
    return out
P = [frozenset(images(word(c, A))) for c in W30]; assert len(set(P)) == 1; P = sorted(P[0]); print('colourings of one cube with the pattern:', len(P)); keys = sorted((i, j) for i in range(4) for j in range(4) if i != j)
ro = {s: r for r, (o, i) in enumerate(rings) for s in o}; ri = {s: r for r, (o, i) in enumerate(rings) for s in i}
start = {(cube(s), s[4], s[3], s[1]): s for s in S}
allowed = []; rr = []
for c in W30:
    b = sorted(c[0]); col = [x for x in '1234567' if x not in c[0]]; st = [[start[c, b[i], b[j], x] for x in col] for i, j in keys]
    R = sorted({ro[s] for t in st for s in t} | {ri[s] for t in st for s in t}); assert len(R) == 24; pos = {r: k for k, r in enumerate(R)}; V = set()
    for w in P:
        v = [0] * 24
        for t, x in zip(st, w): v[pos[ro[t[x]]]] += 1; v[pos[ri[t[x]]]] += 1
        V.add(tuple(v))
    allowed.append(V); rr.append(R)
print('different vectors of numbers per cube:', {len(v) for v in allowed})
# numbers by joints: domain per joint from the cubes; tables tie 12 joints together
tabs = collections.defaultdict(dict)
for r, (X, u, v) in enumerate(where): tabs[X][(u, v)] = r
T7 = [X for X in tabs if '7' not in X]; assert len(T7) == 40
def mats(X):
    Y = X if X in allm else next(X[k:] + X[:k] for k in range(3) if X[k:] + X[:k] in allm); four = [b for b in '1234567' if b not in X]; return [[tabs[X][(u, v)] for u in four for v in four if u != v], [tuple(map(int, m)) for m in allm[Y]]]
cons = [(rr[k], sorted(allowed[k])) for k in range(30)] + [tuple(mats(X)) for X in T7]
sols = []; nodes = 0
def prune(dom, val):
    ch = True
    while ch:
        ch = False
        for k, (R, V) in enumerate(cons):
            d = dom[k]; e = [v for v in d if all(val.get(r, x) == x for r, x in zip(R, v))]
            if not e: return False
            if len(e) < len(d): dom[k] = e
            for i, r in enumerate(R):
                if r not in val and len({v[i] for v in e}) == 1: val[r] = e[0][i]; ch = True
    return True
def go(dom, val):
    global nodes; nodes += 1
    if not prune(dom, val): return
    k = min((k for k in range(len(cons)) if len(dom[k]) > 1), key=lambda k: len(dom[k]), default=None)
    if k is None: sols.append(tuple(sorted(val.items()))); return
    for v in dom[k]: d2 = list(dom); d2[k] = [v]; go(d2, dict(val))
go([list(V) for R, V in cons], {}); open(os.path.join(OUT, 'stage1.txt'), 'w').write(repr(sols)); print('patterns of numbers on the 30 cubes:', len(sols), 'nodes', nodes)
# the 720 maps: relabelling that keeps 7; odd ones with reading backwards
G = []
from field_sym import maps
keep = []; used = [r for r, _ in sols[0]]; us = set(used); assert all([r for r, _ in s] == used for s in sols)
for g, z, sm, m in maps():
    if g[6] == '7': assert {m[r] for r in us} == us; keep.append(m)
print('maps that keep bell 7:', len(keep)); left = {tuple(v for _, v in s) for s in sols}; classes = []; p2 = {r: i for i, r in enumerate(used)}
while left:
    a = min(left); im = set()
    for m in keep:
        b = [0] * len(used)
        for r, x in zip(used, a): b[p2[m[r]]] = x
        im.add(tuple(b))
    assert im <= left; left -= im; classes.append((a, len(im)))
print('classes:', [n for _, n in classes])
for k, (a, n) in enumerate(classes):
    val = dict(zip(used, a)); f = open(os.path.join(OUT, 'st_%d.fam' % k), 'w')
    for X in allm:
        Y = X if X in tabs else next(X[i:] + X[:i] for i in range(3) if X[i:] + X[:i] in tabs); four = [b for b in '1234567' if b not in X]; R = [tabs[Y][(u, v)] for u in four for v in four if u != v]
        m = [w for w in allm[X] if all(val.get(r, int(x)) == int(x) for r, x in zip(R, w))]; assert m; f.write(X + ' ' + ' '.join(m) + '\n')
    f.close(); once = collections.Counter(a); print('class', k, 'images', n, 'numbers', dict(once))
