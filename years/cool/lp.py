#!/usr/bin/env python3
"""lp.py SYSTEM SOURCES SELECTIONS OUT SEED SECONDS [LIMIT=6] : from finished touches or sets of rounds to another selection of left-out sixes, by a linear program.
SOURCES: touches (lines of ring.py) or sets (weave.cpp, SETS); SELECTIONS: lines "changes way k a,b,c" (lawful.py), numbers of flat.py. All 840 sixes are free, ways and calls may be fractions, and as few sixes as possible get another way.
The surprise: when a selection can be reached easily, the answer comes in whole numbers, in a second, and only some twenty sixes change (the solver needed areas of 300 sixes for the same). When it comes in fractions it takes a minute: then it is better to try another pair.
The interior-point method needs 3 seconds where the simplex method needs a minute. Whole answers go to OUT as sets for touch.cpp, tie.cpp, weave.cpp: "changes 0 ways"."""
import sys, os, random, time; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '..')]
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix
from toset_fun import Sets
from where import system
class Program:
    def __init__(me, sysf):
        me.T = Sets(sysf); me.nq, me.W, me.ne, me.first, me.links = system(sysf); W, ne = me.W, me.ne; me.V = [i for i, w in enumerate(W) if w[1] >= 0 and w[0]]; me.col = {i: k for k, i in enumerate(me.V)}; me.m = m = len(me.V); r, c, v = [], [], []
        for k, (a, z) in enumerate(me.links): r += [a, z]; c += [m + k, m + k]; v += [1, 1]
        for i in me.V:
            for e in W[i][1:3]: r.append(e); c.append(me.col[i]); v.append(-1)
            r.append(ne + W[i][0] - 1); c.append(me.col[i]); v.append(1)
        me.A = csr_matrix((v, (r, c)), shape=(ne + me.nq - 1, m + len(me.links)))
    def state(me, l): return me.T.cut(l) if len(l.split()) == 4 else [int(x) for x in l.split(' :')[0].split()[2:]]
    def outs(me, st): return frozenset(q for q in range(1, me.nq) if me.W[me.first[q] + st[q]][1] < 0)
    def solve(me, st, way, gone, limit, rnd, spread=.02):
        """(status, sixes changed, whole?, new state)"""
        b = np.zeros(me.ne + me.nq - 1); b[list(me.W[way][1:3])] = 1.
        for q in range(1, me.nq): b[me.ne + q - 1] = q not in gone
        cost = np.zeros(me.m + len(me.links)); old = {me.first[q] + st[q] for q in range(1, me.nq)}
        for i in me.V: cost[me.col[i]] = 0 if i in old else 1 + spread * rnd.random()
        z = linprog(cost, A_eq=me.A, b_eq=b, bounds=(0, 1), method='highs-ipm', options={'time_limit': limit})
        if z.status == 2: return 'impossible', 0, False, None
        if z.status or z.x is None: return 'late', 0, False, None
        x = z.x[:me.m]; whole = bool(np.abs(z.x - np.round(z.x)).max() < 1e-6); change = sum(x[me.col[i]] for i in me.V if i not in old)
        if not whole: return 'parts', change, False, None
        new = [None] * me.nq; new[0] = way - me.first[0]
        for i in me.V:
            if x[me.col[i]] > .5: assert new[me.W[i][0]] is None; new[me.W[i][0]] = i - me.first[me.W[i][0]]
        for q in range(1, me.nq):
            if new[q] is None: assert q in gone; new[q] = max(i for i in range(me.first[q], me.first[q] + 7) if me.W[i][0] == q) - me.first[q]; assert me.W[me.first[q] + new[q]][1] < 0
        return 'whole', change, True, new
if __name__ == '__main__':
    P = Program(sys.argv[1]); sources, selections, out, seed, sec = sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]), float(sys.argv[6]); limit = float(sys.argv[7]) if len(sys.argv) > 7 else 6; rnd = random.Random(seed); t0 = time.time(); by = {}
    for l in open(sources):
        l = l.strip()
        if len(l.split()) == 4 or len(l.split()) > 800: st = P.state(l); by.setdefault((st[0], P.outs(st)), []).append(st)
    K = list(by); sel = []
    for l in open(selections): n, w, k, a = l.split(); a = frozenset(map(int, a.split(','))); assert len(a) == int(k); sel.append((int(n), int(w), a))
    sel = sorted(set(sel), key=lambda s: (s[0], s[1], sorted(s[2]))); rnd.shuffle(sel); log = {}; done = set(); j = 0; best = 1e9
    while time.time() - t0 < sec:
        n, w, a = sel[j % len(sel)]; j += 1; near = sorted(K, key=lambda k: (len(a - k[1]) * 2 + len(k[1] - a) + rnd.random() * 9))[:1]; st = rnd.choice(by[near[0]]); said, change, whole, new = P.solve(st, w, a, limit, rnd); log[said] = log.get(said, 0) + 1
        if said == 'parts' and change < best: best = change
        if said in ('parts', 'whole'): open(out + '.log', 'a').write(f'{change:.1f} {said} {n} {w} {",".join(map(str, sorted(a)))} from {near[0][0]} {",".join(map(str, sorted(near[0][1])))}\n')
        if whole: assert sum(P.W[P.first[q] + new[q]][3] for q in range(P.nq)) == n; open(out, 'a').write(f'{n} 0 ' + ' '.join(map(str, new)) + '\n'); print(seed, 'WHOLE', n, 'way', w, sorted(a), 'from', near[0][0], sorted(near[0][1]), f'{change:.0f} sixes changed, {time.time() - t0:.0f} s', flush=True)
    print(seed, j, 'tries', log, 'smallest change in parts', round(best, 1), flush=True)
