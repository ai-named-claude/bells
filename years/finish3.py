"""finish3.py FOLDERS OUT SECONDS SEED LIST : touches for all numbers of the file LIST that a set of rounds in one of the FOLDERS (a,b,c) can give: n, or n + 60, n + 120 ... changes, of which whole rounds of ten sixes are dropped (finish.py). Joined as in finish2.py."""
import sys, os, random, time, glob
from bend import *
from grow import window, NB
from chain import load
from und import undirected, directed, ring_und
def one(st, n, rnd, sec, tag, stop):
    a, v, c = st.get(HOMESIX, (0, 0, 0)); way = next((w for w in ways(n) if w[4] == len(st) and ((w[:2] == w[2:4]) if a == v else (a, v) == (at(w[3], w[2]), at(w[1], w[0])))), None); t0 = time.time()
    if not way: return None
    st, r = pair(st, rnd, 800)
    while r > 1 and time.time() - t0 < sec and not stop():
        Q = sorted(parts(st), key=len)[:-1]; p = rnd.choice(Q[:max(1, len(Q) // 2)]) if rnd.random() < .7 else rnd.choice(Q)
        if len(p) > 60: z = rnd.randrange(len(p)); p = (p + p)[z:z + 40]
        R = window(st, rnd, len(p) + rnd.choice((10, 25, 25, 50, 90, 140)), rnd.choice((0, 3, 8)), rnd.choice((6, 12, 12, 25)), p); W, M, H = undirected(st); z = ring_und(W, M, H, R, sum(x not in st for x in R), rnd, tag, 5)
        q = directed(*z, H) if z else None
        if not q or len(q) != len(st): continue
        q, r2 = pair(q, rnd, 100 if r > 6 else 200)
        if r2 <= r: st, r = q, r2
    if r > 1: return None
    st, r = pair(st, rnd, 3000); l = line(st, n, way); assert r == 1 and ring(l) == (n, True, True), n; return l
if __name__ == '__main__':
    F, out, sec, seed, NEED = sys.argv[1].split(','), sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), [int(x) for x in open(sys.argv[5]).read().split()]; rnd = random.Random(seed); t0 = time.time(); got = []; bad = {}
    while time.time() - t0 < sec:
        C = {}
        for f in F:
            for x in glob.glob(f + '/*.cover'): C.setdefault(int(os.path.basename(x).split('.')[0]), []).append(x)
        N = [n for n in NEED if not os.path.exists(f'{out}/{n}') and bad.get(n, 0) < 4 and any(n + 60 * d in C for d in range(14))]
        if not N: time.sleep(20); continue
        n = rnd.choice(N); D = [d for d in range(14) if n + 60 * d in C]; done = False
        for d in D[:4]:
            st = load(rnd.choice(C[n + 60 * d])); st, _ = pair(st, rnd, 30) if rnd.random() < .3 else (st, 0); P = [p for p in parts(st) if len(p) == 10 and HOMESIX not in p]; rnd.shuffle(P)
            if len(P) < d: continue
            for _ in range(d):
                p = min(P, key=lambda p: sum(NB[x].get(y, 0) for x in p for y in NB[x] if y in st)); P.remove(p)
                for x in p: del st[x]
            l = one(st, n, rnd, 200, f'g{seed}', lambda: os.path.exists(f'{out}/{n}'))
            if l: open(f'{out}/{n}.{seed}.new', 'w').write(l + '\n'); os.rename(f'{out}/{n}.{seed}.new', f'{out}/{n}'); got.append(n); done = True; break
        if not done: bad[n] = bad.get(n, 0) + 1
    print(seed, 'touches', len(got), got, 'given up', sorted(bad), flush=True)
