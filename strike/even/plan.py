"""plan.py : the names of the construction for every even number of bells, without ringing anything. Imported by make.py and names_test.py.
A run is given by its row w0, read towards its own end: n-4 symbols in pairs (the order inside a pair does not count) and the last four. A course is a pair of the N bells with names mu (tuple: symbol -> bell)."""
import itertools, sys
def load(f):
    lam = {}; ways = {}
    for l in open(f):
        t = l.split()
        if len(t) == 3 and t[1] == 'names': lam[t[0]] = tuple(int(c) for c in t[2])
        elif '->' in l and ':' in l: ways[''.join(sorted(l.split(':')[0][4:6]))] = ''.join(sorted(t[-1][4:6]))
    assert len(lam) == 15 and len(ways) == 15
    return lam, ways
def pieces(lam, ways):
    comp = {}
    for q in lam:
        if q in comp: continue
        x = q
        while x not in comp: comp[x] = q; x = ways[x]
    three = []
    for a, b, c in itertools.combinations('012345', 3):
        x, y, z = a+b, b+c, a+c; cut = lambda q, d: tuple('*' if str(e) == d else e for e in lam[q])
        if cut(x, c) == cut(y, a) == cut(z, b): three.append((x, y, z))
    return comp, three
W = '2 13 3 13 2 1 13 1 2 1 3 1 2 3 1 3'.split(); POS = 2; T = 8          # quiet position 2, groups w8 w9 w10
def swap(x, t):
    l = list(x)
    for c in t: i = int(c)-1; l[i], l[i+1] = l[i+1], l[i]
    return tuple(l)
ORD = [(0, 1, 2, 3)]
for t in W: ORD.append(swap(ORD[-1], t))
assert len(set(ORD)) == 17
QUIET = {2: (7, 8), 1: (4,), 0: (11,)}                                       # position -> first of three groups in which it stands last
for p, ts in QUIET.items():
    for t in ts: assert all(ORD[i][3] == p for i in (t, t+1, t+2))
F = frozenset
def coset(row): return tuple(F(row[i:i+2]) for i in range(0, len(row)-4, 2))+tuple(row[-4:])
class Gadget:
    def __init__(s, f):
        s.file = f; lam, ways = load(f); comp, three = pieces(lam, ways); s.lam = {F(map(int, q)): v for q, v in lam.items()}; s.ways = {}
        for l in open(f):
            if '->' in l and ':' in l: a, b = l.split(':'); b, c = b.split('->'); s.ways[F(int(x) for x in a[4:6])] = (tuple(map(int, a)), b.split(), tuple(int(x) for x in c.strip()))
            if l.startswith('inner from'): s.inner = tuple(int(x) for x in l.split()[-1])
        s.check(); s.three = []
        for x, y, z in three:
            k = [i for i in range(4) if lam[x][i] != lam[y][i]]; assert len(k) == 1; s.three.append((F(map(int, x+y)), k[0]))
        assert len(s.three) == 7
        best = None
        for p in itertools.permutations(s.three):
            c = {F(map(int, q)): v for q, v in comp.items()}; used = []
            for h, k in p:
                e = [F(x) for x in itertools.combinations(sorted(h), 2)]; v = [c[x] for x in e]
                if len(set(v)) == 3: used.append((h, k)); c = {q: v[0] if w in v else w for q, w in c.items()}
            n = len(set(c.values())); link = None
            if n == 2:
                for h, k in s.three:
                    if k == POS and (h, k) not in used:
                        for a in h:
                            b, d = sorted(h-{a})
                            if c[F((a, b))] != c[F((a, d))]: link = (a, b, d)
            key = (n, link is None, len(used))
            if best is None or key < best[0]: best = key, used, c, link
        s.pieces, s.joins, s.comp, s.link = best[0][0], best[1], best[2], best[3]
    def check(s):
        """everything the proof uses about the ways through the gadget, from the text alone"""
        pts = []; exits = set(); fit = lambda a, b: not any(abs(int(x)-int(y)) == 1 for x in a for y in b)
        for q, (a, js, z) in s.ways.items():
            assert F(a[4:]) == q and a[:4] == tuple(s.lam[q][k] for k in ORD[1])                 # comes in at w1 of its course
            x = a; path = [x]; first = W[0]+'5'; last = W[15]+'5'
            assert fit(first, js[0]) and fit(js[-1], last) and all(fit(js[i], js[i+1]) for i in range(len(js)-1))
            for j in js: assert not any(abs(int(u)-int(v)) == 1 for u in j for v in j); x = swap(x, j); path.append(x)
            assert x == z; o = F(z[4:]); assert z[:4] == tuple(s.lam[o][k] for k in ORD[15]) and o not in exits; exits.add(o); pts += path
        want = {tuple(s.lam[q][k] for k in ORD[i])+p for q in s.lam for i in range(1, 16) for p in itertools.permutations(sorted(q))}
        assert len(pts) == len(set(pts)) == 450 and set(pts) == want and len(exits) == 15
        x = s.inner; groups = [F((x[:2]+tuple(x[2+k] for k in o), x[1::-1]+tuple(x[2+k] for k in o))) for o in ORD]; found = 0
        for q, (a, js, z) in s.ways.items():
            path = [a]
            for j in js: path.append(swap(path[-1], j))
            for i in range(len(path)-33):
                if [F(path[i+2*k:i+2*k+2]) for k in range(17)] == groups: found += 1; s.where = (q, i)
        assert found == 1                                                                       # the whole run W again, forward
