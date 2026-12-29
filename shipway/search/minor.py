"""minor.py METHOD CALLS OUT [GENERATOR...] : an extent on six bells as a problem file for fast.cpp and swift.cpp.
METHOD: shipway or mug. CALLS: letters of the calls that may be used besides the plain end ('P' takes the plain end away).
shipway: b = 34, s = 3456 at the eight end, x = 56 in the middle of a slow eight. mug: b = 14, s = 1456, 3 = 36, t = 1236 at the lead end.
GENERATOR like r213456: the extent is the same rung backwards with the bells renamed (only one, and only without other generators).
GENERATOR: a renaming of the bells such as 231456; the extent is then looked for in equal parts (modulo the group). Without generators the first quick
eight (the first lead) may be taken to start from rounds (rename the bells), so that every other way to ring that block is left out, unless the word 'free' is given.
File: |H|, multiplication table, orders; states, cells, entries, arcs; entry: state, its 8 cells; arc: entry, next state, h; then names."""
import itertools, sys
def change(pn, n=6):
    pl = set() if pn == '-' else {int(c)-1 for c in pn}; p = list(range(n)); i = 0
    while i < n:
        if i in pl: i += 1
        else: assert i+1 < n and i+1 not in pl, pn; p[i], p[i+1] = p[i+1], p[i]; i += 2
    return tuple(p)
def ring(r, pns):
    out = [r]
    for q in pns: c = change(q); out.append(tuple(out[-1][i] for i in c))
    return out
F = '-.14.-.14.-.14.-'.split('.'); B = '14.-.14.-.14.-.14'.split('.'); X = '14.-.14.56.14.-.14'.split('.'); M = '34.12.34.-.34.12.34'.split('.')
METHODS = {'shipway': dict(types='qs', blocks={'q': [('', F)], 's': [('', B), ('x', X)]}, ends={'p': '36', 'b': '34', 's': '3456'}),
           'mug': dict(types='m', blocks={'m': [('', M)]}, ends={'p': '16', 'b': '14', 's': '1456', '3': '36', 't': '1236'})}
ROWS = list(itertools.permutations(range(6)))
def entries(method, calls):
    """all ways to ring a block: (first row, type, tag, rows, [(call, first row and type of the next block)])"""
    m = METHODS[method]; types = m['types']; nxt = {a: types[(i+1) % len(types)] for i, a in enumerate(types)}
    for r in ROWS:
        for t in types:
            for tag, pns in m['blocks'][t]:
                if tag and tag not in calls: continue
                rows = ring(r, pns); assert len(set(rows)) == 8
                yield r, t, tag, rows, [(c, (ring(rows[-1], [e])[-1], nxt[t])) for c, e in m['ends'].items() if (c in calls if c != 'p' else 'P' not in calls)]
def problem(method, calls):
    """states, sets of eight rows, arcs (no extremes)"""
    S = [(r, t) for r in ROWS for t in METHODS[method]['types']]; sid = {s: i for i, s in enumerate(S)}; coset = {}; arcs = []
    for r, t, tag, rows, nx in entries(method, calls.replace('x', '')):
        z = frozenset(rows); k = coset.setdefault(z, len(coset))
        for c, s in nx: arcs.append((sid[r, t], sid[s], k, c))
    assert len(coset) == 90
    return S, coset, arcs
def group(gens):
    G = [tuple(range(6))]
    for g in G:
        for h in gens:
            k = tuple(h[x] for x in g)
            if k not in G: G.append(k)
    return G
if __name__ == '__main__':
    free = 'free' in sys.argv; back = [a[1:] for a in sys.argv if a[0] == 'r' and a[1:].isdigit()]; sys.argv = [a for a in sys.argv if a != 'free' and a[1:] not in back]
    method, calls, out = sys.argv[1:4]; G = group([tuple(int(c)-1 for c in g) for g in sys.argv[4:]]); gi = {g: i for i, g in enumerate(G)}
    rep = {}
    for r in ROWS:
        if r not in rep:
            for g in G: rep[tuple(g[x] for x in r)] = (r, g)                 # row = g * representative
    cell = {r: i for i, r in enumerate(r for r in ROWS if rep[r][0] == r)}; types = METHODS[method]['types']
    S = [(r, t) for r in cell for t in types]; sid = {s: i for i, s in enumerate(S)}; ent = []; arc = []; names = []
    first = frozenset(ring(ROWS[0], METHODS[method]['blocks'][types[0]][0][1])); skipped = 0
    for r, t, tag, rows, nx in entries(method, calls):
        if r not in cell: continue
        cells = [cell[rep[x][0]] for x in rows]
        if len(set(cells)) < 8: skipped += 1; continue                       # a block that meets one of its own images
        if len(G) == 1 and not free and not back and ROWS[0] in rows and not (r == ROWS[0] and t == types[0]): continue
        for c, (y, u) in nx: arc.append((len(ent), sid[rep[y][0], u], gi[rep[y][1]])); names.append(''.join(str(b+1) for b in r)+t+tag+c)
        ent.append((sid[r, t], *cells))
    def order(g):
        n = 1; x = g
        while x != ROWS[0]: x = tuple(g[i] for i in x); n += 1
        return n
    with open(out, 'w') as f:
        print(len(G), file=f)
        for a in G: print(*(gi[tuple(a[x] for x in b)] for b in G), file=f)
        print(*map(order, G), file=f); print(len(S), len(cell), len(ent), len(arc), file=f)
        for e in ent: print(*e, file=f)
        for a in arc: print(*a, file=f)
        print('\n'.join(names), file=f)
        if back:                                                             # arc (block from r, call, block from y) backwards: (block from g(last row of y's), call, block from g(last row of r's))
            g = tuple(int(c)-1 for c in back[0]); assert len(G) == 1; last = {}; pos = {}
            for r, t, tag, rows, nx in entries(method, calls):
                assert not tag; last[r, t] = tuple(g[b] for b in rows[-1])
            for r, t, tag, rows, nx in entries(method, calls):
                for c, s in nx: pos[(r, t), c, s] = len(pos)
            assert len(pos) == len(arc); print(len(pos), file=f)
            for ((r, t), c, s), i in pos.items(): print(i, pos[(last[s], s[1]), c, (last[r, t], t)], file=f)
    print(method, calls, sys.argv[4:], 'group', len(G), 'states', len(S), 'entries', len(ent), 'arcs', len(arc), 'left out', skipped)
