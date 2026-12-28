"""palin.py N FOLDER SECONDS SEED LIMIT SIZES : touches of N changes that are palindromes but for the names of the bells (pal.py), as sets of rounds without direction (und.py) that stay the same under a renaming P.
1. A cover of all 840 sixes that stays the same under a larger group of renamings with P in it: every way and every joint stands for its whole orbit, so this is small, and the solver finds it at once or never.
2. An allowed set of sixes that P leaves the same is taken out, the six of rounds gets the two ends that N asks for, and an area round them, the same under P, is rung again, with only P as symmetry. It becomes larger while the answer is a quick no."""
import sys, os, random, time
from itertools import permutations
from bend import *
from und import FI, LA, WAYS, OFEND, JOIN, SIXOF, RNO, undirected, directed, compact
SE = os.environ.get('SETS', 'sets'); ROW = {n: r for r, n in RNO.items()}
def on_ends(p): return [2 * RNO[tuple(p[x - 1] for x in ROW[e >> 1])] + (e & 1) for e in range(10080)]
def mul(p, q): return tuple(p[x - 1] for x in q)
def span(gens, most):
    G = {HOME}; todo = [HOME]
    while todo:
        a = todo.pop()
        for g in gens:
            b = mul(g, a)
            if b not in G:
                G.add(b); todo.append(b)
                if len(G) > most: return None
    return sorted(G)
def ring_sym(way, mate, home, R, G, rnd, tag, sec, drop=(), newhome=None):
    """as und.ring_und with exactly the sixes of 'drop' out, but the same under all renamings of G (a list of on_ends); R, drop, way, mate and home must be so already"""
    R = set(R); H = newhome or home; hin = H is not None and HOMESIX in R; rep = {}; nv = 0; ends = {}; cl = set()
    for x in sorted(R):
        if x == HOMESIX and H or x in drop: continue
        for w in WAYS[x]:
            if w not in rep:
                nv += 1
                for g in G: rep[OFEND[g[FI[w]]]] = nv
            ends[FI[w]] = ends[LA[w]] = rep[w]
    if hin:
        for e in H: ends[e] = None
    for e, f in mate.items():
        if SIXOF[e] not in R and SIXOF[f] in R: ends[e] = None
    L = {}; at_ = {e: [] for e in ends}
    for e in sorted(ends):
        for f in JOIN[e]:
            if f in ends and e < f:
                if (e, f) not in L:
                    nv += 1
                    for g in G: L[min(g[e], g[f]), max(g[e], g[f])] = nv
                at_[e].append(L[e, f]); at_[f].append(L[e, f])
    def add(c): cl.add(tuple(sorted(set(c))))
    def amo(a):
        for x in range(len(a)):
            for y in range(x): add((-a[x], -a[y]))
    for e, v in ends.items():
        a = at_[e]
        if not v and not a: return None
        add(([-v] if v else []) + a); amo(a)
        if v:
            for l in a: add((-l, v))
    for x in sorted(R):
        if x == HOMESIX and H or x in drop: continue
        a = [rep[w] for w in WAYS[x]]; add(a); amo(a)
    on = kissat([list(c) for c in sorted(cl)], nv, rnd, tag, sec)
    if not on: return on
    W = {x: w for x, w in way.items() if x not in R}; M = {e: f for e, f in mate.items() if SIXOF[e] not in R and SIXOF[f] not in R}
    for w, v in rep.items():
        if v in on: assert six[w] not in W; W[six[w]] = w
    for (e, f), l in L.items():
        if l in on: assert e not in M and f not in M; M[e] = f; M[f] = e
    assert len(M) == 2 * (len(W) + bool(H)); return W, M
def full(P, rnd, tag, sec=20):
    """a cover of all 840 sixes with a random group that has P in it"""
    while True:
        g = list(HOME); rnd.shuffle(g); G = span([P, tuple(g)], 24)
        if not G or len(G) < 6: continue
        q = ring_sym({}, {}, None, range(840), [on_ends(g) for g in G], rnd, tag, sec)
        if q: return q + (len(G),)
def image(p, X):
    e = on_ends(p) if len(p) == 7 else p; return {SIXOF[e[FI[WAYS[x][0]]]] for x in X}
