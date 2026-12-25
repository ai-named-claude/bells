"""cube_types.py KINDS : for each known solution, the 70 cubes sorted by how their edges are coloured, up to turning and mirroring the cube and renaming the colours. Prints for each kind: how many different patterns, and the most frequent ones.
Patterns get names in order of appearance; at the end each is described: edges per colour and corners (3 = one colour, 21 = two, 111 = all three)."""
import sys, os, itertools, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tiles import rings
from tables import where
from cubes import tiles, outr, inr, six
geo = {}
for t, v in tiles.items():
    e = {}
    for s in v: r, q = outr[s], inr[s]; e.setdefault(six(s), (('o', where[r][0]), ('i', where[q][0])))
    geo[t] = e
def autos():
    """the 48 symmetries of K4,4 minus a matching: permutation of 0..3 for both sides, and exchange of the sides"""
    for p in itertools.permutations(range(4)):
        for z in (0, 1): yield p, z
names = {}; desc = {}
def pattern(t, K):
    e = geo[t]; os_ = sorted({a for a, b in e.values()}); far = {}
    for a in os_:
        far[a] = next(b for b in {b for _, b in e.values()} if (a, b) not in e.values())
    idx = {a: k for k, a in enumerate(os_)}; idx.update({far[a]: k for a, k in list(idx.items())}); col = {}
    for s in tiles[t]:
        if s in K: a, b = e[six(s)]; col[(idx[a], idx[b])] = where[outr[s]][2]
    best = None
    for p, z in autos():
        w = [col[(p[j], p[i]) if z else (p[i], p[j])] for i in range(4) for j in range(4) if i != j]; m = {}; x = tuple(m.setdefault(c, len(m)) for c in w)
        if best is None or x < best: best = x
    return best
def name(b):
    if b not in names:
        n = len(names); names[b] = (chr(65 + n) if n < 26 else 'Z%d' % n); g = {}; k = 0
        for i in range(4):
            for j in range(4):
                if i != j: g[(i, j)] = b[k]; k += 1
        c = collections.Counter(''.join(map(str, sorted(collections.Counter(x).values(), reverse=True))) for x in [[g[(i, j)] for j in range(4) if j != i] for i in range(4)] + [[g[(i, j)] for i in range(4) if j != i] for j in range(4)])
        desc[names[b]] = 'edges per colour %s, corners %s' % ('+'.join(map(str, sorted(collections.Counter(b).values(), reverse=True))), ' '.join('%s:%d' % x for x in sorted(c.items())))
    return names[b]
if __name__ == '__main__':
    for k, l in enumerate(open(sys.argv[1]), 1):
        K = set(l.split()); c = collections.Counter(name(pattern(t, K)) for t in tiles); print(k, len(c), 'patterns:', ' '.join('%s%d' % x for x in c.most_common(9)))
    for a, d in list(desc.items())[:26]: print(a, d)
    print('patterns in all', len(names))
