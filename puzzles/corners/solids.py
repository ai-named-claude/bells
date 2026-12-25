"""solids.py [SECONDS [SEED [OUT]]] : puzzles like those of corners.py on larger solids with three edges at every corner: truncated tetrahedron (12 corners), dodecahedron (20). On the dodecahedron numbers alone hardly ever have one solution, so some edges are coloured from the start.
Every puzzle: numbers at some corners, exactly one colouring of the edges with three colours, up to renaming the colours; no number can be left out.
Found by chance: a random colouring is changed until its numbers have one solution; then numbers are taken away in a random order as long as the solution stays the only one.
Difficulty = work of a careful person: rounds of simple steps, and how often a supposition ("if these two were equal ...") is needed. Written to solids.json."""
import itertools, json, math, random, sys, time
def tutte(n, E, outer, turn=0.0):
    pos = {v: (math.cos(turn + 2 * math.pi * k / len(outer)), math.sin(turn + 2 * math.pi * k / len(outer))) for k, v in enumerate(outer)}; N = {v: [b if a == v else a for a, b in E if v in (a, b)] for v in range(n)}
    p = {v: pos.get(v, (0.0, 0.0)) for v in range(n)}
    for _ in range(2000):
        for v in range(n):
            if v not in pos: p[v] = (sum(p[w][0] for w in N[v]) / 3, sum(p[w][1] for w in N[v]) / 3)
    return [p[v] for v in range(n)]
def dodeca():
    E = [(i, (i + 1) % 5) for i in range(5)] + [(i, 5 + i) for i in range(5)] + [(5 + i, 10 + i) for i in range(5)] + [(10 + i, 5 + (i + 1) % 5) for i in range(5)] + [(10 + i, 15 + i) for i in range(5)] + [(15 + i, 15 + (i + 1) % 5) for i in range(5)]
    p = [None] * 20
    for i in range(5):
        a = -math.pi / 2 + 2 * math.pi * i / 5; b = a + math.pi / 5; p[i] = (math.cos(a), math.sin(a)); p[5 + i] = (.70 * math.cos(a), .70 * math.sin(a)); p[10 + i] = (.60 * math.cos(b), .60 * math.sin(b)); p[15 + i] = (.29 * math.cos(b), .29 * math.sin(b))
    return 20, E, p
def trunctet():
    # corners (i, j), i != j: the end near i of the edge i-j of a tetrahedron
    V = [(i, j) for i in range(4) for j in range(4) if i != j]; N = {v: k for k, v in enumerate(V)}
    E = sorted({tuple(sorted((N[i, j], N[i, k]))) for i in range(4) for j in range(4) for k in range(4) if len({i, j, k}) == 3} | {tuple(sorted((N[i, j], N[j, i]))) for i in range(4) for j in range(4) if i != j})
    T = [(math.cos(-math.pi / 2 + 2 * math.pi * k / 3), math.sin(-math.pi / 2 + 2 * math.pi * k / 3)) for k in range(3)] + [(0.0, 0.0)]; p = []
    for i, j in V: f = .24 if i < 3 and j < 3 else (.36 if i < 3 else .30); p.append((T[i][0] + f * (T[j][0] - T[i][0]), T[i][1] + f * (T[j][1] - T[i][1])))
    return 12, E, p
def cube():
    E = [(a, a | 1 << k) for k in range(3) for a in range(8) if not a >> k & 1]; p = []
    for c in range(8): s = 1.0 if c & 4 else .42; p.append(((1 if c & 1 else -1) * s * .8, (1 if c & 2 else -1) * s * .8))
    return 8, E, p
