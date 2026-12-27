"""grow.py FOLDER START SEED SECONDS [TOP] : lets a true touch of Stedman Triples grow by 12 changes (two sixes) at a time.
Reads the touch FOLDER/START (one line, see ring.py). Again and again a window of sixes is taken, some of them unused, and the solver (kissat) rings the window in another way with two unused sixes fewer, while the rest of the touch stays.
What then falls into several rounds is joined by more windows (as many sixes as before) and by pairing calls differently (bend.pair). Every length reached is written to FOLDER, if it is not there yet."""
import sys, os, random, time
from bend import *
NB = [{} for _ in range(840)]
for v in range(10080):
    for u in nx[v]: NB[six[v]][six[u]] = NB[six[v]].get(six[u], 0) + 1; NB[six[u]][six[v]] = NB[six[u]].get(six[v], 0) + 1
def read(l):
    n, k, i, calls = l.split(); n, k, i = int(n), int(k), int(i); v = at(i, k); st = {}; first = v; a = None
    for q in calls: c = CALLS.index(q); st[six[v]] = (a, v, c); a = v = nx[v][c]
    m = len(calls); assert six[v] == HOMESIX; st[HOMESIX] = (v, first, CALLS.index(calls[0])); assert len(st) == m, (len(st), m)
    j = next(z for z in range(6) if ROWS[v][z] == HOME); return st, (k, i, S[v][1], j, m), n
