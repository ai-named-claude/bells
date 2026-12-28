"""climb6.py FOLDER SECONDS SEED LIMIT LOW HIGH [COVERS] : sets of rounds with more and more sixes, as climb5.py, with compact areas (und.compact), and with the formula without directions (und.py), which finds more and faster.
Starts from the sets in FOLDER whose ends lead to an open length (between LOW and HIGH), or, with COVERS, now and then from a cover of 834 sixes with new ends (as ends.py)."""
import sys, os, random, time, glob
from bend import *
from chain import load
from ends import area, base, renamed
from climb4 import OPEN
from und import undirected, directed, ring_und, compact, FI, LA
def names(F): return [int(x[:-6]) for x in os.listdir(F) if x.endswith('.cover')]
def save(F, n, st, seed):
    if not os.path.exists(f'{F}/{n}.cover'): g = f'{F}/{n}.cover.{seed}.new'; open(g, 'w').write(' '.join(f'{a}:{v}:{c}' for x, (a, v, c) in sorted(st.items()))); os.rename(g, f'{F}/{n}.cover')
def pick(F, rnd, low, high):
    T = {}
    for n in names(F):
        if low <= n <= high and any(o % 12 == n % 12 and o > n for o in OPEN): T.setdefault(n % 12, []).append(n)
    W = sorted((min(o for o in OPEN if o % 12 == r and o > max(q)) - max(q), max(q)) for r, q in T.items() if any(o % 12 == r and o > max(q) for o in OPEN)); return rnd.choices([n for _, n in W], [1 / (1 + i) for i in range(len(W))])[0]
if __name__ == '__main__':
    F, sec, seed, lim, low, high = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]); rnd = random.Random(seed); t0 = time.time()
    while time.time() - t0 < sec:
        n = first = pick(F, rnd, low, high); st = load(f'{F}/{n}.cover'); t1 = last = time.time(); C = {}
        while time.time() - last < 700 and time.time() - t0 < sec and len(st) < 840:
            out = [x for x in range(840) if x not in st]; up = rnd.random() < .65; W, M, H = undirected(st); lam = rnd.choice((1, 4, 8, 8, 30)); less = 0
            if up: less = 2; size = rnd.choice((150, 180, 210, 240, 270, 300)); R = compact(M, [HOMESIX] + out, size, lam, 2, rnd)
            else: size = rnd.choice((120, 160, 200)); R = compact(M, rnd.sample(out, min(len(out), rnd.randint(1, 8))) + rnd.sample(range(840), rnd.randint(0, 3)), size, lam, 4, rnd)
            most = sum(x not in st for x in R) - less; t = time.time(); q = ring_und(W, M, H, R, most, rnd, f'v{seed}', rnd.choice((lim // 2, lim, 2 * lim)) if up else 6)
            z = C.setdefault((less, size, 'yes' if q else 'no' if q is None else 'late'), [0, 0.]); z[0] += 1; z[1] += time.time() - t
            if not q: continue
            new = directed(*q, H); got = len(new) - len(st); assert got >= less and got % 2 == 0; st = new
            if got: n += 6 * got; last = time.time(); save(F, n, st, seed)
        print(first, seed, 'up to', n, 'unused', 840 - len(st), f'{time.time() - t1:.0f} s', {f'+{a} {s} {b}': (x, round(y)) for (a, s, b), (x, y) in sorted(C.items())}, flush=True)
