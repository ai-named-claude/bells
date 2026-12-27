"""harvest.py COVERS FOLDER SECONDS LOW NUMBER... : like finish.py, but keeps what passes by. The rounds of COVERS/NUMBER.cover are joined, and at any moment the round with the six of rounds in it is a true touch by itself (without such a six in the middle: every round is).
Each length from LOW on that is not in FOLDER yet is written there. When few rounds are left, the search wanders on between one round and several, and so passes through many lengths."""
import sys, os, random, time
from bend import *
from grow import window, rering
from chain import load
def closed(p, st, n):                       # a round by itself, with the usual start if it has a quick six
    return line({x: st[x] for x in p}, n, (0, 0, 0, 0, len(p))) if any(S[st[x][1]][1] == 1 for x in p) else None
if __name__ == '__main__':
    C, F, sec, low = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4])
    for top in map(int, sys.argv[5:]):
        st = load(f'{C}/{top}.cover'); rnd = random.Random(top * 7 + int(time.time()) % 1000); t0 = time.time(); tag = f'h{top}'; a, v, c = st.get(HOMESIX, (0, 0, 0)); way = next(w for w in ways(top) if w[4] == len(st) and ((w[:2] == w[2:4]) if a == v else (a, v) == (at(w[3], w[2]), at(w[1], w[0])))); off = top - 6 * len(st); bent = a != v; new = []; tries = 0; best = 0
        def keep(P, st):
            global best
            for p in P:
                n = 6 * len(p) + off
                if bent and HOMESIX not in p: continue
                best = max(best, n)
                if n < low or os.path.exists(f'{F}/{n}'): continue
                l = line({x: st[x] for x in p}, n, (*way[:4], len(p))) if bent else closed(p, st, n); z = ring(l); assert z == (n, True, True), (n, z, bent)
                open(f'{F}/{n}.h{top}.new', 'w').write(l + '\n'); os.rename(f'{F}/{n}.h{top}.new', f'{F}/{n}'); new.append(n)
        st, r = pair(st, rnd, 600); wild = 1
        while time.time() - t0 < sec:
            tries += 1; Q = sorted(parts(st), key=len); keep(Q[-2:] if not bent else Q, st)
            if tries % 40 == 0: wild = rnd.choice((1, 2, 3, 5, 8))
            Q = Q[:-1] or Q; p = rnd.choice(Q[:max(1, len(Q) // 2)]) if rnd.random() < .7 else rnd.choice(Q)
            if len(p) > 60: z = rnd.randrange(len(p)); p = (p + p)[z:z + 40]
            q = rering(st, window(st, rnd, len(p) + rnd.choice((10, 10, 25, 25, 50, 90)), rnd.choice((0, 3, 8)), rnd.choice((6, 12, 12, 25)), p), 0, rnd, tag, 4)
            if not q: continue
            q, r2 = pair(q, rnd, 60 if r > 6 else 120)
            if r2 <= max(r, wild): st, r = q, r2
        print(top, 'windows', tries, 'longest', best, 'new', len(new), sorted(new)[:4], sorted(new)[-3:], flush=True)
