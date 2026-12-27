"""chain.py COVERS FOLDER SECONDS NUMBER... : from a set of rounds COVERS/NUMBER.cover to true touches of NUMBER, NUMBER - 60, NUMBER - 120 ... changes.
All rounds of ten sixes are taken out and the others joined into one touch. Then the rounds of ten come back one by one, each is joined, and each time the touch has 60 changes more. FOLDER/N is written if it is not there yet."""
import sys, os, random, time
from bend import *
from grow import window, rering
def load(f):
    st = {}
    for q in open(f).read().split(): a, v, c = map(int, q.split(':')); st[six[v]] = (a, v, c)
    return st
def joined(st, rnd, tag, sec):
    t0 = time.time(); st, r = pair(st, rnd, 600)
    while r > 1 and time.time() - t0 < sec:
        Q = sorted(parts(st), key=len)[:-1]; p = rnd.choice(Q[:max(1, len(Q) // 2)]) if rnd.random() < .7 else rnd.choice(Q)
        if len(p) > 60: z = rnd.randrange(len(p)); p = (p + p)[z:z + 40]
        R = window(st, rnd, len(p) + rnd.choice((6, 10, 15, 25, 25, 50)), 0, rnd.choice((8, 12, 18)), p); q = rering(st, R, 0, rnd, tag, 4)
        if q:
            q, r2 = pair(q, rnd, 60 if r > 6 else 150)
            if r2 <= r: st, r = q, r2
    return st, r
if __name__ == '__main__':
    C, F, sec, low = sys.argv[1], sys.argv[2], float(sys.argv[3]), 1980; from grow import NB
    for top in map(int, sys.argv[4:]):
        st = load(f'{C}/{top}.cover'); rnd = random.Random(top); t0 = time.time(); tag = f'k{top}'; a, v, c = st.get(HOMESIX, (0, 0, 0)); way = next(w for w in ways(top) if w[4] == len(st) and ((w[:2] == w[2:4]) if a == v else (a, v) == (at(w[3], w[2]), at(w[1], w[0]))))
        out = [p for p in parts(st) if len(p) == 10 and HOMESIX not in p]; full = st; gone = {x for p in out for x in p}; st = {x: y for x, y in st.items() if x not in gone}
        near = lambda p: sum(NB[x].get(y, 0) for x in p for y in NB[x] if y in st)
        while out and len(st) < 200: out.sort(key=near); p = out.pop(); st.update({x: full[x] for x in p})
        n = top - 60 * len(out); start = len(parts(st)); st, r = joined(st, rnd, tag, 150); t1 = time.time() - t0; print(top, 'core', n, 'rounds', start, 'to', r, f'{t1:.0f} s', flush=True); made = new = bad = 0
        while r == 1:
            if not bad: made += 1
            if not bad and not os.path.exists(f'{F}/{n}'): new += 1; q, _ = pair(st, rnd, 400); l = line(q, n, (*way[:4], len(st))); z = ring(l); assert z == (n, True, True), (n, z); open(f'{F}/{n}.{top}.new', 'w').write(l + '\n'); os.rename(f'{F}/{n}.{top}.new', f'{F}/{n}')
            if not out or time.time() - t0 > sec or bad > 25: break
            out.sort(key=near); p = out.pop(rnd.randrange(max(0, len(out) - 1 - 3 * bad), len(out))); q = dict(st); q.update({x: full[x] for x in p}); q, r2 = joined(q, rnd, tag, 12)
            if r2 == 1: st = q; n += 60; bad = 0
            else: out.append(p); bad += 1
            if made % 10 == 0 and not bad: print(top, n, f'{time.time() - t0:.0f} s', flush=True)
        print(top, f'core {t1:.0f} s, all {time.time() - t0:.0f} s, touches {made}, new {new}, last {n}, rounds {r}, left {len(out)}', flush=True)
