"""glue.py FILE LINE SECONDS SEED OUT : 36 courses on nine bells. One of them, {7,8}, rings the arrangement in several blocks (COVER line of FILE), the others the seven-bell extent (one block). Joins of three (join9.py) at the 24-row stretches, drawn by chance, until everything is one block. Names only; writes the plan to OUT."""
import sys, random, time, itertools
from join9 import PATTERN
from stretch import parse, step
import sites7
WORD = [sum(1 << (int(d)-1) for d in c) for c in "16.1.4.6.1.13.15.13.3.136.6.16.13.1.5.3.1.3.16.1.3.1.15.13.1.6.4.1.16".split('.')]
def stretches(rows, ch):
    n = len(rows); return [(i+3) % n for i in range(n) if all(ch[(i+k) % n] == m for k, m in enumerate(WORD))]
def extent():
    S = sites7.load(); R = sites7.rows(S); return R, [sum(1 << (k-1) for k in m) for m in S]
def special(line):
    parts, end, order, w = parse(line); from_ = tuple(range(7)); one = []; r = from_
    for _ in range(order):
        for m in w: one.append((r, m)); r = step(r, m)
    assert r == from_ and len({x for x, m in one}) == len(one)
    import math
    gens = [(1,2,3,4,5,6,0), tuple(3*x%7 for x in range(7))] if parts == 42 else [(1,2,3,4,5,6,0), (0,6,5,4,3,2,1)]; H = {from_}; t = [from_]
    while t:
        a = t.pop()
        for b in gens:
            c = tuple(b[x] for x in a)
            if c not in H: H.add(c); t.append(c)
    assert len(H) == parts; out = []; seen = set()
    for h in sorted(H):
        b = [(tuple(h[c] for c in x), m) for x, m in one]
        if b[0][0] in seen: continue
        s = {x for x, m in b}; assert not s & seen; seen |= s; out.append(b)
    assert len(seen) == 5040
    if not any(stretches([x for x, m in b], [m for x, m in b]) for b in out):       # walked the other way round
        out = [[(b[-i % len(b)][0], b[(-i-1) % len(b)][1]) for i in range(len(b))] for b in out]
    for b in out: assert all(step(b[i][0], b[i][1]) == b[(i+1) % len(b)][0] for i in range(len(b)))
    return out