if __name__ == '__main__':
    from fixed2 import allowed
    n, out, sec, seed, lim = int(sys.argv[1]), sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]); SIZES = [int(x) for x in sys.argv[6].split(',')]; rnd = random.Random(seed); t0 = time.time(); log = {}; J = []
    INV = [p for p in permutations(HOME) if p != HOME and mul(p, p) == HOME]
    for (k, i, k2, j), l, q in allowed(SE).get(n, []):
        a, b = LA[at(i, k)], FI[at(j, k2)]
        for p in INV:
            E = on_ends(p)
            if E[a] == b: q2 = [s for s in q if image(E, s) == s]; J.append((p, E, (b, a), l, q2)) if q2 else 0
    if not J:                                                                      # begins and ends at the same row of the same kind of six: any renaming of order 2, and the six of rounds is one like all others
        l = (5040 - n) // 6; q = {frozenset(map(int, x.split())) for x in open(f'{SE}/5040:1313.{l}')}
        for p in ((2, 1, 3, 4, 5, 6, 7), (2, 1, 4, 3, 5, 6, 7), (2, 1, 4, 3, 6, 5, 7)):
            E = on_ends(p); r = random.Random(1); q2 = set()
            for _ in range(400): g = list(HOME); r.shuffle(g); e = on_ends(g); q2 |= {y for y in (frozenset(image(e, s)) for s in q) if image(E, y) == y}
            print(n, p, 'sets that stay the same', len(q2), flush=True) if seed % 100 == 1 else 0
            if q2: J.append((p, E, None, l, sorted(map(sorted, q2))))
        J = [(p, E, H, l, [set(s) for s in q]) for p, E, H, l, q in J]
    if len(sys.argv) > 7:                                                          # only sets that share most with an allowed set for one of these numbers (shift.py goes on from there)
        T = [set(x) for m in sys.argv[7].split(',') for w, l, q in allowed(SE)[int(m)] for x in q]; near = lambda s: min(len(s ^ t) for t in T); K = []
        for p, E, H, l, q in J: v = [(near(s), s) for s in q]; K.append((min(a for a, s in v), (p, E, H, l, v)))
        b = min(a for a, k in K); J = [(p, E, H, l, [s for a, s in v if a <= b]) for _, (p, E, H, l, v) in K if any(a <= b for a, s in v)]; print(n, 'differ in', b, 'sixes; sets', sum(len(j[4]) for j in J), flush=True) if seed % 100 < 9 else 0
    if seed % 100 == 1: print(n, [(''.join(map(str, p)), l, len(q)) for p, E, H, l, q in J], flush=True)
    bases = {}; I = {''.join(map(str, p)): E for p, E, *_ in J}
    while time.time() - t0 < sec:
        p, E, H, l, q = rnd.choice(J); B = bases.setdefault(p, [])
        if len(B) < 6: t = time.time(); W, M, z = full(p, rnd, f'z{seed}'); B.append((W, M)); print(seed, n, 'cover with a group of', z, f'{time.time() - t:.0f} s', flush=True) if seed % 100 < 3 else 0
        W, M = rnd.choice(B); drop = rnd.choice(q); R = drop | ({HOMESIX} if H else set())
        for size in SIZES:
            while len(R) < size: R |= compact(M, R, min(size, len(R) + 12), rnd.choice((1, 4, 8)), 2, rnd); R |= image(E, R)
            t = time.time(); z = ring_sym(W, M, None, R, [list(range(10080)), E], rnd, f'z{seed}', lim, drop, H); g = log.setdefault((l, len(R) // 50 * 50, 'yes' if z else 'no' if z is None else 'late'), [0, 0.]); g[0] += 1; g[1] += time.time() - t
            if z or z == 0: break
        if z:
            st = directed(*z, H); assert len(st) == 840 - l and not drop & set(st); print(seed, n, 'FOUND', f'{time.time() - t0:.0f} s, area {len(R)}', flush=True); open(f'{out}/{n}.{seed}.{int(time.time() - t0)}.cover', 'w').write(' '.join(f'{a}:{v}:{c}' for x, (a, v, c) in sorted(st.items())))
    print(seed, 'found', [], {f'{a} {s} {b}': (x, round(y)) for (a, s, b), (x, y) in sorted(log.items())}, flush=True)