T10 = [((0,1),6), ((2,3),6), ((4,5),6), ((0,2),7), ((0,7),8), ((7,8),6), ((4,6),9), ((4,9),7), ((7,9),5), ((1,3),7), ((4,5),8), ((1,2),8), ((0,1),9), ((2,3),9), ((3,9),8)]
T12 = [((0,1),6), ((2,3),6), ((4,5),6), ((0,1),7), 'ring', ((3,4),7), ((5,6),7), ((0,2),8), ((0,8),9), ((8,9),6), ((6,8),10), ((8,10),7), ((7,10),9), ((4,6),11), ((4,11),10), ((10,11),5), ((1,3),8), ((4,5),8), ((4,11),9), ((1,2),9), ((3,5),9), ((0,1),10), ((2,3),10), ((7,8),11), ((0,1),11), ((2,3),11)]
def tree(N):
    assert N % 2 == 0 and N >= 10; t = list(T10 if N % 4 == 2 else T12); M = 10 if N % 4 == 2 else 12
    while M < N:
        p, q, r, s = range(M, M+4); t += [((0,2),p), ((0,p),q), ((p,q),6), ((1,3),r), ((1,r),s), ((r,s),6), ((1,r),p), ((0,q),r), ((p,q),s)]
        for z, out in ((p, {0,1,2,6}), (r, {0,1,3,6}), (q, {0,6}), (s, {1,6})):
            l = [x for x in range(M) if x not in out]; assert len(l) % 2 == 0; t += [((l[i], l[i+1]), z) for i in range(0, len(l), 2)]
        M += 4
    return t
