"""fill.py COVER FOLDER SECONDS NUMBER... : true touches of Stedman Triples of these numbers of changes, for numbers that are not very near 5040.
Starts from a cover (rounds that use every six once, many short ones). Whole rounds are dropped, and in an area of about 170 sixes round the six of rounds the solver (kissat) rings the rest in another way, with the beginning and the end that the number asks for and with exactly as many sixes left out as are still to go.
Then the rounds are joined as in bend.py. Writes FOLDER/NUMBER, one line as in ring.py."""
import sys, os, random, time
import bend; from bend import *
def ring_exact(R, home, lost, rnd, tag, sec):
    """as bend.ring_area, but exactly 'lost' sixes of R stay out"""
    V = [v for x in sorted(R) for v in BYSIX[x]]; no = {v: i + 1 for i, v in enumerate(V)}; nv = len(V); E = {}; cl = []; h = HOMESIX if home else -1
    for v in V:
        if six[v] == h and v != home[1]: continue
        for c, w in enumerate(nx[v]):
            if w in no and not (six[w] == h and w != home[0]): nv += 1; E[v, c] = nv
    def one(a): cl.append(a); cl.extend([-a[x], -a[y]] for x in range(len(a)) for y in range(x))
    U = []
    for x in sorted(R):
        if x == h: continue
        nv += 1; U.append(nv); one([no[v] for v in BYSIX[x]] + [nv])
    IN = {}
    for (u, c), e in E.items(): IN.setdefault(nx[u][c], []).append(e)
    for v in V:
        o, i = [E[v, c] for c in range(3) if (v, c) in E], IN.get(v, [])
        if six[v] == h:
            if v == home[1]: one(o)
            if v == home[0]: one(i)
            continue
        for a in (o, i): cl.append([-no[v]] + a); cl.extend([-e, no[v]] for e in a); cl.extend([-a[x], -a[y]] for x in range(len(a)) for y in range(x))
    rnd.shuffle(U); prev = {0: None}                         # cur[a]: at least a of the first ones stay out; both ways
    for x in U:
        cur = {0: None}
        for a in range(1, min(lost + 1, max(prev) + 1) + 1):
            nv += 1; cur[a] = nv; p, q = prev.get(a), prev[a - 1]            # q None: true
            cl.append([nv, -x] + ([-q] if q else []));
            if p: cl.append([nv, -p]); cl.append([-nv, p, x]); (cl.append([-nv, p, q]) if q else None)
            else: cl.append([-nv, x]); (cl.append([-nv, q]) if q else None)
        prev = cur
    if lost + 1 in prev: cl.append([-prev[lost + 1]])
    if lost: cl.append([prev[lost]])
    on = kissat(cl, nv, rnd, tag, sec)
    if not on: return on
    out = {}
    for (v, c), e in E.items():
        if e in on: x = six[v]; assert x not in out; out[x] = (home[0] if x == h else v, v, c)
    assert all(out[six[nx[b][c]]][0] == nx[b][c] for a, b, c in out.values()) and len(out) == len(R) - lost; return out
KEEP = (8, 15, 25, 40, 60)
def make(n, base, seed, sec):
    rnd = random.Random(seed * 10007 + n); t0 = time.time(); tag = f'f{n}.{seed}'; W = [w for w in ways(n) if w[4] <= 840]; log = {}
    while time.time() - t0 < sec:
        way = k, i, k2, j, m = rnd.choice(W); want = 840 - m; closed = (k, i) == (k2, j); home = None if closed else (at(j, k2), at(i, k)); st = dict(base); P = parts(st); rnd.shuffle(P); hp = [p for p in P if HOMESIX in p][0]; P.remove(hp)
        keep = rnd.choice(KEEP); size = 130 + 4 * keep if keep < 40 else 300
        while P and want >= keep + len(P[-1]):
            p = P.pop(); want -= len(p)
            for x in p: del st[x]
        R = set(hp)
        for p in P:
            if len(R) < size: R |= set(p)
        q = ring_exact(R, home, want, rnd, tag, 25); z = f'{"yes" if q else "no" if q is None else "late"} {want // 10 * 10} of {len(R) // 50 * 50}'; log[z] = log.get(z, 0) + 1
        if not q: continue
        st = {x: z for x, z in st.items() if x not in R}; st.update(q); assert len(st) == m
        st, r = pair(st, rnd, 1500); idle = 0
        while r > 1 and time.time() - t0 < sec and idle < 60:
            P = parts(st); rnd.shuffle(P); most = rnd.choice((100, 200, 330)); R = set()
            for p in P:
                if len(R) + len(p) <= most: R |= set(p)
            idle += 1
            if len(R) < 20: continue
            q = ring_area(R, home if HOMESIX in R else None, 0, rnd, tag, 6, st)
            if q:
                new = dict(st); new.update(q); new, r2 = pair(new, rnd, 300)
                if r2 < r: idle = 0
                if r2 <= r: st, r = new, r2
        log[f'rounds {r}'] = log.get(f'rounds {r}', 0) + 1
        if r == 1:
            st, r = pair(st, rnd, 6000); l = line(st, n, way); z = ring(l); assert z == (n, True, True), (n, z); return l, time.time() - t0, log
    return None, time.time() - t0, log
if __name__ == '__main__':
    st = {}
    for q in open(sys.argv[1]).read().split(): v, c = map(int, q.split(':')); st[six[v]] = (v, v, c)
    for n in map(int, sys.argv[4:]):
        f = f'{sys.argv[2]}/{n}'
        if os.path.exists(f): continue
        l, t, log = make(n, st, 1, float(sys.argv[3])); print(n, 'found' if l else 'NOT FOUND', f'{t:.0f} s', log, flush=True)
        if l: open(f + '.new', 'w').write(l + '\n'); os.rename(f + '.new', f)