def window(st, rnd, used, free, stretch, start=()):
    """some stretches of the touch (about 'stretch' sixes each, 'used' in all) that lie near each other, and 'free' unused sixes near them; never the six of rounds. start: sixes that are to be in it"""
    succ = {x: six[nx[v][c]] for x, (a, v, c) in st.items()}; pred = {y: x for x, y in succ.items()}; R = set(); w = {}
    def add(x):
        R.add(x); w.pop(x, None)
        for y, z in NB[x].items():
            if y not in R and y != HOMESIX: w[y] = w.get(y, 0) + z
    def run(x):
        lo = hi = x; k = rnd.randint(stretch // 2 + 1, stretch + stretch // 2); add(x)
        while k > 1:
            k -= 1
            if rnd.random() < .5: lo = pred[lo]; y = lo
            else: hi = succ[hi]; y = hi
            if y == HOMESIX: break
            if y not in R: add(y)
    for x in start:
        if x != HOMESIX: add(x)
    if not start: run(rnd.choice([x for x in st if x != HOMESIX]))
    n = len(R)
    while n < used:
        c = rnd.sample(sorted(w), min(25, len(w))); c = [y for y in c if y in st]
        if c: run(max(c, key=lambda y: w[y]))
        n = sum(x in st for x in R)
    out = [y for y in w if y not in st]; rnd.shuffle(out); out.sort(key=lambda y: -w[y] - 3 * rnd.random())
    return R | set(out[:free])
def rering(st, R, less, rnd, tag, sec):
    """ring the window R again so that 'less' fewer of its sixes stay out; None: impossible, 0: not found in time"""
    was = sum(x not in st for x in R); lost = was - less; assert lost >= 0; ex, en = [], []
    for x, (a, v, c) in st.items():
        y = six[nx[v][c]]
        if x not in R and y in R: ex.append(v)
        if x in R and y not in R: en.append(nx[v][c])
    V = [v for x in sorted(R) for v in BYSIX[x]]; no = {v: i + 1 for i, v in enumerate(V)}; nv = len(V); E = {}; cl = []; IN = {}; ens = set(en)
    for v in V + ex:
        for c, w in enumerate(nx[v]):
            if w in no or w in ens: nv += 1; E[v, c] = nv; IN.setdefault(w, []).append(nv)
    def amo(a): cl.extend([-a[x], -a[y]] for x in range(len(a)) for y in range(x))
    for v in ex: a = [E[v, c] for c in range(3) if (v, c) in E]; cl.append(a[:]); amo(a)
    for w in en: a = IN.get(w, []); cl.append(a[:]); amo(a)
    U = []
    for x in sorted(R):
        a = [no[v] for v in BYSIX[x]]
        if lost: nv += 1; U.append(nv); a.append(nv)
        cl.append(a); amo(a)
    for v in V:
        for a in ([E[v, c] for c in range(3) if (v, c) in E], IN.get(v, [])): cl.append([-no[v]] + a); cl.extend([-e, no[v]] for e in a); amo(a)
    rnd.shuffle(U); prev = {0: None}
    for x in U:
        cur = {0: None}
        for a in range(1, min(lost + 1, max(prev) + 1) + 1):
            nv += 1; cur[a] = nv; p, q = prev.get(a), prev[a - 1]; cl.append([nv, -x] + ([-q] if q else []))
            if p: cl.append([nv, -p]); cl.append([-nv, p, x]); (cl.append([-nv, p, q]) if q else None)
            else: cl.append([-nv, x]); (cl.append([-nv, q]) if q else None)
        prev = cur
    if lost + 1 in prev: cl.append([-prev[lost + 1]])
    if lost: cl.append([prev[lost]])
    if not less: old = [x for x in R if x in st]; cl.append([-no[st[x][1]] for x in rnd.sample(old, min(12, len(old)))])
    on = kissat(cl, nv, rnd, tag, sec)
    if not on: return on
    new = {x: z for x, z in st.items() if x not in R}
    for (v, c), e in E.items():
        if e in on: x = six[v]; new[x] = (new[x][0] if x not in R else v, v, c)
    assert len(new) == len(st) + less and all(new[six[nx[b][c]]][0] == nx[b][c] for a, b, c in new.values()); return new
if __name__ == '__main__':
    F, start, seed, sec = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4]); top = int(sys.argv[5]) if len(sys.argv) > 5 else 5040; rnd = random.Random(seed * 100003 + int(start)); t0 = time.time(); tag = f'g{start}.{seed}'
    st, way, n = read(open(f'{F}/{start}').read()); r = len(parts(st)); assert r == 1; goal = r; G = {}; SIZES = [(u, s) for u in (30, 60, 100, 150, 200) for s in (12, 25, 45)]; tg = time.time()
    def say(*a): print(f'{start}.{seed} {time.time() - t0:.0f} s', *a, flush=True)
    while time.time() - t0 < sec and n < top:
        # grow
        z = rnd.choice(SIZES) if rnd.random() < .3 or not G else max(G, key=lambda k: G[k][0] / G[k][1]); R = window(st, rnd, z[0], rnd.choice((4, 8, 15, 25, 40)), z[1]); t = time.time(); q = rering(st, R, 2, rnd, tag, 8) if sum(x not in st for x in R) >= 2 else None; g = G.setdefault(z, [1., 5.]); g[0] = g[0] * .95 + bool(q); g[1] = g[1] * .95 + time.time() - t
        if not q:
            if rnd.random() < .3:                       # another touch of the same length
                q = rering(st, window(st, rnd, rnd.choice((60, 100, 150)), rnd.choice((0, 5, 15)), 30), 0, rnd, tag, 4)
                if q:
                    q, r = pair(q, rnd, 150)
                    if r == 1: st = q
            continue
        new, r = pair(q, rnd, 200); t1 = time.time()
        while r > 1 and time.time() - t1 < 60:          # join
            q = rering(new, window(new, rnd, rnd.choice((40, 70, 110, 160)), rnd.choice((0, 5, 15)), rnd.choice((15, 30, 60))), 0, rnd, tag, 4)
            if q:
                q, r2 = pair(q, rnd, 150)
                if r2 <= r: new, r = q, r2
        if r > 1: continue
        st = new; n += 12; l = line(st, n, (*way[:4], len(st))); z = ring(l); assert z == (n, True, True), (n, z); f = f'{F}/{n}'
        if n % 120 < 12 or n > 4950: say(n, {k: f'{a / b:.2f}' for k, (a, b) in G.items()}, f'{time.time() - tg:.0f} s for this step')
        tg = time.time()
        if not os.path.exists(f): open(f'{f}.{seed}.new', 'w').write(l + '\n'); os.rename(f'{f}.{seed}.new', f)
    say('end at', n)
