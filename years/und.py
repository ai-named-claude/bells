"""und.py : sets of rounds without a direction. A six of Stedman Triples rung backwards is the same kind of six, and every call undoes itself, so a round can be read both ways. A six is rung in one of 6 ways (not 12): its rows stand in a ring,
and the way says between which two neighbours the ring is cut. The cut leaves two ends, (row, kind). A call joins an end of a quick six with an end of a slow one. When an area is rung again, the pieces of rounds outside of it may be used in either
direction, which the formula with directions (ends.rering_ends, grow.rering) forbids.
A set of rounds is here: way of each six (a way is the smaller of its two states), and for each end the end that it is joined to. The six of rounds has the two ends that the touch needs, which may be of different kinds."""
from bend import *
RNO = {r: i for i, r in enumerate(sorted({q for v in range(10080) for q in ROWS[v]}))}; assert len(RNO) == 5040
def end(r, k): return 2 * RNO[r] + k
FI = [end(ROWS[v][0], S[v][1]) for v in range(10080)]; LA = [end(ROWS[v][5], S[v][1]) for v in range(10080)]     # the end where a state begins, and where it stops
BEG = {e: v for v, e in enumerate(FI)}; STOP = {e: v for v, e in enumerate(LA)}; assert len(BEG) == len(STOP) == 10080
MIRROR = [BEG[LA[v]] for v in range(10080)]; assert all(LA[MIRROR[v]] == FI[v] and MIRROR[MIRROR[v]] == v and six[MIRROR[v]] == six[v] for v in range(10080))
WAY = [min(v, MIRROR[v]) for v in range(10080)]; WAYS = [sorted({WAY[v] for v in BYSIX[x]}) for x in range(840)]; assert all(len(w) == 6 for w in WAYS)
OFEND = [WAY[BEG[e]] for e in range(10080)]                                                                    # the way that has this end
JOIN = [None] * 10080                                                                                          # the three ends that calls lead to
for v in range(10080): JOIN[LA[v]] = tuple(FI[w] for w in nx[v])
assert all(e in JOIN[f] for e in range(10080) for f in JOIN[e]); SIXOF = [six[OFEND[e]] for e in range(10080)]
# A touch that begins with rounds as the last row of a six and stops at rounds as the first row of a six of the same kind uses the end (rounds, kind) twice. For that the end gets a twin.
TWIN = {}
for k in (0, 1):
    e = end(HOME, k); t = TWIN[e] = 10080 + k; assert len(JOIN) == t == len(SIXOF); JOIN.append(JOIN[e]); SIXOF.append(HOMESIX); STOP[t] = STOP[e]
    for f in JOIN[e]: JOIN[f] += (t,)
PLAINEND = lambda e: e if e < 10080 else end(HOME, e - 10080)
def single(e, f): return JOIN[PLAINEND(e)][2] == PLAINEND(f)                                                       # is it a single that joins these two ends?
def ends_of(w):
    """the two ends of the six of rounds for a way (stedman.ways); None: it is one like all others"""
    k, i, k2, j = w[:4]; e, f = FI[at(j, k2)], LA[at(i, k)]; return None if (k, i) == (k2, j) else (e, TWIN[e] if e == f else f)
def undirected(st):
    """cover with directions (state entered, state left, call) -> (way of each six but the six of rounds, partner of each end, ends of the six of rounds or None)"""
    way = {}; mate = {}; home = None
    for x, (a, v, c) in st.items():
        if a == v: way[x] = WAY[v]
        else: assert x == HOMESIX; home = (FI[a], TWIN[LA[v]] if FI[a] == LA[v] else LA[v])
        e, f = home[1] if a != v else LA[v], FI[nx[v][c]]; mate[e] = f; mate[f] = e
    return way, mate, home
def directed(way, mate, home):
    st = {}
    def go(x, begin, stop):
        """goes through six x, which begins at 'begin' and stops at 'stop', until the round closes"""
        first = x, begin
        while True:
            a, v = BEG[begin], STOP[stop]; f = mate[stop]; st[x] = (a, v, next(c for c in range(3) if FI[nx[v][c]] == f)); x = SIXOF[f]; begin = f
            if (x, begin) == first: return
            assert x not in st, 'a six twice'; assert not (home and x == HOMESIX); stop = LA[BEG[begin]]
    if home: go(HOMESIX, home[0], home[1])
    for x in sorted(way):
        if x not in st: go(x, FI[way[x]], LA[way[x]])
    assert len(st) == len(way) + bool(home); return st