class Step:
    """from n to N = n+2 bells. sites: id -> row w0 at the active end. B: row w0 of the run at the other end. X0: id for the gadget. special (N = 0 mod 4): (id of X_sigma, id of X_phi, sigma, phi)"""
    def __init__(s, n, sites, B, X0, gadget, special=None):
        s.n, s.N = n, n+2; s.sites, s.B, s.X0, s.g = sites, B, X0, gadget; N = s.N; R0 = sites[X0]; e = R0[-4:]; s0 = B[n-4+POS]; assert s0 not in e
        odd = N % 4 == 0; assert gadget.pieces == (2 if odd else 1); lab = list(range(6)); s.s0 = s0
        if odd:
            sig, phi = special[2:]; assert e[POS] == sig and phi not in e and phi != s0 and sites[special[0]][-4:][POS] == sig and sites[special[1]][-4:][POS] == phi
            a, b, c = gadget.link; lab = [a, b, c]+[x for x in range(6) if x not in gadget.link]
        lab = lab+list(range(6, N)); s.lab = lab                                               # number in the tree -> bell
        out = [x for x in range(n) if x not in e]; first = [s0]+([phi] if odd else []); out = first+[x for x in out if x not in first]; assert len(out) == N-6
        outside = {x: 6+i for i, x in enumerate(out)}; s.mu = {}
        for q, l in gadget.lam.items(): m = [None]*n; [m.__setitem__(x, y) for x, y in outside.items()]; [m.__setitem__(e[i], l[i]) for i in range(4)]; s.mu[q] = tuple(m)
        s.comp = {q: q for q in s.mu}; s.blocks = 15; s.joins = []; s.kinds = []; s.merge_ways()
        for h, k in gadget.joins: s.join(h, e[k], inner=True)
        assert s.blocks == gadget.pieces; s.fromsix = None; s.special = special
        for t in tree(N):
            if t == 'ring': s.ring(); continue
            (x, y), z = t; ab = F((lab[x], lab[y])); c = lab[z]; sym = s.mu[ab].index(c); s.join(ab | {c}, sym, base=ab)
        assert len(s.mu) == N*(N-1)//2 and s.blocks == 1 and len({s.find(q) for q in s.mu}) == 1
        for q, m in s.mu.items(): assert len(m) == n and set(m) | q == set(range(N))
        s.marks = {q: m[s0] for q, m in s.mu.items()}; assert set(s.marks.values()) == set(range(N))
    def find(s, q):
        while s.comp[q] != q: q = s.comp[q]
        return q
    def merge_ways(s):
        for q, (a, js, z) in s.g.ways.items():
            x, y = s.find(q), s.find(F(z[4:]))
            if x != y: s.comp[x] = y; s.blocks -= 1
    def link3(s, qs):
        r = {s.find(q) for q in qs}; assert len(r) == 3, 'not three blocks'; r = list(r); s.comp[r[1]] = s.comp[r[2]] = r[0]; s.blocks -= 2
    def join(s, tri, sym, base=None, inner=False):
        cs = [F(x) for x in itertools.combinations(sorted(tri), 2)]
        if base:
            assert base in s.mu; c, = tri-base; a, b = sorted(base); m = s.mu[base]; assert m[sym] == c
            for new, put in ((F((b, c)), a), (F((a, c)), b)): assert new not in s.mu; k = list(m); k[sym] = put; s.mu[new] = tuple(k); s.comp[new] = new; s.blocks += 1
            s.kinds.append((tuple(sorted(tri)), 'R' if sym == s.s0 else 'K', tuple(sorted(base))))
        for q in cs: o, = tri-q; assert s.mu[q][sym] == o
        s.link3(cs); s.joins.append((tuple(sorted(tri)), {q: sym for q in cs}))
    def ring(s):
        Xs, Xp, sig, phi = s.special; a, b, c = s.g.link; f = 7; ac, af, cf = F((a, c)), F((a, f)), F((c, f)); m = list(s.mu[ac]); assert m[phi] == f and af in s.mu and cf not in s.mu; m[phi] = a; s.mu[cf] = tuple(m); s.comp[cf] = cf; s.blocks += 1
        s.link3([ac, af, cf]); s.joins.append((tuple(sorted((a, c, f))), {ac: phi, cf: phi, af: sig}))
    def place(s, X):
        """X: symbol -> site. Every join gets its sites; checks that the rows of the three courses fit and that no site of a course is used twice"""
        used = {q: ({s.X0} if len(q) == 2 and max(q) < 6 else set()) for q in s.mu}; s.at = []
        for tri, sym in s.joins:
            rows = []; ids = {}
            for q, y in sym.items():
                i = X[y]; 
                if s.special and y == s.special[2] and s.g.link and tri == tuple(sorted((s.g.link[0], s.g.link[2], 7))): i = s.special[0]
                if s.special and y == s.special[3] and tri in (tuple(sorted((s.g.link[0], s.g.link[2], 7))), tuple(sorted((s.g.link[0], s.g.link[1], 7)))): i = s.special[1]
                assert i not in used[q], 'site used twice'; used[q].add(i); ids[q] = i; row = [s.mu[q][x] for x in s.sites[i]]; o, = set(tri)-q; assert row[s.n-4+POS] == o; row[s.n-4+POS] = '*'; rows.append(coset(row))
            assert rows[0] == rows[1] == rows[2], 'rows do not fit'; s.at.append((tri, ids, T))
        return s.at
    def result(s):
        """the runs of the new extent: at the other end one in each course, at the active end the one inside the gadget; and the choice for the next step"""
        N = s.N; new = {tuple(sorted(q)): tuple(sorted(q))+tuple(m[x] for x in s.B) for q, m in s.mu.items()}; q0 = min(s.g.lam, key=sorted); front = tuple(s.mu[q0][x] for x in s.sites[s.X0][:-4]); assert all(coset(tuple(m[x] for x in s.sites[s.X0][:-4])+(0,)*4) == coset(front+(0,)*4) for q, m in s.mu.items() if max(q) < 6)
        B = front+s.g.inner; g = s.g.inner[2+POS]; six = [k for k in s.kinds if k[1] == 'R' and max(k[2]) < 6 and g not in k[2]]; tri, _, (a, b) = six[0]; h, = set(tri)-{a, b}; X0 = tuple(sorted((g, a))); assert s.marks[F(X0)] == h
        sig, phi = h, a; Xs, Xp = (a, b), tuple(sorted((b, h))); assert s.marks[F(Xs)] == h and s.marks[F(Xp)] == a; X = {}
        for q, z in sorted((tuple(sorted(q)), z) for q, z in s.marks.items()):
            if q != X0 and z not in X: X[z] = q
        X[sig], X[phi] = Xs, Xp; assert set(X) == set(range(N)) and len(set(X.values())) == N and X0 not in X.values()
        return dict(n=N, sites=new, B=B, X0=X0, special=(Xs, Xp, sig, phi)), X
