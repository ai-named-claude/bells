#!/usr/bin/env python3
"""finish4.py SYSTEM LINES OUT SECONDS SEED : sets with a few rounds left (lines "# changes rounds end-end ..." of tie.cpp with SHOW) are tied into one touch by ringing small windows again (kissat, no directions: ../und.py).
Every touch found is written to the folder OUT, one file for each number of changes, as ring.py reads it"""
import sys, os, random, time; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from bend import *
from grow import window
import und
sysf, lines, out, sec, seed = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), int(sys.argv[5]); rnd = random.Random(seed)
f = open(sysf); nq, nf, ne, ng = map(int, f.readline().split()); W = [tuple(map(int, f.readline().split())) for _ in range(nf)]; rest = f.read().split('\n')[ne:]; NO = {}
row = lambda i: tuple(map(int, rest[i].split()[0])); knd = lambda i: int(rest[i].split()[1]); assert ne == 10082
for i in range(10080): NO[i] = und.end(row(i), knd(i))
for i in (10080, 10081): NO[i] = und.TWIN[und.end(row(i), knd(i))]
homes = {frozenset((NO[w[1]], NO[w[2]])): w[3] for w in W if w[0] == 0}
def cover(l):
    n = int(l.split()[1]); mate = {}; use = {}
    for p in l.split()[3:]: a, b = (NO[int(x)] for x in p.split('-')); mate[a] = b; mate[b] = a
    for e in mate: use.setdefault(und.SIXOF[e], []).append(e)
    assert all(len(x) == 2 for x in use.values()); h = use.pop(HOMESIX); assert frozenset(h) in homes; way = {}
    for x, (a, b) in use.items(): way[x] = und.WAY[und.BEG[a]]; assert {a, b} == {und.FI[way[x]], und.LA[way[x]]}
    return n, way, mate, h
def as_state(way, mate, h, n):
    """to the older form with directions; the six of rounds: entered at one of its ends, left at the other"""
    for home in (tuple(h), tuple(h[::-1])):
        if home[0] >= 10080: continue
        try: st = und.directed(way, mate, home)
        except (AssertionError, KeyError, StopIteration): continue
        a, v, c = st[HOMESIX]; w = next((w for w in ways(n) if w[4] == len(st) and ((w[:2] == w[2:4]) if a == v else (a, v) == (at(w[3], w[2]), at(w[1], w[0])))), None)
        if w: return st, w
    return None, None
L = [l for l in open(lines) if l.startswith('#')]; t0 = time.time(); rnd.shuffle(L); L.sort(key=lambda l: int(l.split()[2])); done = []
for l in L:
    if time.time() - t0 > sec: break
    n, way, mate, h = cover(l)
    if os.path.exists(f'{out}/{n}'): continue
    st, w = as_state(way, mate, h, n)
    if not st: print(n, 'no way fits'); continue
    st, r = pair(st, rnd, 300); r0 = r; t1 = time.time()
    while r > 1 and time.time() - t1 < 25 and time.time() - t0 < sec and not os.path.exists(f'{out}/{n}'):
        Q = sorted(parts(st), key=len)[:-1]; p = rnd.choice(Q)
        if len(p) > 60: z = rnd.randrange(len(p)); p = (p + p)[z:z + 40]
        R = window(st, rnd, len(p) + rnd.choice((10, 25, 25, 50, 90, 140)), rnd.choice((0, 3, 8)), rnd.choice((6, 12, 12, 25)), p); a, b, c = und.undirected(st); z = und.ring_und(a, b, c, R, sum(x not in st for x in R), rnd, f'q{seed}', 5)
        q = und.directed(*z, c) if z else None
        if not q or len(q) != len(st): continue
        q, r2 = pair(q, rnd, 100 if r > 6 else 200)
        if r2 <= r: st, r = q, r2
    if r == 1:
        st, r = pair(st, rnd, 1000); s = line(st, n, w); assert r == 1 and ring(s) == (n, True, True), n; open(f'{out}/{n}.{seed}.new', 'w').write(s + '\n'); os.rename(f'{out}/{n}.{seed}.new', f'{out}/{n}'); done.append(n)
    print(n, 'rounds', r0, 'to', r, f'{time.time() - t1:.0f} s', flush=True)
print('done', done)