class Solid:
    def __init__(s, n, E, p):
        s.n, s.E, s.p = n, E, p; s.at = [[i for i, e in enumerate(E) if c in e] for c in range(n)]; assert all(len(a) == 3 for a in s.at)
        # order of the edges: always one that finishes a corner soon
        left = set(range(len(E))); o = []
        while left: e = max(left, key=lambda e: (max(sum(x in o for x in s.at[c]) for c in E[e]), sum(x in o for c in E[e] for x in s.at[c]), -e)); o.append(e); left.discard(e)
        s.order = o
    def count(s, v, cap=2, giv={}):
        """colourings that fit, at most cap; v[c] = 0: no number there. Up to renaming, unless edges are given: giv[edge] = colour"""
        col = [giv.get(e, -1) for e in range(len(s.E))]; found = []; o = [e for e in s.order if e not in giv]; at = s.at; E = s.E; free = bool(giv)
        def go(k, m):
            if k == len(o): found.append(tuple(col)); return len(found) >= cap
            e = o[k]
            for c in range(3 if free else min(m + 1, 3)):
                col[e] = c; ok = True
                for q in E[e]:
                    if v[q]:
                        S = {col[x] for x in at[q]}; r = sum(col[x] < 0 for x in at[q]); d = len(S) - (-1 in S)
                        if not d <= v[q] <= d + r: ok = False; break
                if ok and go(k + 1, max(m, c + 1)): return True
            col[e] = -1; return False
        go(0, 0); return found
    def num(s, p): return [len({p[x] for x in a}) for a in s.at]
    def close(s, v, eq, ne):
        """simple steps until nothing new; eq, ne: lists of bit masks. None = contradiction, else number of rounds"""
        m = len(s.E); rounds = 0; full = (1 << m) - 1
        def add(S, a, b):
            if S[a] >> b & 1: return False
            S[a] |= 1 << b; S[b] |= 1 << a; return True
        while True:
            ch = False; rounds += 1
            for c, t in enumerate(s.at):
                if not v[c]: continue
                pr = ((t[0], t[1], t[2]), (t[0], t[2], t[1]), (t[1], t[2], t[0]))
                if v[c] == 1: ch |= any([add(eq, a, b) for a, b, _ in pr])
                elif v[c] == 3: ch |= any([add(ne, a, b) for a, b, _ in pr])
                else:
                    d = 0; free = None
                    for a, b, x in pr:
                        if eq[a] >> b & 1: ch |= add(ne, a, x) | add(ne, b, x)
                    for a, b, x in pr:
                        if ne[a] >> b & 1: d += 1
                        else: free = (a, b)
                    if d == 3: return None
                    if d == 2: ch |= add(eq, *free)
            for a in range(m):
                q = eq[a]; b = 0
                while q:
                    if q & 1 and b != a:
                        x = eq[b] & ~(1 << a) & ~eq[a]; y = ne[b] & ~ne[a]
                        for z in range(m):
                            if x >> z & 1: ch |= add(eq, a, z)
                            if y >> z & 1: ch |= add(ne, a, z)
                    q >>= 1; b += 1
                q = ne[a] >> (a + 1); b = a + 1
                while q:
                    if q & 1:
                        z = ne[a] & ne[b]
                        if z & (z - 1):
                            L = [x for x in range(m) if z >> x & 1]
                            for x in L[1:]: ch |= add(eq, L[0], x)
                    q >>= 1; b += 1
            if any(eq[a] & ne[a] for a in range(m)): return None
            if not ch: return rounds
    def grade(s, v, giv={}):
        m = len(s.E); eq, ne = [0] * m, [0] * m
        for a in giv:
            for b in giv:
                if a != b: (eq if giv[a] == giv[b] else ne)[a] |= 1 << b
        sup = 0; tot = 0; done = lambda: all((eq[a] | ne[a] | 1 << a) == (1 << m) - 1 for a in range(m))
        while True:
            r = s.close(v, eq, ne); assert r is not None; tot += r
            if done(): return sup, tot
            hit = False
            near = sorted(((a, b) for a in range(m) for b in range(a) if not (eq[a] | ne[a]) >> b & 1), key=lambda t: -len(set(s.E[t[0]]) & set(s.E[t[1]])))
            for a, b in near:
                for S in (0, 1):
                    e, n = list(eq), list(ne); q = e if S else n; q[a] |= 1 << b; q[b] |= 1 << a
                    if s.close(v, e, n) is None: q = ne if S else eq; q[a] |= 1 << b; q[b] |= 1 << a; sup += 1; hit = True; break
                if hit: break
            if not hit: return 99, tot
def make(S, rnd, few):
    m = len(S.E); w = rnd.choice([(1, 1, 1), (3, 2, 1), (4, 1, 1), (3, 3, 1)]); p = rnd.choices(range(3), w, k=m); best = len(S.count(S.num(p), 40))
    for t in range(400):
        if best == 1: break
        q = list(p); q[rnd.randrange(m)] = rnd.randrange(3); n = len(S.count(S.num(q), min(40, best + 1)))
        if n <= best: p, best = q, n
    if best > 1: return None
    v = S.num(p); order = list(range(S.n)); rnd.shuffle(order)
    if len(set(v)) == 1: return None
    if few:
        for c in order:
            x = v[c]; v[c] = 0
            if len(S.count(v, 2)) != 1: v[c] = x
    return v, S.count(v, 2)[0]
def make_given(S, rnd):
    m = len(S.E); w = rnd.choice([(1, 1, 1), (3, 2, 1), (3, 3, 1)]); p = tuple(rnd.choices(range(3), w, k=m)); v = S.num(p); giv = {}
    while True:
        F = S.count(v, 60, giv)
        if len(F) == 1 and giv: break
        d = [len({f[e] for f in F}) * 10 + rnd.random() for e in range(m)]; e = max((e for e in range(m) if e not in giv), key=lambda e: d[e]); giv[e] = p[e]
    if len(set(giv.values())) < 2: return None                 # the names of the colours would stay open
    things = [('n', c) for c in range(S.n)] + [('g', e) for e in giv]; rnd.shuffle(things); things.sort(key=lambda t: t[0] == 'n')     # first as few coloured edges as possible, then as few numbers
    for k, x in things:
        if k == 'n': y = v[x]; v[x] = 0; ok = len(S.count(v, 2, giv)) == 1
        else: y = giv.pop(x); ok = len(set(giv.values())) > 1 and len(S.count(v, 2, giv)) == 1
        if not ok:
            if k == 'n': v[x] = y
            else: giv[x] = y
    assert S.count(v, 2, giv) == [p]; return v, p, giv
if __name__ == '__main__':
    secs = float(sys.argv[1]) if len(sys.argv) > 1 else 40; rnd = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 1); out = {}
    for name, f in (('trunctet', trunctet), ('dodeca', dodeca)):
        S = Solid(*f()); t0 = time.time(); L = []
        while time.time() - t0 < secs / 2:
            r = make(S, rnd, rnd.random() < .8) if name == 'trunctet' else make_given(S, rnd)
            if r: giv = r[2] if len(r) > 2 else {}; g = S.grade(r[0], giv); L.append((g, r[0], r[1], sorted(giv.items())))
        out[name] = L; import collections; print(name, 'corners', S.n, 'edges', len(S.E), 'puzzles', len(L), 'suppositions', sorted(collections.Counter(g[0] for g, *_ in L).items()), 'numbers left', sorted(collections.Counter(sum(x > 0 for x in v) for _, v, *_ in L).items()), 'edges given', sorted(collections.Counter(len(x[3]) for x in L).items()), flush=True)
    json.dump(out, open(sys.argv[3] if len(sys.argv) > 3 else 'solids.json', 'w'))
