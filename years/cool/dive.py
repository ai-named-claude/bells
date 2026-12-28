#!/usr/bin/env python3
"""dive.py SYSTEM SOURCES LOG OUT PART SECONDS SEED EACH [NUMBER,NUMBER...] : when a linear program of lpall.py answers in fractions, the sixes that are nearly whole are fixed and it is asked again, and so on; if there is no answer, the last choice is forbidden instead.
LOG: the pairs (lawful selection, finished touch) with their bounds, of which the EACH smallest for each number are tried, one by chance after the other. Whole answers go to OUT.sets as in lpall.py; every dive prints its steps "bound/sixes in fractions"."""
import sys, os, random, time; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '..')]
import numpy as np
from scipy.optimize import linprog
from lp import Program
P = Program(sys.argv[1]); sources, logf, out, part, sec, seed, each = sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]), float(sys.argv[6]), int(sys.argv[7]), int(sys.argv[8]); want = {int(x) for x in sys.argv[9].split(',')} if len(sys.argv) > 9 else None
rnd = random.Random(1000 * seed + part); src = {}; by = {}; seen = set(); t0 = time.time(); MOST = float(os.environ.get('MOST', '3')); length = lambda st: sum(P.W[P.first[q] + st[q]][3] for q in range(P.nq))
for l in open(sources):
    if len(l.split()) == 4 or len(l.split()) > 800: st = list(P.state(l.strip())); src[length(st), st[0], P.outs(st)] = st
for l in sorted(open(logf), key=lambda l: float(l.split()[0])):
    a = l.split(); m = int(a[2]); k = (int(a[6]), int(a[7]), frozenset(map(int, a[8].split(',')))); j = (m, int(a[3]), frozenset(map(int, a[4].split(','))), k)
    if a[1] == 'parts' and k in src and j not in seen and (not want or m in want): seen.add(j); by.setdefault(m, []); len(by[m]) < each and by[m].append((float(a[0]),) + j)
J = [j for m in sorted(by) for j in by[m]]; assert J
def ask(b, cost, lo, hi): return linprog(cost, A_eq=P.A, b_eq=b, bounds=np.column_stack((lo, hi)), method='highs-ipm', options={'time_limit': 20})
while time.time() - t0 < sec:
    bound, m, way, gone, k = rnd.choice(J); st = src[k]; b = np.zeros(P.ne + P.nq - 1); b[list(P.W[way][1:3])] = 1.
    for q in range(1, P.nq): b[P.ne + q - 1] = q not in gone
    n = P.m + len(P.links); cost = np.zeros(n); old = {P.first[q] + st[q] for q in range(1, P.nq)}; lo, hi = np.zeros(n), np.ones(n)
    for i in P.V: cost[P.col[i]] = 0 if i in old else 1 + .1 * rnd.random()
    steps = []; back = 0; last = None; first = None; z = ask(b, cost, lo, hi); bold = rnd.choice((.99, .9, .8))
    while time.time() - t0 < sec:
        if z.status == 2 or z.x is None or first is not None and z.fun > MOST * first:
            if last is None or back >= 6: break
            back += 1; lo[last] = 0
            for c in last: hi[c] = 1
            hi[last[0]] = 0; last = None; steps.append('back'); z = ask(b, cost, lo, hi); continue
        x = z.x[:P.m]; first = first or z.fun; f = np.abs(x - np.round(x)); part_ = np.flatnonzero(f > 1e-6); steps.append(f'{z.fun:.0f}/{len(part_)}')
        if not len(part_):
            if np.abs(z.x - np.round(z.x)).max() > 1e-6:                             # all sixes whole, some calls not
                c = P.m + int(np.argmax(np.abs(z.x[P.m:] - np.round(z.x[P.m:])))); last = [c]; lo[c] = 1; z = ask(b, cost, lo, hi); continue
            break
        big = sorted(part_, key=lambda c: -x[c] - .1 * rnd.random()); last = [c for c in big if x[c] >= bold][:5] or [big[0]]; lo[last] = 1; z = ask(b, cost, lo, hi)
    ok = z.x is not None and z.status == 0 and np.abs(z.x - np.round(z.x)).max() < 1e-6; print(part, m, way, 'from', k[0], k[1], f'{time.time() - t0:.0f} s', 'WHOLE' if ok else 'no', *steps, flush=True)
    if ok:
        new = [None] * P.nq; new[0] = way - P.first[0]
        for i in P.V:
            if z.x[P.col[i]] > .5: assert new[P.W[i][0]] is None; new[P.W[i][0]] = i - P.first[P.W[i][0]]
        for q in range(1, P.nq):
            if new[q] is None: assert q in gone; new[q] = max(i for i in range(P.first[q], P.first[q] + 7) if P.W[i][0] == q) - P.first[q]; assert P.W[P.first[q] + new[q]][1] < 0
        assert length(new) == m; open(out + '.sets', 'a').write(f'{m} 0 ' + ' '.join(map(str, new)) + '\n')
