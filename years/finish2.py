"""finish2.py COVER FOLDER SECONDS SEED : one true touch from one set of rounds (N.cover), as finish.py, but windows are rung again with the formula without directions (und.py). Writes FOLDER/N as soon as one process has it."""
import sys, os, random, time
from bend import *
from grow import window
from chain import load
from und import undirected, directed, ring_und
if __name__ == '__main__':
    src, F, sec, seed = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]); n = int(os.path.basename(src).split('.')[0]); rnd = random.Random(seed * 7919 + n); t0 = time.time(); st = load(src); f = f'{F}/{n}'; tries = 0
    a, v, c = st.get(HOMESIX, (0, 0, 0)); way = next(w for w in ways(n) if w[4] == len(st) and ((w[:2] == w[2:4]) if a == v else (a, v) == (at(w[3], w[2]), at(w[1], w[0]))))
    st, r = pair(st, rnd, 800); log = [r]
    while r > 1 and time.time() - t0 < sec and not os.path.exists(f):
        tries += 1; Q = sorted(parts(st), key=len)[:-1]; p = rnd.choice(Q[:max(1, len(Q) // 2)]) if rnd.random() < .7 else rnd.choice(Q)
        if len(p) > 60: z = rnd.randrange(len(p)); p = (p + p)[z:z + 40]
        R = window(st, rnd, len(p) + rnd.choice((10, 25, 25, 50, 90, 140)), rnd.choice((0, 3, 8)), rnd.choice((6, 12, 12, 25)), p); W, M, H = undirected(st); z = ring_und(W, M, H, R, sum(x not in st for x in R), rnd, f'n{n}.{seed}', 5)
        if not z: continue
        q = directed(*z, H)
        if len(q) != len(st): continue
        q, r2 = pair(q, rnd, 100 if r > 6 else 200)
        if r2 <= r:
            if r2 < r: log.append(r2)
            st, r = q, r2
    if r == 1 and not os.path.exists(f): st, r = pair(st, rnd, 3000); l = line(st, n, way); z = ring(l); assert r == 1 and z == (n, True, True), (n, z); open(f'{f}.{seed}.new', 'w').write(l + '\n'); os.rename(f'{f}.{seed}.new', f); print(n, 'ONE TOUCH', end=' ')
    print(n, seed, 'rounds', log, f'{time.time() - t0:.0f} s', 'windows', tries, flush=True)
