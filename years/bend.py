"""bend.py COVER N WAY OUT SEED SECONDS : a true touch of N changes of Stedman Triples, for N near 5040.
COVER is a set of rounds that use every six once (from back.py). It is changed step by step: some rounds are taken, with at most about 400 sixes together, and the SAT solver (kissat) rings these sixes in another way,
 1. so that the six of rounds is entered and left as a touch of N changes needs it (WAY: which of stedman.ways(N)), and as many sixes stay out as N asks for. The sets of sixes that may stay out are read from the folder SETS (near.cpp);
 2. so that there are fewer and fewer rounds, until one is left, which is the touch.
In between the calls are paired in other ways at the junctions (see join.py). A six of the cover is kept as (state in which it is entered, state in which it is left, call); the two are the same but for the six of rounds."""
import sys, random, subprocess, time, os
from stedman import *
from join import pairings
HOMESIX = six[at(3, 1)]
def kissat(cl, nv, rnd, tag, sec):
    perm = list(range(1, nv + 1)); rnd.shuffle(perm); cl = cl[:]; rnd.shuffle(cl); f = f'/tmp/{tag}.{os.getpid()}.cnf'
    with open(f, 'w') as o: o.write(f'p cnf {nv} {len(cl)}\n' + ''.join(' '.join(str(perm[abs(x) - 1] * (1 if x > 0 else -1)) for x in c) + ' 0\n' for c in cl))
    q = subprocess.run(['kissat', '-q', f'--time={max(1, int(sec))}', f'--seed={rnd.randrange(10**6)}', f], capture_output=True, text=True); r = q.stdout; assert q.returncode in (0, 10, 20) and 'error' not in q.stderr, q.stderr
    if 's SATISFIABLE' not in r: return None if 's UNSATISFIABLE' in r else 0
    on = {int(x) for l in r.splitlines() if l[0] == 'v' for x in l.split()[1:] if int(x) > 0}; return {i + 1 for i in range(nv) if perm[i] in on}
