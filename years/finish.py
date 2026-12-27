"""finish.py COVERS FOLDER SECONDS NUMBER... : one true touch of so many changes of Stedman Triples, from a set of rounds with 0, 60, 120 ... changes more (COVERS/N.cover, top60.py and climb.py).
Whole rounds of ten sixes are dropped; the others are joined by ringing windows again (grow.rering) and by pairing the calls differently (bend.pair). Writes FOLDER/NUMBER."""
import sys, os, random, time, glob
from bend import *
from grow import window, rering, NB
def finish(n, C, sec):
    rnd = random.Random(n); t0 = time.time(); have = sorted(m for m in C if m >= n and (m - n) % 60 == 0); tag = f'e{n}'; tries = 0
    if not have: return None, 0, 'no set'
    st = {}
    for q in open(f'{sys.argv[1]}/{have[0]}.cover').read().split(): a, v, c = map(int, q.split(':')); st[six[v]] = (a, v, c)
    P = [p for p in parts(st) if len(p) == 10 and HOMESIX not in p]; rnd.shuffle(P); d = (have[0] - n) // 60
    if len(P) < d: return None, 0, f'only {len(P)} rounds of ten'
    for _ in range(d):                                        # the rounds that have least to do with the rest
        p = min(P, key=lambda p: sum(NB[x].get(y, 0) for x in p for y in NB[x] if y in st)); P.remove(p)
        for x in p: del st[x]
    a, v, c = st.get(HOMESIX, (0, 0, 0)); way = next(w for w in ways(n) if w[4] == len(st) and ((w[:2] == w[2:4]) if a == v else (a, v) == (at(w[3], w[2]), at(w[1], w[0]))))
    st, r = pair(st, rnd, 800)
    while r > 1 and time.time() - t0 < sec:
        tries += 1; Q = sorted(parts(st), key=len)[:-1]; p = rnd.choice(Q[:max(1, len(Q) // 2)]) if rnd.random() < .7 else rnd.choice(Q)
        if len(p) > 60: z = rnd.randrange(len(p)); p = (p + p)[z:z + 40]
        R = window(st, rnd, len(p) + rnd.choice((10, 10, 25, 25, 50, 90, 140)), rnd.choice((0, 3, 8)), rnd.choice((6, 12, 12, 25)), p); q = rering(st, R, 0, rnd, tag, 4)
        if not q: continue
        q, r2 = pair(q, rnd, 100 if r > 6 else 200)
        if r2 <= r: st, r = q, r2
    if r > 1: return None, time.time() - t0, f'rounds {r}, windows {tries}'
    st, r = pair(st, rnd, 3000); l = line(st, n, way); z = ring(l); assert r == 1 and z == (n, True, True), (n, z); return l, time.time() - t0, f'windows {tries}'
if __name__ == '__main__':
    for n in map(int, sys.argv[4:]):
        f = f'{sys.argv[2]}/{n}'
        if os.path.exists(f): continue
        C = [int(os.path.basename(x)[:-6]) for x in glob.glob(sys.argv[1] + '/*.cover')]; l, t, log = finish(n, C, float(sys.argv[3])); print(n, 'found' if l else 'NOT FOUND', f'{t:.0f} s', log, flush=True)
        if l: open(f + '.new', 'w').write(l + '\n'); os.rename(f + '.new', f)