F = frozenset; ROLES = [list(p.items()) for p in PATTERN]
class Glue:
    def __init__(s, line):
        R, ch = extent(); s.E = [R[i] for i in stretches(R, ch)]; assert len(s.E) == 7
        s.blocks = special(line); s.S = []; s.piece = []
        for k, b in enumerate(s.blocks):
            for i in stretches([x for x, m in b], [m for x, m in b]): s.S.append(b[i][0]); s.piece.append(k)
        s.p = len(s.blocks); s.per = [s.piece.count(k) for k in range(s.p)]
        s.sp = F((7, 8)); s.all = [F(q) for q in itertools.combinations(range(9), 2)]
    def cut(s, R, names, joins, k):
        """takes back k joins drawn by chance and everything that got its names from them"""
        dead = set(R.sample(range(len(joins)), min(k, len(joins)))); first = {}
        for i, (f, b, d, kind) in enumerate(joins):
            if i not in dead and any(first.get(q) in dead for q in d if q != s.sp): dead.add(i)
            for q in d: first.setdefault(q, i)
        J = [j for i, j in enumerate(joins) if i not in dead]; N = {q: names[q] for f, b, d, kind in J for q in d}; N[s.sp] = names[s.sp]; return N, J
    def trial(s, R, names=None, joins=None):
        names = names or {s.sp: tuple(range(7))}; joins = joins or []; used = {q: set() for q in names}; comp = {('S', k): k for k in range(s.p)}; nc = s.p; fresh = sorted(names, key=sorted); cand = []
        for q in fresh:
            if q != s.sp: comp[q] = nc; nc += 1
        for f, b, d, kind in joins:
            cs = []
            for q, i in d.items(): used[q].add(i); cs.append(comp[('S', s.piece[i]) if q == s.sp else q])
            assert len(set(cs)) == 3
            for k, v in comp.items():
                if v in cs: comp[k] = cs[0]
        node = lambda q, i: ('S', s.piece[i]) if q == s.sp else q
        def where(q, row):
            """the unused stretch of a named course that begins with this row"""
            m = names[q]
            for i, r in enumerate(s.S if q == s.sp else s.E):
                if i not in used[q] and all(m[r[k]] == row[k] for k in range(7)): return i
            return None
        while True:
            for q in fresh:
                m = names[q]; a, b = q
                for i, r in enumerate(s.S if q == s.sp else s.E):
                    row = tuple(m[x] for x in r)
                    for kind, role, nm in [(k, ro, nm) for k in range(len(ROLES)) for ro, nm in ROLES[k]]:
                        x, y = role
                        for u, v in ((a, b), (b, a)):
                            beta = [0]*5; beta[x], beta[y] = u, v
                            for k in range(3): beta[nm[k]] = row[4+k]
                            cand.append((R.random(), q, i, row[:4], tuple(beta), kind))
            fresh = []; best = []; keep = []
            for c in cand:
                w, q, i, front, beta, kind = c
                if i in used[q]: continue
                rows = {}; ok = True; old = 0; cs = []
                for ro, nm in ROLES[kind]:
                    z = F(beta[x] for x in ro); row = front+tuple(beta[x] for x in nm)
                    if z == q: j = i
                    elif z in names:
                        j = where(z, row); old += 1
                        if j is None: ok = False; break
                    else: j = None
                    rows[z] = (row, j); cs.append(comp[node(z, j)] if z in names else ('new', z))
                if not ok: continue            # may become possible? no: names stay, stretches only get used up
                if len(set(cs)) < 3: continue
                keep.append(c); best.append((old, w, rows, beta, front, kind))
            cand = keep
            if not best: break
            old, w, rows, beta, front, kind = max(best, key=lambda x: (x[0], x[1])); cs = []
            for z, (row, j) in rows.items():
                if z not in names:
                    j = R.randrange(7); m = [0]*7
                    for k in range(7): m[s.E[j][k]] = row[k]
                    names[z] = tuple(m); used[z] = set(); fresh.append(z); comp[z] = nc; nc += 1
                used[z].add(j); rows[z] = (row, j); cs.append(comp[node(z, j)])
            assert len(set(cs)) == 3
            for k, v in comp.items():
                if v in cs: comp[k] = cs[0]
            joins.append((front, beta, {z: j for z, (row, j) in rows.items()}, kind))
        left = len(set(comp.values()))+36-len(names); return left, names, joins
if __name__ == '__main__':
    line = open(sys.argv[1]).read().split('\n')[int(sys.argv[2])]; g = Glue(line); t0 = time.time(); R = random.Random(int(sys.argv[4])); n = 0; now = g.trial(R); low = now[0]; since = 0
    while time.time()-t0 < float(sys.argv[3]) and now[0] > 1:
        new = g.trial(R, *g.cut(R, now[1], now[2], R.choice((1, 1, 2, 2, 3, 4)))); n += 1; since += 1
        if new[0] < low: low = new[0]; since = 0
        if new[0] <= now[0] or R.random() < 0.01: now = new
        if since > 1500: now = g.trial(R); since = 0
    left, names, joins = now
    if left == 1:
        with open(sys.argv[5], 'w') as o: print(repr({'line': line, 'names': {tuple(sorted(q)): m for q, m in names.items()}, 'joins': [(f, b, {tuple(sorted(q)): j for q, j in d.items()}, kind) for f, b, d, kind in joins]}), file=o)
        print('ONE BLOCK after', n, 'trials', len(joins), 'joins', sys.argv[2:5])
    else: print('stretches per block', g.per, 'trials', n, 'blocks left at best', low)