BYSIX = [[] for _ in range(840)]
for v in range(10080): BYSIX[six[v]].append(v)
def ring_area(R, home, lost, rnd, tag, sec, old=None):
    """ring the sixes of R in some way: home = (t, s): the six of rounds is entered in state t and left from s, or None if it is a six like all others; at most (or, if exact) 'lost' sixes stay out"""
    V = [v for x in sorted(R) for v in BYSIX[x]]; no = {v: i + 1 for i, v in enumerate(V)}; nv = len(V); E = {}; cl = []; h = HOMESIX if home else -1
    for v in V:
        if six[v] == h and v != home[1]: continue
        for c, w in enumerate(nx[v]):
            if w in no and not (six[w] == h and w != home[0]): nv += 1; E[v, c] = nv
    def one(a): cl.append(a); cl.extend([-a[x], -a[y]] for x in range(len(a)) for y in range(x))
    U = []
    for x in sorted(R):
        if x == h: continue
        if lost: nv += 1; U.append(nv); one([no[v] for v in BYSIX[x]] + [nv])
        else: one([no[v] for v in BYSIX[x]])
    for v in V:
        o, i = [E[v, c] for c in range(3) if (v, c) in E], [E[u, c] for c, u in enumerate(pv[v]) if (u, c) in E]
        if six[v] == h:
            if v == home[1]: one(o)
            if v == home[0]: one(i)
            continue
        for a in (o, i): cl.append([-no[v]] + a); cl.extend([-e, no[v]] for e in a); cl.extend([-a[x], -a[y]] for x in range(len(a)) for y in range(x))
    if old: cl.append([-no[old[x][0]] for x in rnd.sample(sorted(x for x in R if x in old and x != h), min(len(R) // 2, 20))])
    prev = {}
    rnd.shuffle(U)
    for x in U:                                   # counter: cur[a] is true if at least a of them stay out
        cur = {}
        for a in range(1, min(lost + 1, len(prev) + 1) + 1):
            nv += 1; cur[a] = nv; p, q = prev.get(a), prev.get(a - 1)
            if a > 1: cl.append([nv, -q, -x])
            else: cl.append([nv, -x])
            if p: cl.append([nv, -p])
        prev = cur
    if lost + 1 in prev: cl.append([-prev[lost + 1]])
    on = kissat(cl, nv, rnd, tag, sec)
    if not on: return on
    out = {}
    for (v, c), e in E.items():
        if e in on: x = six[v]; assert x not in out; out[x] = (home[0] if x == h else v, v, c)
    assert all(out[six[nx[b][c]]][0] == nx[b][c] for a, b, c in out.values()); return out
def parts(st):
    seen, P = set(), []
    for x in st:
        if x in seen: continue
        p = []
        while x not in seen: seen.add(x); p.append(x); a, v, c = st[x]; x = six[nx[v][c]]
        P.append(p)
    return P
PRICE = (0, 1, 3)
def sets_for(n, way, folder):
    """the sets of sixes that both laws allow to stay out (near.cpp): files NAME.SIZE, NAME = the longest length with the same beginning and end, and these"""
    k, i, k2, j, m = way; lost = 840 - m; top = n + 12 * (lost // 2) if (k, i, k2, j) in [w[:4] for w in ways(n + 12 * (lost // 2))] else None
    f = f'{folder}/{top}:{k}{i}{k2}{j}.{lost}'; return [frozenset(map(int, l.split())) for l in open(f)] if os.path.exists(f) else []
def pair(st, rnd, steps):
    st = dict(st); J = {}
    for x, (a, v, c) in st.items(): J.setdefault((ROWS[v][5][:4], S[v][1]), []).append(x)
    W = []
    for key in sorted(J):
        X = J[key]; P = pairings([st[x][1] for x in X], [nx[st[x][1]][st[x][2]] for x in X])
        if len(P) > 1: W.append((X, P))
    k = len(parts(st))
    for _ in range(steps if W else 0):
        X, P = rnd.choice(W); old = tuple(st[x][2] for x in X); new = rnd.choice(P)
        if new == old: continue
        for x, c in zip(X, new): st[x] = (*st[x][:2], c)
        q = len(parts(st)); d = sum(PRICE[c] for c in new) - sum(PRICE[c] for c in old)
        if q < k or (q == k and (d <= 0 or (k > 1 and rnd.random() < .2))): k = q
        else:
            for x, c in zip(X, old): st[x] = (*st[x][:2], c)
    return st, k
def line(st, n, way):
    k, i, k2, j, m = way; x, calls = HOMESIX, ''
    if (k, i) == (k2, j) and (k, i) != (1, 3): x = min((v, x) for x, (a, v, c) in st.items() if S[v][1] == 1)[1]; k, i = 1, 3     # a closed touch may begin anywhere: with the usual start
    x0 = x
    while True:
        a, v, c = st[x]; calls += CALLS[c]; x = six[nx[v][c]]
        if x == x0: return f'{n} {k} {i} {calls}'
if __name__ == '__main__':
    src, n, w, out, seed, sec = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], int(sys.argv[5]), float(sys.argv[6]); rnd = random.Random(seed * 1000 + n); t0 = time.time(); tag = f'b{n}.{w}.{seed}'
    way = k, i, k2, j, m = ways(n)[w]; want = 840 - m; closed = (k, i) == (k2, j); home = None if closed else (at(j, k2), at(i, k))
    def say(*a): print(f'{n}.{w}.{seed} {time.time() - t0:.0f} s', *a, flush=True)
    st = {}
    for q in open(src).read().split(): v, c = map(int, q.split(':')); st[six[v]] = (v, v, c)
    assert len(st) == 840
    def area(st, most):
        P = parts(st); rnd.shuffle(P); R = set()
        for p in P:
            if len(R) + len(p) <= most: R |= set(p)
        return R
    tries = 0; done = not want and closed; Z = sets_for(n, way, os.environ['SETS']); say(len(Z), 'sets of', want, 'sixes that may stay out')
    if want and not Z: sys.exit()
    count = {'yes': 0, 'no': 0, 'time': 0}
    while not done and time.time() - t0 < sec:                     # 1.
        P = parts(st); rnd.shuffle(P); by = {x: p for p in P for x in p}
        for _ in range(3):
            tries += 1; gone = rnd.choice(Z); R = set(by[HOMESIX]) if not closed else set()
            for x in gone: R |= set(by[x])
            most = rnd.choice((300, 380, 430, 470))
            if len(R) > most: continue
            for p in P:
                if not R & set(p) and len(R) + len(p) <= most: R |= set(p)
            q = ring_area(R - gone, home, 0, rnd, tag, 10); count['yes' if q else 'no' if q is None else 'time'] += 1
            if q: st = {x: z for x, z in st.items() if x not in R}; st.update(q); done = True; say('fits, in an area of', len(R), 'sixes; tries', tries, count, 'rounds', len(parts(st)), 'out', sorted(gone)); break
        if done: break
        for _ in range(2):                                        # another cover
            R = area(st, 400); q = ring_area(R, None, 0, rnd, tag, 5, st)
            if q: st.update(q); st, _ = pair(st, rnd, 20)
    if not done: say('does not fit; tries', tries, count); sys.exit()
    assert len(st) == 840 - want
    st, r = pair(st, rnd, 1500); say('all in, rounds', r)
    while r > 1 and time.time() - t0 < sec:                         # 2.
        tries += 1; R = area(st, rnd.choice((150, 250, 400)))
        if len(R) < 20: continue
        q = ring_area(R, home if HOMESIX in R else None, 0, rnd, tag, 6, st)
        if q:
            new = dict(st); new.update(q); new, r2 = pair(new, rnd, 300)
            if r2 < r: say('rounds', r2)
            if r2 <= r: st, r = new, r2
    open(f'{out}.cover', 'w').write(' '.join(f'{a}:{v}:{c}' for x, (a, v, c) in sorted(st.items())))
    if r == 1:
        st, r = pair(st, rnd, 15000); l = line(st, n, way); z = ring(l); say('FOUND', z, {c: l.split()[3].count(c) for c in 'pbs'}); assert z == (n, True, True)
        open(out, 'w').write(l + '\n')
    else: say('end with rounds', r)
