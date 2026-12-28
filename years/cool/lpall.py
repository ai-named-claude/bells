#!/usr/bin/env python3
"""lpall.py SYSTEM SOURCES SELECTIONS OUT PART PARTS LOW PER : from every source (touch or set of at least LOW changes) to its PER nearest selections of every (length, way of the six of rounds), by linear programs (lp.py), nearest first; pairs that OUT.log has already are left out, SEC=seconds stops it. INV=file of order.py: selections that the laws of an ordered touch allow with the very singles that the source has come first (whole answers are four times as frequent there), then those that need one single more or less.
OUT.log: "bound whole/parts length way selection from length way selection"; OUT.sets: the whole answers"""
import sys, os, random, time; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '..')]
import numpy as np
from lp import Program
P = Program(sys.argv[1]); out, part, parts, low, per = sys.argv[4], int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7]), int(sys.argv[8]); G = {}; src = {}
length = lambda st: sum(P.W[P.first[q] + st[q]][3] for q in range(P.nq))
for l in open(sys.argv[2]):
    if len(l.split()) == 4 or len(l.split()) > 800:
        st = list(P.state(l.strip())); n = length(st)
        if n >= low: src.setdefault((n, st[0], P.outs(st)), st)
for l in open(sys.argv[3]): n, w, k, a = l.split(); G.setdefault((int(n), int(w)), set()).add(tuple(sorted(map(int, a.split(',')))))
jobs = []; LAW = None
if os.environ.get('INV'):
    from ordered import Laws
    import und; from grow import read
    LAW = Laws(sys.argv[1], os.environ['INV']); ONE = {tuple(int(y) for y in x) for x in LAW.S.T}; NO = {}; HAVE = {}; SG = {ab: LAW.S[:, k] for k, ab in enumerate(LAW.singles)}
    for i in range(10082): e = und.end(tuple(map(int, P.T.f[i].split()[0])), int(P.T.f[i].split()[1])); NO[e if i < 10080 else und.TWIN[e]] = i
    for l in open(sys.argv[2]):
        if len(l.split()) == 4:
            st = list(P.state(l.strip())); s, w0, n0 = read(l.strip()); way, mate, H0 = und.undirected(s); HAVE[length(st), st[0], P.outs(st)] = sum((SG[min(NO[e], NO[g]), max(NO[e], NO[g])] for e, g in mate.items() if e < g and und.single(e, g)), np.zeros(len(LAW.mod), np.int64)) % LAW.mod
def fits(src_, h, a):
    """0: the laws hold with the singles of the source, 1: one more or less, 2: neither"""
    if LAW is None or src_ not in HAVE: return 0
    t = (LAW.need(h, a) - HAVE[src_]) % LAW.mod; return 0 if not t.any() else 1 if tuple(int(y) for y in t) in ONE or tuple(int(y) for y in -t % LAW.mod) in ONE else 2
for (n, w, S), st in sorted(src.items(), key=lambda x: (x[0][0], x[0][1], sorted(x[0][2]))):
    v = np.zeros(P.nq, np.float32); v[list(S)] = 1; same = lambda a, b: 0 if a == b else 2 - len({P.W[a][1], P.W[a][2]} & {P.W[b][1], P.W[b][2]})
    for (m, h), L in sorted(G.items()):
        L = sorted(L); c = np.array([sum(v[list(a)]) for a in L]); k = np.array([len(a) for a in L]); cost = (k - c) + .4 * (len(S) - c) + 1.5 * same(w, h) + .01 * np.random.default_rng(1).random(len(L))
        if LAW is not None and (n, w, S) in HAVE: cost = cost + np.array([(0, 5, 9)[fits((n, w, S), h, a)] for a in L])
        for i in np.argsort(cost)[:per]:
            if (m, h, frozenset(L[i])) not in src: jobs.append((cost[i], n, w, S, m, h, L[i]))
if os.path.exists(out + '.log'):                                               # pairs that have been tried
    done_ = {tuple(l.split()[2:5] + l.split()[6:9]) for l in open(out + '.log')}; name = lambda a: ','.join(map(str, sorted(a))); jobs = [j for j in jobs if (str(j[4]), str(j[5]), name(j[6]), str(j[1]), str(j[2]), name(j[3])) not in done_]
SEC = float(os.environ.get('SEC', '1e9')); jobs.sort(key=lambda j: j[0]); rnd = random.Random(part); done = 0; t0 = time.time()
if part == 0: print(len(src), 'sources', len(jobs), 'jobs', 'fit' if LAW is not None else '', [sum(fits((j[1], j[2], j[3]), j[5], j[6]) == k for j in jobs) for k in (0, 1, 2)] if LAW is not None else '', flush=True)
for cost, n, w, S, m, h, a in jobs[part::parts]:
    if time.time() - t0 > SEC: break
    said, change, whole, new = P.solve(src[n, w, S], h, frozenset(a), 15, rnd); done += 1
    open(out + '.log', 'a').write(f'{change:.1f} {said} {m} {h} {",".join(map(str, a))} from {n} {w} {",".join(map(str, sorted(S)))}\n')
    if whole: assert length(new) == m; open(out + '.sets', 'a').write(f'{m} 0 ' + ' '.join(map(str, new)) + '\n'); print('WHOLE', m, h, a, 'from', n, w, f'{change:.0f}', flush=True)
print(part, done, 'done', f'{time.time() - t0:.0f} s', flush=True)