def ring_und(way, mate, home, R, most, rnd, tag, sec, drop=None, newhome=None, exact=False, singles=None):
    """ring the area R again; at most (or, if exact, just) 'most' of its sixes stay out (or exactly those of 'drop'). newhome: the six of rounds, in R, gets these ends. singles=k: at most k singles between the ends that are joined anew. Returns the new way, mate"""
    R = set(R); H = newhome or home; hin = H is not None and HOMESIX in R; V = {}; nv = 0; cl = []; ends = {}
    for x in sorted(R):
        if x == HOMESIX and H or drop and x in drop: continue
        for w in WAYS[x]: nv += 1; V[w] = nv; ends[FI[w]] = nv; ends[LA[w]] = nv
    if hin:
        for e in H: ends[e] = None                                                                             # always there
    for e, f in mate.items():
        if SIXOF[e] not in R and SIXOF[f] in R: ends[e] = None
    L = {}; at_ = {e: [] for e in ends}
    for e in sorted(ends):
        for f in JOIN[e]:
            if f in ends and e < f: nv += 1; L[e, f] = nv; at_[e].append(nv); at_[f].append(nv)
    def amo(a): cl.extend([-a[x], -a[y]] for x in range(len(a)) for y in range(x))
    for e, v in ends.items():
        a = at_[e]; cl.append(([-v] if v else []) + a); amo(a)
        if v: cl.extend([-l, v] for l in a)
    if singles is not None:                                                                                    # c[a]: at least a + 1 of the singles so far
        c = [None] * (singles + 1)
        for (e, f), l in sorted(L.items()):
            if not single(e, f): continue
            d = list(c)
            for a in range(singles + 1):
                if a and c[a - 1] is None: break
                nv += 1; cl.append([nv, -l] + ([-c[a - 1]] if a else [])); c[a] and cl.append([nv, -c[a]]); d[a] = nv
            c = d
            if c[singles]: cl.append([-c[singles]])
    U = []
    for x in sorted(R):
        if x == HOMESIX and H or drop and x in drop: continue
        a = [V[w] for w in WAYS[x]]
        if drop is None and most: nv += 1; U.append(nv); a.append(nv)
        cl.append(a); amo(a)
    rnd.shuffle(U); prev = {0: None}
    for x in U:
        cur = {0: None}
        for a in range(1, min(most + 1, max(prev) + 1) + 1):
            nv += 1; cur[a] = nv; p, q = prev.get(a), prev[a - 1]; cl.append([nv, -x] + ([-q] if q else []))
            if p: cl.append([nv, -p])
            if exact: cl.append([-nv, x] + ([p] if p else [])); q and cl.append([-nv, q] + ([p] if p else []))
        prev = cur
    if most + 1 in prev: cl.append([-prev[most + 1]])
    if exact and most and drop is None: cl.append([prev[most]])
    if any(not c for c in cl): return None
    on = kissat(cl, nv, rnd, tag, sec)
    if not on: return on
    W = {x: w for x, w in way.items() if x not in R}; M = {e: f for e, f in mate.items() if SIXOF[e] not in R and SIXOF[f] not in R}
    for w, v in V.items():
        if v in on: assert six[w] not in W; W[six[w]] = w
    for (e, f), l in L.items():
        if l in on: assert e not in M and f not in M; M[e] = f; M[f] = e
    assert len(M) == 2 * (len(W) + bool(H)); return W, M
def compact(mate, start, size, lam, halo, rnd):
    """'start' made larger until it has 'size' sixes: always one of those that have most to do with the ones that are in (transitions between two sixes, and 'lam' for each call that would otherwise lead out of the area).
    Such areas can be rung again at a smaller size than others"""
    from ends import NB
    R = set(); w = {}; lk = {}
    for e, f in mate.items(): lk.setdefault(SIXOF[e], []).append(SIXOF[f])
    def add(x):
        R.add(x); w.pop(x, None)
        for y, z in NB[x].items():
            if y not in R: w[y] = w.get(y, 0) + z
        for y in lk.get(x, []):
            if y not in R: w[y] = w.get(y, 0) + lam
    for x in sorted(start): add(x)
    while len(R) < size: m = max(w.values()); add(rnd.choice(sorted(y for y in w if w[y] >= m - halo)))
    return R
if __name__ == '__main__':
    import sys; from chain import load
    for f in sys.argv[1:]:
        st = load(f); w, m, h = undirected(st); s2 = directed(w, m, h); assert undirected(s2) == (w, m, h) and len(s2) == len(st) and sorted(map(len, parts(s2))) == sorted(map(len, parts(st))); print(f, 'there and back: good')
