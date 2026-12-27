"""climb.py FOLDER NUMBER SECONDS : from the set of rounds FOLDER/NUMBER.cover (top60.py) to sets with more sixes, with the same beginning and end: one large area with all the unused sixes is rung again with 10 (or 8, 6, 4, 2) fewer of them. Each set is written to FOLDER."""
import sys, os, random, time
from bend import *
from fill import ring_exact
F, n, sec = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); rnd = random.Random(n); t0 = time.time(); st = {}; log = []
for q in open(f'{F}/{n}.cover').read().split(): a, v, c = map(int, q.split(':')); st[six[v]] = (a, v, c)
a, v, c = st.get(HOMESIX, (0, 0, 0)); home = (a, v) if a != v else None; first = n; fails = 0; m0 = len(st)
while time.time() - t0 < sec:
    lost = 840 - len(st); less = rnd.choice((10, 10, 10, 8, 6, 4, 2)) if fails > 2 else 10
    if less >= lost: less = 2
    if lost < 2: break
    P = parts(st); rnd.shuffle(P); P.sort(key=lambda p: not home or HOMESIX not in p); size = rnd.choice((250, 300, 350, 400)); R = {x for x in range(840) if x not in st}
    for p in P:
        if len(R) + len(p) <= size: R |= set(p)
    if home and HOMESIX not in R: h = next(p for p in P if HOMESIX in p); R |= set(h)
    q = ring_exact(R, home, lost - less, rnd, f'c{first}', 60)
    if not q: fails += 1; continue
    st = {x: y for x, y in st.items() if x not in R}; st.update(q); fails = 0; n = first + 6 * (len(st) - m0); log.append(f'{n}({time.time() - t0:.0f})')
    if not os.path.exists(f'{F}/{n}.cover'): open(f'{F}/{n}.cover', 'w').write(' '.join(f'{a}:{v}:{c}' for x, (a, v, c) in sorted(st.items())))
print(first, 'up to', n, *log, 'fails', fails, 'rounds', len(parts(st)), flush=True)
