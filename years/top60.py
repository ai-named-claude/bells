"""top60.py COVER FOLDER SECONDS NUMBER... : for each number of changes a set of rounds of Stedman Triples with the beginning and the end that a touch of so many changes has at the six of rounds, and with the right number of sixes.
Starts from a cover of all 840 sixes by many short rounds and changes one large area of it, in which all the sixes that stay out are to be (fill.ring_exact). Writes FOLDER/NUMBER.cover ('in:out:call' for each six used)."""
import sys, os, random, time
from bend import *
from fill import ring_exact
if __name__ == '__main__':
    base = {}
    for q in open(sys.argv[1]).read().split(): v, c = map(int, q.split(':')); base[six[v]] = (v, v, c)
    F, sec = sys.argv[2], float(sys.argv[3])
    for n in map(int, sys.argv[4:]):
        if os.path.exists(f'{F}/{n}.cover'): continue
        rnd = random.Random(n); t0 = time.time(); log = {}; W = [w for w in ways(n) if w[4] <= 840]; done = False
        while time.time() - t0 < sec and not done:
            way = k, i, k2, j, m = rnd.choice(W); want = 840 - m; closed = (k, i) == (k2, j); home = None if closed else (at(j, k2), at(i, k)); P = parts(base); rnd.shuffle(P); P.sort(key=lambda p: HOMESIX not in p); R = set(); size = rnd.choice((250, 300, 350, 400))
            for p in P:
                if len(R) + len(p) <= size: R |= set(p)
            q = ring_exact(R, home, want, rnd, f't{n}', 90); z = f'{k}{i}{k2}{j} {size} ' + ('yes' if q else 'no' if q is None else 'late'); log[z] = log.get(z, 0) + 1
            if q: st = {x: y for x, y in base.items() if x not in R}; st.update(q); assert len(st) == m; open(f'{F}/{n}.cover', 'w').write(' '.join(f'{a}:{v}:{c}' for x, (a, v, c) in sorted(st.items()))); done = True
        print(n, 'found' if done else 'NOT FOUND', f'{time.time() - t0:.0f} s, rounds', len(parts(st)) if done else '-', log, flush=True)
