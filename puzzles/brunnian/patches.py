"""The patches, named, and the step from one weaving to the next. python3 patches.py : the end-to-end test.
Files: patches.json, made by `python3 patches.py make FILE3 FILE6 FILE18` from the 'mates' lines of fill.cpp."""
import sys, json
from collections import Counter
from classes import check
PICK = 0
def faces_of(mate):
    """(whole faces, walks) of a patch: lists of half edges; each walk g -> next edge after mate[g]"""
    seen, whole = set(), []
    H = len(mate)
    for e in range(H):                               # first the walks that start at an end
        if mate[e] == -1:
            g = e
            while True:
                g = g // 4 * 4 + (g + 1) % 4
                if mate[g] == -1: break
                seen.add(g); g = mate[g]
    for h in range(H):
        if h in seen or mate[h] == -1: continue
        g, f = h, []
        while g not in seen: seen.add(g); f.append(g); k = mate[g]; g = k // 4 * 4 + (k + 1) % 4
        whole.append(f)
    return whole
def turns(mate, n):
    """the turned copies: start the ring at corner k and read everything off again"""
    def read(k):
        num, order, first = {}, [], []
        def new(v, f): num[v] = len(order); order.append(v); first.append(f)
        for j in range(3 * n): new((3 * k + j) % (3 * n), 0)
        out = []
        for v in order:
            for i in range(4):
                g = mate[4 * v + (first[num[v]] + i) % 4]
                if g < 0: out.append(-1); continue
                u, e = divmod(g, 4)
                if u not in num: new(u, e)
                out.append(4 * num[u] + (e - first[num[u]]) % 4)
        return tuple(out)
    return [read(k) for k in range(n)]
def strands(mate, n):
    out = []
    for k in range(n):
        h, c = 12 * k + 3, 0
        while True:
            h ^= 2; c += 1
            if mate[h] < 0: break
            h = mate[h]
        out.append(c)
    return out
def even_over(mate):
    """renumber the half edges so that every edge joins an even one (over) to an odd one (under)"""
    n = len(mate) // 4; r = [None] * n; r[0] = 0; todo = [0]
    while todo:
        v = todo.pop()
        for i in range(4):
            u, k = divmod(mate[4 * v + i], 4); t = (i + r[v] + k + 1) % 2
            if r[u] is None: r[u] = t; todo.append(u)
            assert r[u] == t, 'cannot alternate'
    f = [4 * (h // 4) + (h + r[h // 4]) % 4 for h in range(4 * n)]; out = [0] * (4 * n)
    for h in range(4 * n): out[f[h]] = f[mate[h]]
    return out
def step(mate, patch):
    """replace every n-gon of a closed weaving by patch[n]; all old crossings stay"""
    H = len(mate); new = [None] * H; where = {}; seen = [0] * H; mid = {}
    def join(a, b): assert new[a] is None and new[b] is None; new[a] = b; new[b] = a
    for h in range(H):
        if seen[h]: continue
        f, g = [], h
        while not seen[g]: seen[g] = 1; f.append(g); k = mate[g]; g = k // 4 * 4 + (k + 1) % 4
        p = patch[len(f)]; at = len(new); new += [None if x < 0 else x + at for x in p]
        for j, e in enumerate(f):
            a = e // 4 * 4 + (e - 1) % 4             # we came into corner j by a and leave by e
            join(at + 12 * j + 3, a); mid[e] = at + 4 * (3 * j + 1) + 3
    for e, m in mid.items():
        if new[m] is None: join(m, mid[mate[e]])
    return even_over(new)
NB = [[2, 4, 3, 5], [2, 5, 3, 4], [4, 0, 5, 1], [4, 1, 5, 0], [0, 2, 1, 3], [0, 3, 1, 2]]
ROUND = even_over([4 * NB[v][i] + NB[NB[v][i]].index(v) for v in range(6) for i in range(4)])
if __name__ == '__main__':
    if sys.argv[1:2] == ['make']:
        L = [[list(map(int, l.split()[1:])) for l in open(f) if l.startswith('  mates')] for f in sys.argv[2:5]]
        assert len(L[0]) == 1 and len(L[1]) == 8 and len(L[2]) == 1988
        out = {'triangle': L[0][0]}
        sym = lambda m, n: Counter(turns(m, n))[turns(m, n)[0]]
        by = {}
        for m in L[1]: by.setdefault(min(turns(m, 6)), m)
        assert len(by) == 2
        for m in by.values(): out['three' if sym(m, 6) == 3 else 'plain'] = list(min(turns(m, 6)))
        even = [m for m in L[2] if strands(m, 6) == [12] * 6]; print(len(even), 'with 12 crossings on every strand, symmetries', [sym(m, 6) for m in even])
        for m in even:                               # Figure 3.6: a whole hexagon in the middle, each of its corners is a corner of another whole hexagon
            hexa = [{h // 4 for h in f} for f in faces_of(m) if len(f) == 6]
            if any(all(len(a & b) == 1 for b in hexa if b is not a) and len(hexa) == 7 for a in hexa): print('   seven hexagons as in Figure 3.6, symmetry', sym(m, 6)); out.setdefault('burkholder', []).append(m)
        print('   the same up to turning:', len({min(turns(m, 6)) for m in out['burkholder']}), ' whole faces', [sorted(Counter(map(len, faces_of(m))).items()) for m in out['burkholder']])
        two = sorted(min(turns(m, 6)) for m in out['burkholder']); assert len(set(two)) == 2
        # the two differ in where a strand runs first: in Figure 3.6 the strand from a corner takes the row next to the border first and
        # comes back through the inner row. Its crossings in order, by ring (r) or inside (i):
        def way(m):
            h, w = 3, ''
            while True:
                w += 'r' if h // 4 < 18 else 'i'; h ^= 2
                if m[h] < 0: return w
                h = m[h]
        print('   strand of the two', [way(m) for m in two]); out['burkholder'] = list(two[PICK])
        json.dump(out, open('patches.json', 'w')); print({k: len(v) // 4 for k, v in out.items()})
    P = json.load(open('patches.json')); T = P['triangle']
    first = step(ROUND, {3: T})
    def tell(name, m):
        f, t, o = check(m); print(name, len(m) // 4, 'crossings, faces', dict(Counter(f)), 'threads', t, 'over', sorted(o.values())); return f, t
    tell('Borromean rings', ROUND); tell('first step', first)
    for name in ('burkholder', 'three', 'plain'):
        for m in sorted(set(turns(P[name], 6))) if name != 'burkholder' else [P[name]]: f, t = tell('second step, ' + name, step(first, {3: T, 6: m})); assert len(t) == 3
    f, t = tell('third step, three', step(step(first, {3: T, 6: P['three']}), {3: T, 6: P['three']})); assert len(t) == 3
