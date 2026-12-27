"""quot.py GROUP BASE FOLDER SEED SECONDS LOST : covers that stay the same when the bells are renamed by GROUP (lost.py), of which LOST sixes stay out: whole orbits of sixes that the two laws allow. As hunt.py, but every state, call and
six stands for its whole orbit, so the problem is |GROUP| times smaller. GROUP may be '12a/3', a group of 3 inside 12a. BASE: 'ANSWER,SEED,NV', a full cover for the group 12a from lost.py, or '-' to let the solver find one."""
import sys, random, time, os, subprocess
from itertools import combinations
from stedman import *
from lost import groups, quotient, span, read
from symlost import lawsum
from bend import kissat
name, base, folder, seed, sec, lost = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), float(sys.argv[5]), int(sys.argv[6]); rnd = random.Random(seed); t0 = time.time(); big, size = name.split('/') if '/' in name else (name, None); G = groups()[big][2]
if size: G = next(H for H in (span([h]) for h in rnd.sample(G, len(G))) if H and len(H) == int(size)); name = name.replace('/', '-')          # '12a/3': a cyclic group of 3 inside 12a
g_ = len(G); rep, reps, O = quotient(G)
no = {v: i for i, v in enumerate(reps)}; Q = [[no[rep[w]] for w in nx[v]] for v in reps]; SIXQ = [None] * len(reps); P_ = [[] for _ in reps]
for i, o in enumerate(O):
    for v in o: SIXQ[no[v]] = i
for v, a in enumerate(Q):
    for c, w in enumerate(a): P_[w].append((v, c))
FULL = [sorted({six[num[tuple(h[x - 1] + 1 for x in S[o[0]][0]), S[o[0]][1]]] for h in G}) for o in O]; BY = [[no[v] for v in o] for o in O]; tag = f'q{name}.{seed}'; D = f'/tmp/{tag}'
def say(*a): print(f'{name}.{seed} {time.time() - t0:.0f} s', *a, flush=True)
def ring_area(R, sec, old=None):
    V = [v for x in sorted(R) for v in BY[x]]; nn = {v: i + 1 for i, v in enumerate(V)}; nv = len(V); E = {}; cl = []
    for v in V:
        for c, w in enumerate(Q[v]):
            if w in nn: nv += 1; E[v, c] = nv
    def one(a): cl.append(a); cl.extend([-a[x], -a[y]] for x in range(len(a)) for y in range(x))
    for x in R: one([nn[v] for v in BY[x]])
    for v in V:
        for a in ([E[v, c] for c in range(3) if (v, c) in E], [E[u, c] for u, c in P_[v] if (u, c) in E]): cl.append([-nn[v]] + a); cl.extend([-e, nn[v]] for e in a); cl.extend([-a[x], -a[y]] for x in range(len(a)) for y in range(x))
    if old: cl.append([-nn[old[x][0]] for x in rnd.sample(sorted(R), min(len(R), 12))])
    on = kissat(cl, nv, rnd, tag, sec)
    if not on: return on
    out = {SIXQ[v]: (v, c) for (v, c), e in E.items() if e in on}; assert len(out) == len(R) and all(out[SIXQ[Q[v][c]]][0] == Q[v][c] for v, c in out.values()); return out
def parts(st):
    seen, P = set(), []
    for x in st:
        if x in seen: continue
        p = []
        while x not in seen: seen.add(x); p.append(x); v, c = st[x]; x = SIXQ[Q[v][c]]
        P.append(p)
    return P
if base == '-': st = ring_area(set(range(len(O))), 200)
else:
    st = {}; f0, s0, nv0 = base.split(','); B0 = read(groups()[big][2], 0, int(s0), f0, int(nv0))
    for v, c in B0.values(): v = no[rep[v]]; st.setdefault(SIXQ[v], (v, c)); assert st[SIXQ[v]] == (v, c), 'the base does not have this symmetry'
assert st and len(st) == len(O); r = len(parts(st)); zero = ((), (0,) * 7); L = [lawsum(X) for X in FULL]; Z = []
for z in combinations(range(len(O)), lost // g_):
    if lawsum([x for i in z for x in FULL[i]]) == zero: Z.append(z)
say('orbits', len(O), 'rounds', r, 'sets allowed', len(Z)); open(D + '.g', 'w').write('\n'.join(' '.join(map(str, [SIXQ[v]] + Q[v])) for v in range(len(reps))) + '\n'); open(D + '.z', 'w').write('\n'.join(' '.join(map(str, z)) for z in Z) + '\n')
tries = nono = late = shakes = 0; sizes = []
while Z and time.time() - t0 < sec:
    for _ in range(4):
        P = parts(st); rnd.shuffle(P); R = set(); most = rnd.choice((30, 60, 100, 140))
        for p in P:
            if len(R) + len(p) <= most: R |= set(p)
        if len(R) < 5: continue
        q = ring_area(R, 4, st)
        if q:
            new = dict(st); new.update(q); r2 = len(parts(new))
            if r2 >= r - (rnd.random() < .3): st, r = new, r2; shakes += 1
    P = parts(st); open(D + '.r', 'w').write('\n'.join(' '.join(map(str, p)) for p in P) + '\n')
    a = subprocess.run(['./fitq', D + '.g', D + '.r', D + '.z', '-1', '-1', '0', str(rnd.randrange(10**6)), '3', str(rnd.choice((60, 90, 120, 150, 180)))], capture_output=True, text=True).stdout.splitlines()
    for l in list(dict.fromkeys(a))[:25]:
        z, R = (list(map(int, y.split())) for y in l.split('|')); R = set(R); tries += 1
        if rnd.random() < .5:                                   # some more room
            m = rnd.choice((100, 140, 170))
            for p in rnd.sample(P, len(P)):
                if not R & set(p) and len(R) + len(p) <= m and not set(z) & set(p): R |= set(p)
        sizes.append(len(R)); q = ring_area(R, 10)
        if q:
            st = {x: y for x, y in st.items() if x not in R and x not in z}; st.update(q); full = {}
            for x, (v, c) in st.items():
                rr, k = S[reps[v]]
                for h in G: w = num[tuple(h[y - 1] + 1 for y in rr), k]; full[six[w]] = (w, c)
            assert len(full) == 840 - lost and all(full[six[nx[v][c]]][0] == nx[v][c] for v, c in full.values()); say('FITS after', tries, 'areas, rounds', len(parts(st))); open(f'{folder}/{name}.{seed}.{lost}.cover', 'w').write(' '.join(f'{v}:{c}' for x, (v, c) in sorted(full.items()))); sys.exit()
        if q is None: nono += 1
        else: late += 1
        if time.time() - t0 > sec: break
say('nothing; areas', tries, 'no', nono, 'too long', late, 'changes', shakes, 'rounds', r, 'mean area', sum(sizes) // max(1, len(sizes)))
