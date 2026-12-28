#!/usr/bin/env python3
"""crystal.py SYSTEM TOUCHES OUT WORKERS SECONDS FEW LOW HIGH : near the full length the touches are of two kinds, "crystals" with hardly a single and "glass" with about a hundred; no run gets from one to the other there, but a crystal can be carried to another length.
For every length from LOW to HIGH whose best touch has more than FEW singles: crystals (at most FEW singles) up to 60 changes away with the six of rounds cut in the same way (MOVED=1: or with one of its two ends moved), and the lawful selections of left-out sixes that differ least from theirs (shift2.nearest).
Lines for weave.cpp to OUT: "changes way new a,b,c | changes 0 ways" (SAMPLE=12 selections for each; the crystal with the selection put in; the sixes that come back get some way at random)"""
import sys, os, random, time, multiprocessing as mp; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '..')]
import und
from und import *
import exclude as X
from shift2 import nearest, MINE, BACK
from toset_fun import Sets
sysf, touches, out, workers, sec, few, lo, hi = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), float(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7]), int(sys.argv[8])
T = Sets(sysf); W = T.W; f = T.f; NO = {}
for i in range(10082):
    e = und.end(tuple(map(int, f[i].split()[0])), int(f[i].split()[1])); NO[und.TWIN[e] if i >= 10080 else e] = i
SIXNO = {und.SIXOF[und.end(tuple(map(int, f[w[1]].split()[0])), int(f[w[1]].split()[1]))]: w[0] for w in W if w[1] >= 0 and w[0]}; BACKNO = {v: k for k, v in SIXNO.items()}; homes = {frozenset(w[1:3]): i for i, w in enumerate(W) if w[0] == 0}
best = {}
for l in open(touches):
    w = l.split()
    if len(w) == 4 and w[0].isdigit(): s = (w[3].count('s'), w[3].count('b')); n = int(w[0]); best[n] = min(best.get(n, (9e9,)), s + (l.strip(),))
FULL = [i for i, w in enumerate(W) if w[0] == 0 and w[3] == 6 and f[w[1]].split()[1] == f[w[2]].split()[1]]; MOVED = int(os.environ.get('MOVED', '0')); SEED = int(os.environ.get('SEED', '7')); SAMPLE = int(os.environ.get('SAMPLE', '12'))
def near_way(a, b): return a == b or MOVED and len({W[a][1], W[a][2]} & {W[b][1], W[b][2]}) == 1
def work(job):
    n, m, seed = job; rnd = random.Random(seed); l = best[m][2]; st = T.cut(l); S0 = {BACK[BACKNO[int(q)]] for q in T.stay(l).split(',')}; res = []; t = time.time()
    for (lost, h, w), names in sorted(X.ends(n).items()):
        ok = False
        for k, i, k2, j in names:
            e = und.ends_of((k == 'quick', i, k2 == 'quick', j)); c = [x for x in FULL if near_way(x, st[0])] if e is None else [homes[frozenset(NO[x] for x in e)]]
            for x in c:
                if near_way(x, st[0]): ok = x
        if ok is False: continue
        r = nearest(S0, (h, w), lost, rnd)
        if not r: continue
        for a in rnd.sample(r[1], min(SAMPLE, len(r[1]))):
            a = {SIXNO[MINE[x]] for x in a}; s = list(st); s[0] = ok
            for q in range(1, T.nq):
                o = max(i for i in range(T.first[q], T.first[q] + 7) if W[i][0] == q) - T.first[q]
                if q in a: s[q] = o
                elif s[q] == o: s[q] = rnd.randrange(o)
            assert sum(W[T.first[q] + s[q]][3] for q in range(T.nq)) == n; res.append(f'{n} {ok} {r[0]} {",".join(map(str, sorted(a)))} | {n} 0 ' + ' '.join(map(str, s)))
    return n, m, time.time() - t, res
if __name__ == '__main__':
    X.fill(); C = [m for m, v in best.items() if v[0] <= few and m >= lo - 60 and T.stay(v[2])]; jobs = []
    for n in range(lo, hi + 1):
        if n not in best or best[n][0] <= few: continue
        near = sorted((abs(n - m), m) for m in C if (MOVED or (n - m) % 12 == 0) and abs(n - m) <= 60)[:16 if MOVED else 3]; jobs += [(n, m, SEED) for d, m in near]
    print(len(C), 'crystals', len(jobs), 'jobs', flush=True); t0 = time.time()
    with mp.Pool(workers) as p, open(out, 'w') as o:
        for n, m, t, res in p.imap_unordered(work, sorted(jobs, reverse=True)):
            o.write('\n'.join(res) + ('\n' if res else '')); o.flush(); print(n, 'from', m, f'{t:.0f} s', 'new', res[0].split()[2] if res else '-', len(res), flush=True)
            if time.time() - t0 > sec: p.terminate(); break
