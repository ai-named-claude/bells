"""fixed2.py COVERS SETS FOLDER SECONDS SEED LIMIT SIZES [NUMBER,NUMBER...] : straight at the open lengths. The sixes that stay out are one of the sets that the two laws allow (near.cpp, complete lists up to six sixes); the area around them, round the six of rounds
and round the sixes that are out now is rung again with the formula without directions. COVERS: sets of 834 or 840 sixes (renamed at random, their six of rounds is like all others). When an area is impossible at once, it is made larger, step by step."""
import sys, os, random, time, glob
from bend import *
from ends import base, renamed, area, NB
from und import undirected, directed, ring_und, FI, LA
from climb5 import save
from climb4 import OPEN
def more(st, R, size, stretch, rnd):
    """R with more stretches of rounds near it"""
    R = set(R); succ = {x: six[nx[v][c]] for x, (a, v, c) in st.items()}
    while len(R) < size:
        w = {}
        for x in R:
            for y, z in NB[x].items():
                if y not in R: w[y] = w.get(y, 0) + z
        x = max(rnd.sample(sorted(w), min(25, len(w))), key=lambda y: w[y])
        for _ in range(rnd.randint(stretch // 2 + 1, stretch + stretch // 2)): R.add(x); x = succ[x]
    return R
def allowed(SE):
    A = {}
    for f in os.listdir(SE):
        name, l = f.rsplit('.', 1); top, w = name.split(':'); l = int(l); q = [set(map(int, x.split())) for x in open(f'{SE}/{f}')]; assert q and all(len(x) == l and HOMESIX not in x for x in q)
        if w != '1313': A.setdefault(int(top) - 12 * (l // 2), []).append((tuple(map(int, w)), l, q))
    return A
if __name__ == '__main__':
    F, SE, out, sec, seed, lim = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]); SIZES = [int(x) for x in sys.argv[7].split(',')]; A = allowed(SE); want = [int(x) for x in sys.argv[8].split(',')] if len(sys.argv) > 8 else OPEN
    N = [n for n in want if n in A]; rnd = random.Random(seed); t0 = time.time(); log = {}; found = []; B = [base(f) for f in sorted(glob.glob(F + '/*.cover'))]; assert B and N
    if seed % 100 == 1: print('numbers', {n: [(w, l, len(q)) for w, l, q in A[n]] for n in N}, flush=True)
    while time.time() - t0 < sec:
        n = rnd.choice(N); (k, i, k2, j), l, q = rnd.choice(A[n]); assert any(z == (k, i, k2, j, 840 - l) for z in ways(n)), n; p = list(HOME); rnd.shuffle(p); st = renamed(rnd.choice(B), p)
        if HOMESIX not in st: continue
        S0 = {x for x in range(840) if x not in st}; near = {HOMESIX} | S0
        drop = max((rnd.choice(q) for _ in range(60)), key=lambda s: len(s & S0) + .15 * sum(NB[x].get(y, 0) for x in s for y in near) + rnd.random()); w, mt, h = undirected(st); H = (FI[at(j, k2)], LA[at(i, k)]); R = set(); stretch = rnd.choice((4, 8, 16))
        for size in SIZES:                                                             # larger and larger while the answer is a quick no
            R = area(st, size, stretch, rnd, [HOMESIX] + sorted(drop | S0)) if not R else more(st, R, size, stretch, rnd)
            t = time.time(); z = ring_und(w, mt, h, R, 0, rnd, f'y{seed}', lim, drop=drop, newhome=H); g = log.setdefault((l, len(R) // 50 * 50, 'yes' if z else 'no' if z is None else 'late'), [0, 0.]); g[0] += 1; g[1] += time.time() - t
            if z or z == 0: break
        if not z: continue
        new = directed(*z, H); assert len(new) == 840 - l and not drop & set(new); found.append(n); save(out, n, new, seed); print(seed, n, 'FOUND', f'{time.time() - t0:.0f} s, area {len(R)}', flush=True); N = [x for x in N if x != n] or N
    print(seed, 'found', found, {f'{a} {s} {b}': (x, round(y)) for (a, s, b), (x, y) in sorted(log.items())}, flush=True)
