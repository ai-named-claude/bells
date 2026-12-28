"""shift2.py TOUCHES OUT SECONDS SEED LIMIT SMALL NUMBER... : as shift.py, for lengths too far below 5040 for the lists of near.cpp, and from finished touches (lines of ring.py).
For each touch T and each new length the selections of left-out sixes are looked for that obey the two laws (exclude.py) and share as many as possible with those that T leaves out: some of them stay, up to three new ones come (the last two from a table of
all pairs). Then an area round the sixes that change is rung again by the solver (und.py). A set of rounds found this way is tied by windows and written to OUT/NUMBER"""
import sys, os, random, time, itertools
from bend import *
from grow import read, window, NB
from und import FI, LA, ends_of, directed, undirected, ring_und, compact
import exclude as X
MINE = {X.SIX[frozenset(q)]: six[v] for v, q in enumerate(ROWS)}; BACK = {a: b for b, a in MINE.items()}; assert len(BACK) == 840 and MINE[X.FIRST] == HOMESIX
KINDS = {'quick': 1, 'slow': 0}
def nearest(S0, need, k, rnd, most=3):
    """the lawful selections of k sixes with the fewest new ones: (number of new ones, [selection ...])"""
    X.fill(); S0 = sorted(S0)
    for new in range(max(0, k - len(S0)), most + 1):
        out = set(); C = list(itertools.combinations(S0, k - new)); rnd.shuffle(C); t0 = time.time()
        for T in C[:400]:
            q = need
            for x in T: q = X.minus(q, X.KEY[x])
            if new == 0:
                if q == (0, 0): out.add(T)
            elif new == 1: out |= {T + (x,) for x in X.OTHERS if X.KEY[x] == q and x not in T}
            elif new == 2:
                p = X.PAIRS.get(q)
                if p and not set(p) & set(T): out.add(T + p)
            else:
                for x in X.OTHERS:
                    p = X.PAIRS.get(X.minus(q, X.KEY[x]))
                    if p and x not in p and not (set(p) | {x}) & set(T): out.add(T + p + (x,))
            if len(out) > 60 or time.time() - t0 > 20: break
        if out: return new, sorted({tuple(sorted(s)) for s in out})
    return None
ROW = {i: ''.join(map(str, r)) for r, i in __import__('und').RNO.items()}
def save(f, n, st):
    """a set of rounds as the two ends (row, kind) of every six that is rung, for cool/fromends.py"""
    way, mate, home = undirected(st); E = [(FI[w], LA[w]) for w in way.values()] + ([home] if home else [])
    open(f + '.new', 'w').write(f'{n} ' + ' '.join('-'.join(f'{ROW[(e if e < 10080 else FI[at(0, e - 10080)]) // 2]}{"tT"[e % 2] if e >= 10080 else "sq"[e % 2]}' for e in p) for p in E) + '\n'); os.rename(f + '.new', f)
if __name__ == '__main__':
    TIE = float(os.environ.get('TIE', '60'))
    src, out, sec, seed, lim, small = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]); N = [int(x) for x in sys.argv[7:]]; rnd = random.Random(seed); t0 = time.time(); L = [l.strip() for l in open(src)]; log = []
    while time.time() - t0 < sec:
        todo = [n for n in N if not os.path.exists(f'{out}/{n}')]
        if not todo: break
        n = rnd.choice(todo); l = rnd.choice([l for l in L if abs(int(l.split()[0]) - n) <= 24]); st, w0, n0 = read(l); W, M, H0 = undirected(st); S0 = {BACK[x] for x in range(840) if x not in W and x != HOMESIX}; cand = []
        for (lost, h, w), names in sorted(X.ends(n).items()):
            r = nearest(S0, (h, w), lost, rnd)
            if r:
                for (k, i, k2, j) in names: cand.append((r[0], (KINDS[k], i, KINDS[k2], j), lost, r[1]))
        if not cand: continue
        m = min(c[0] for c in cand); new, way, lost, sets = rnd.choice([c for c in cand if c[0] <= m + (rnd.random() < .3)]); H = ends_of(way)
        for _ in range(2):
            R = compact(M, [rnd.choice([x for x in W if x != HOMESIX])], rnd.choice((60, 100)), rnd.choice((1, 4, 8)), 4, rnd) - {MINE[x] for x in S0} - {HOMESIX}; z = ring_und(W, M, H0, R, 0, rnd, f's{seed}', 3, drop=set())
            if z: W, M = z
        s0 = {MINE[x] for x in S0}; drop = {MINE[x] for x in rnd.choice(sets)}; lam = rnd.choice((1, 4, 8, 30)); R = {HOMESIX} | drop | s0; size = max(45, len(R)); z = None
        while size <= small:
            R = compact(M, R, size, lam, 2, rnd); z = ring_und(W, M, H and H0, R, 0, rnd, f's{seed}', 2, drop=drop, newhome=H)
            if z is not None: break
            size += 15
        log.append((n, n0, new, size))
        if size > small: continue
        while not z and size <= small + 60 and time.time() - t0 < sec:
            z = ring_und(W, M, H and H0, R, 0, rnd, f's{seed}', lim, drop=drop, newhome=H)
            if not z: size += 25; R = compact(M, R, size, lam, 2, rnd)
        if not z: continue
        st = directed(*z, H); assert len(st) == 840 - lost; a, v, c = st.get(HOMESIX, (0, 0, 0)); w = next(w for w in ways(n) if w[4] == len(st) and ((w[:2] == w[2:4]) if a == v else (a, v) == (at(w[3], w[2]), at(w[1], w[0])))); st, r = pair(st, rnd, 500); save(f'{out}/{n}.{seed}.{int(time.time() - t0)}.ends', n, st); print(seed, n, 'from', n0, 'set with', r, 'rounds, area', len(R), f'{time.time() - t0:.0f} s', flush=True); t1 = time.time()
        while r > 1 and time.time() - t1 < TIE and not os.path.exists(f'{out}/{n}'):
            p = rnd.choice(sorted(parts(st), key=len)[:-1])
            if len(p) > 60: y = rnd.randrange(len(p)); p = (p + p)[y:y + 40]
            R = window(st, rnd, len(p) + rnd.choice((10, 25, 25, 50, 90, 140)), rnd.choice((0, 3, 8)), rnd.choice((6, 12, 12, 25)), p); a, b, c = undirected(st); z = ring_und(a, b, c, R, sum(x not in st for x in R), rnd, f's{seed}', 5); q = directed(*z, c) if z else None
            if not q or len(q) != len(st): continue
            q, r2 = pair(q, rnd, 100 if r > 6 else 200)
            if r2 <= r: st, r = q, r2
        if r == 1 and not os.path.exists(f'{out}/{n}'): s = line(st, n, w); assert ring(s) == (n, True, True); open(f'{out}/{n}.{seed}.new', 'w').write(s + '\n'); os.rename(f'{out}/{n}.{seed}.new', f'{out}/{n}'); print(seed, 'TOUCH', n, flush=True)
    print(seed, 'tried (to, from, new ones, area)', log[-6:], flush=True)
