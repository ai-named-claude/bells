"""mix.py COVER OUT SEED SECONDS [MOST] : fewer rounds with the same sixes. Again and again some rounds are taken, at most MOST sixes together, and the SAT solver (kissat) rings these sixes in another way; the new way is kept if there are
not more rounds than before (join.py counts them after changing the pairings). Stops when one is left."""
import sys, random, subprocess, time, os
from stedman import *
from join import load, join, rounds, as_line
src, out, seed, sec = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4]); most = int((sys.argv + ['', '420'])[-1]) if len(sys.argv) > 5 else 420
rnd = random.Random(seed); t0 = time.time(); bysix = [[] for _ in range(840)]
for v in range(10080): bysix[six[v]].append(v)
def parts(st):
    seen, P = set(), []
    for x in st:
        if x in seen: continue
        p = []
        while x not in seen: seen.add(x); p.append(x); v, c = st[x]; x = six[nx[v][c]]
        P.append(p)
    return P
def other(R, st, n):
    """another way to ring the sixes in R, or None"""
    V = [v for x in R for v in bysix[x]]; no = {v: i + 1 for i, v in enumerate(V)}; nv = len(V); E = {}; cl = []
    for v in V:
        for c, w in enumerate(nx[v]):
            if w in no: nv += 1; E[v, c] = nv
    def one(a): cl.append(a); cl.extend([-a[x], -a[y]] for x in range(len(a)) for y in range(x))
    for x in R: one([no[v] for v in bysix[x]])
    for v in V:
        for a in ([E[v, c] for c in range(3) if (v, c) in E], [E[u, c] for c, u in enumerate(pv[v]) if (u, c) in E]):
            cl.append([-no[v]] + a); cl.extend([-e, no[v]] for e in a); cl.extend([-a[x], -a[y]] for x in range(len(a)) for y in range(x))
    # some sixes must be rung differently: another state or, if the state stays, that is for join.py
    cl.append([-no[st[x][0]] for x in rnd.sample(sorted(R), min(len(R), 12 + n % 30))])
    perm = list(range(1, nv + 1)); rnd.shuffle(perm); rnd.shuffle(cl); f = f'/tmp/mix{seed}.cnf'
    with open(f, 'w') as o: o.write(f'p cnf {nv} {len(cl)}\n' + ''.join(' '.join(str(perm[abs(x) - 1] * (1 if x > 0 else -1)) for x in c) + ' 0\n' for c in cl))
    r = subprocess.run(['kissat', '-q', '--time=5', f'--seed={rnd.randrange(10**6)}', f], capture_output=True, text=True).stdout
    if 's SATISFIABLE' not in r: return None
    on = {int(x) for l in r.splitlines() if l[0] == 'v' for x in l.split()[1:] if int(x) > 0}; return {six[v]: (v, c) for (v, c), e in E.items() if perm[e - 1] in on}
st, first, k, w = join(load(src), seed, 1500); n = got = 0; print(seed, 'begins with', first, 'after pairing', k, flush=True)
while k > 1 and time.time() - t0 < sec:
    P = parts(st); rnd.shuffle(P); R = set(); lim = rnd.choice((most // 3, most // 2, most))
    for p in P:
        if len(R) + len(p) <= lim: R |= set(p)
    n += 1
    if len(R) < 20: continue
    q = other(R, st, n)
    if q is None: continue
    new = dict(st); new.update(q); new, a, k2, w = join(new, n, 400); got += 1
    if k2 <= k:
        if k2 < k: print(seed, f'{time.time() - t0:.0f} s', 'rounds', k2, 'junctions with a choice', w, f'({got} of {n})', flush=True)
        st, k = new, k2
print(seed, 'end', k, f'{got} of {n} tries gave another way', flush=True)
if k == 1: st, _, k, _ = join(st, seed, 20000); open(f'{out}.{seed}', 'w').write(as_line(st) + '\n'); print(ring(as_line(st)))
else: open(f'{out}.{seed}.cover', 'w').write(' '.join(f'{v}:{c}' for x, (v, c) in sorted(st.items())))
