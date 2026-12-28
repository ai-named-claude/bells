#!/usr/bin/env python3
"""pure.py SYSTEM INV.npz SELECTIONS OUT PART PARTS SECONDS NUMBER,NUMBER... : no touch to begin with. For selections that the laws of an ordered touch (order.py) allow without singles (or with one, for an odd number of changes) a linear program asks for the ring of all sixes with the fewest bobs, or the fewest plains.
OUT.log: "cost whole/parts what number way selection"; OUT.sets: the whole answers"""
import sys, os, random, time; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '..')]
import numpy as np
from scipy.optimize import linprog
from lp import Program
from ordered import Laws
sysf, inv, selections, out, part, parts, sec = *sys.argv[1:5], int(sys.argv[5]), int(sys.argv[6]), float(sys.argv[7]); want = [int(x) for x in sys.argv[8].split(',')]
P = Program(sysf); L = Laws(sysf, inv); t0 = time.time(); key = lambda v: tuple(int(x) for x in v); LN = {l: k for k, l in enumerate(P.links)}; kindS = {}; call = {}
for k, ab in enumerate(L.singles): kindS.setdefault(key(L.S[:, k]), []).append(LN[ab]); call[LN[ab]] = 2
for e in range(len(L.J)):
    for c in (0, 1): g = int(L.J[e][2 + c]); call.setdefault(LN.get((min(e, g), max(e, g)), -1), c)
C = np.array([call[k] for k in range(len(P.links))]); G = {}; rnd = random.Random(7)
for l in open(selections):
    n, w, k, a = l.split()
    if int(n) in want: G.setdefault(int(n), []).append((int(w), tuple(int(x) for x in a.split(','))))
for s in G.values(): rnd.shuffle(s)
if part == 0: print('calls', np.bincount(C), {n: len(s) for n, s in G.items()}, flush=True)
j = 0; done = 0; at = {n: 0 for n in G}
while time.time() - t0 < sec and G:
    n = want[j % len(want)]; j += 1
    if n not in G: continue
    while at[n] < len(G[n]):
        w, gone = G[n][at[n]]; at[n] += 1; t = key(L.need(w, gone)); 
        if not any(t) or t in kindS: break
    else: continue
    if (at[n] + j) % parts != part: continue
    one = kindS[t] if any(t) else []; style = rnd.choice((0, 1)); b = np.zeros(P.ne + P.nq - 1); b[list(P.W[w][1:3])] = 1.
    for q in range(1, P.nq): b[P.ne + q - 1] = q not in gone
    N = P.m + len(P.links); r = np.random.default_rng(j * 100 + part); cost = np.concatenate((np.zeros(P.m), (C == 1 - style) + .02 * r.random(len(C)))); hi = np.concatenate((np.ones(P.m), (C < 2).astype(float))); hi[[P.m + k for k in one]] = 1
    z = linprog(cost, A_eq=P.A, b_eq=b, bounds=np.column_stack((np.zeros(N), hi)), method='highs-ipm', options={'time_limit': 40}); done += 1; said = 'impossible' if z.status == 2 else 'late' if z.status or z.x is None else 'whole' if np.abs(z.x - np.round(z.x)).max() < 1e-6 else 'parts'
    fr = 0 if z.x is None else int((np.abs(z.x[:P.m] - np.round(z.x[:P.m])) > 1e-6).sum()); open(out + '.log', 'a').write(f'{z.fun if z.fun is not None else 0:.1f} {said} {"fewest " + ("bobs" if style == 0 else "plains")} {n} {w} {",".join(map(str, gone))} singles {int(bool(one))} fractions {fr}\n')
    if said == 'whole':
        new = [None] * P.nq; new[0] = w - P.first[0]
        for c in P.V:
            if z.x[P.col[c]] > .5: new[P.W[c][0]] = c - P.first[P.W[c][0]]
        for q in range(1, P.nq):
            if new[q] is None: assert q in gone; new[q] = next(c for c in range(P.first[q], P.first[q] + 7) if P.W[c][0] == q and P.W[c][1] < 0) - P.first[q]
        assert sum(P.W[P.first[q] + new[q]][3] for q in range(P.nq)) == n; open(out + '.sets', 'a').write(f'{n} 0 ' + ' '.join(map(str, new)) + '\n'); print('WHOLE', n, w, gone, f'{z.fun:.0f}', flush=True)
print(part, done, 'done', flush=True)
