"""climb2.py FOLDER NUMBER SECONDS SEED [LESS] : as climb.py, from FOLDER/NUMBER.cover upwards, but between two attempts to use more sixes it rings other areas again with as many sixes as before, so that other sixes stay out, and it takes those near each other.
An area is made of whole rounds, or of stretches of rounds whose ends stay (grow.rering), and holds all or many of the unused sixes. Each new number of sixes is written to FOLDER (never over an older one)."""
import sys, os, random, time
from bend import *
from fill import ring_exact
from grow import rering, NB
from chain import load
F, first, sec, seed = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]); rnd = random.Random(first * 31 + seed); t0 = time.time(); st = load(f'{F}/{first}.cover'); n = first; m0 = len(st); a, v, c = st.get(HOMESIX, (0, 0, 0)); home = (a, v) if a != v else None; log = []; C = {}; tag = f'u{first}.{seed}'; last = t0
def area(size, all_out):
    """whole rounds, those that touch the unused sixes most; with all or some of the unused ones"""
    out = [x for x in range(840) if x not in st]; R = set(out) if all_out else set(rnd.sample(out, min(len(out), rnd.randint(2, 8)))); P = parts(st); near = {}
    for x in R:
        for y, z in NB[x].items(): near[y] = near.get(y, 0) + z
    P.sort(key=lambda p: (not home or HOMESIX not in p, -sum(near.get(x, 0) for x in p) / len(p) * rnd.uniform(.4, 1.6)))
    for p in P:
        if len(R) + len(p) <= size: R |= set(p)
    return R
while time.time() - t0 < sec and len(st) < 840:
    lost = 840 - len(st); up = rnd.random() < .5; size = rnd.choice((150, 190, 230, 270, 320)) if up else rnd.choice((120, 200, 280)); less = 0
    if up:
        less = rnd.choice((2, 2, 4, 10)) if lost > 24 else rnd.choice((2, 2, 4)) if lost > 6 else 2
        if less > lost - 0: less = lost
    R = area(size, up); was = sum(x not in st for x in R)
    if home and HOMESIX not in R or was < less: continue
    t = time.time(); q = ring_exact(R, home, was - less, rnd, tag, 9 if up else 5); k = (up and less, size, 'yes' if q else 'no' if q is None else 'late'); z = C.setdefault(k, [0, 0.]); z[0] += 1; z[1] += time.time() - t
    if not q: continue
    new = {x: y for x, y in st.items() if x not in R}; new.update(q)
    if len(parts(new)) < 25 and not less: continue                 # many short rounds make good areas
    st = new; assert len(st) == 840 - lost + less
    if less:
        n = first + 6 * (len(st) - m0); log.append(f'{n}({time.time() - t0:.0f})'); last = time.time()
        if not os.path.exists(f'{F}/{n}.cover'): open(f'{F}/{n}.cover.{seed}.new', 'w').write(' '.join(f'{a}:{v}:{c}' for x, (a, v, c) in sorted(st.items()))); os.rename(f'{F}/{n}.cover.{seed}.new', f'{F}/{n}.cover')
print(first, seed, 'up to', n, 'unused', 840 - len(st), *log[-6:], 'rounds', len(parts(st)), {f'+{k[0]} {k[1]} {k[2]}': (z[0], round(z[1])) for k, z in sorted(C.items(), key=str)}, flush=True)
