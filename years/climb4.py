"""climb4.py FOLDER SECONDS SEED LIMIT LOW : from the highest sets of rounds in FOLDER upwards, two sixes at a time, with areas made of stretches of rounds (ends.area), so that sets with a few very long rounds can be used too.
An area for a step up holds the six of rounds and all unused sixes. Between two such steps other areas are rung again with as many sixes as before, so that others stay out. Prefers sets that are near an open length."""
import sys, os, random, time
from bend import *
from chain import load
from ends import area, rering_ends, CLOSED
from grow import rering
OPEN = [5000, 5001, 5002, 5003, 5006, 5007, 5009, 5010, 5012, 5014, 5016, 5018, 5022]
def pick(F, rnd, low):
    """a set whose ends (the number modulo 12) lead to an open length; the higher the likelier"""
    T = {}
    for x in os.listdir(F):
        if x.endswith('.cover'): n = int(x[:-6]); T[n % 12] = max(T.get(n % 12, 0), n)
    W = sorted((min(o for o in OPEN if o % 12 == r and o > n) - n, n) for r, n in T.items() if n >= low and any(o % 12 == r and o > n for o in OPEN)); return rnd.choices([n for _, n in W], [1 / (1 + i) for i in range(len(W))])[0]
if __name__ == '__main__':
    F, sec, seed, lim, low = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]); rnd = random.Random(seed); t0 = time.time()
    while time.time() - t0 < sec:
        n = first = pick(F, rnd, low); st = load(f'{F}/{n}.cover'); home = (st[HOMESIX][0], st[HOMESIX][1]); t1 = last = time.time(); C = {}
        while time.time() - last < 900 and time.time() - t0 < sec and len(st) < 840:
            out = [x for x in range(840) if x not in st]; up = rnd.random() < .6; stretch = rnd.choice((4, 8, 16, 30))
            if up: size = rnd.choice((250, 300, 350, 400, 450)); R = area(st, size, stretch, rnd, [HOMESIX] + out); less = 2
            else: size = rnd.choice((150, 200, 250)); R = area(st, size, stretch, rnd, rnd.sample(out, min(len(out), rnd.randint(1, 6)))); less = 0
            lost = sum(x not in st for x in R) - less; t = time.time(); assert lost >= 0
            if HOMESIX in R: new = rering_ends(st, R, home, lost, rnd, f'k{seed}', lim if up else 8)
            else: new = rering(st, R, 0, rnd, f'k{seed}', 8)
            z = C.setdefault((less, size, 'yes' if new else 'no' if new is None else 'late'), [0, 0.]); z[0] += 1; z[1] += time.time() - t
            if not new: continue
            assert len(new) == len(st) + less; st = new
            if less:
                n += 6 * less; last = time.time()
                if not os.path.exists(f'{F}/{n}.cover'): open(f'{F}/{n}.cover.{seed}.new', 'w').write(' '.join(f'{a}:{v}:{c}' for x, (a, v, c) in sorted(st.items()))); os.rename(f'{F}/{n}.cover.{seed}.new', f'{F}/{n}.cover')
        print(first, seed, 'up to', n, 'unused', 840 - len(st), f'{time.time() - t1:.0f} s', {f'+{a} {s} {b}': (x, round(y)) for (a, s, b), (x, y) in sorted(C.items())}, flush=True)
