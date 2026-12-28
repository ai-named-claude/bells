#!/usr/bin/env python3
"""aim4.py SYSTEM TOUCHES LOG OUT SECONDS SEED EACH [NUMBER,NUMBER...] : the pairs (finished touch, lawful selection for another length) with the smallest bounds in the log of lpall.py, EACH of them for every length, with the solver: an area round the sixes that must change is rung again,
larger and larger while the answer is a quick no, then with LONG=60 seconds. OUT/changes.seed.k.ends for fromends.py; prints for each pair the smallest area that was not refuted at once"""
import sys, os, random, time; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '..')]
import und
from und import *
from grow import read
from toset_fun import Sets
sysf, touches, logf, out, sec, seed, each = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], float(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7]); want = {int(x) for x in sys.argv[8].split(',')} if len(sys.argv) > 8 else None; LONG = float(os.environ.get('LONG', '60')); MORE = [int(x) for x in os.environ.get('MORE', '-1').split(',')]
T = Sets(sysf); W = T.W; f = T.f; NO = {i: und.end(tuple(map(int, f[i].split()[0])), int(f[i].split()[1])) for i in range(10080)}; rnd = random.Random(seed); t0 = time.time()
for i in (10080, 10081): NO[i] = und.TWIN[und.end(tuple(map(int, f[i].split()[0])), int(f[i].split()[1]))]
SIXNO = {w[0]: und.SIXOF[NO[w[1]]] for w in W if w[1] >= 0 and w[0]}; src = {}
for l in open(touches):
    if len(l.split()) == 4: l = l.strip(); src.setdefault((int(l.split()[0]), T.way(l), frozenset(map(int, T.stay(l).split(',')))), []).append(l)
by = {}; seen = set()
for l in sorted(open(logf), key=lambda l: float(l.split()[0])):
    a = l.split(); m = int(a[2]); k = (int(a[6]), int(a[7]), frozenset(map(int, a[8].split(',')))); j = (m, int(a[3]), frozenset(map(int, a[4].split(','))), k)
    if k in src and j not in seen and (not want or m in want): seen.add(j); by.setdefault(m, []); len(by[m]) < each and by[m].append((float(a[0]),) + j)
J = [j for v in by.values() for j in v]; log = {}; c = 0
while time.time() - t0 < sec:
    bound, m, h, a, k = rnd.choice(J)
    if any(x.startswith(f'{m}.') for x in os.listdir(out)): J = [j for j in J if j[1] != m]; 
    if not J: break
    l = rnd.choice(src[k]); s, w0, n0 = read(l); way, M, H0 = undirected(s); gone = {SIXNO[q] for q in a}; S = {SIXNO[q] for q in k[2]}; w = W[h]; NH = (NO[w[1]], NO[w[2]]); R = {HOMESIX} | (gone ^ S); had = sum(und.single(e, f) for e, f in M.items() if e < f); more = rnd.choice(MORE); lam, halo = rnd.choice((1, 4, 8)), rnd.choice((2, 6, 12)); size = max(100, len(R)); z = None; long = 0; first = None
    while size <= 420 and time.time() - t0 < sec:
        R = compact(M, R, size, lam, halo, rnd); z = ring_und(way, M, H0, R, 0, rnd, f'b{seed}', LONG if long else 2, drop=gone, newhome=NH, singles=None if more < 0 else more + sum(und.single(e, f) for e, f in M.items() if e < f and (und.SIXOF[e] in R or und.SIXOF[f] in R)))
        if z: break
        if z is not None:
            first = first or size; long += 1
            if long == 4: break
        size += 15 if z is None or long == 1 else 25
    c += 1; print(seed, m, h, 'from', k[0], k[1], f'bound {bound:.0f}, more singles {more}, first size not refuted {first}, stopped at {size}:', f'SET, singles {had} to {sum(und.single(e, f) for e, f in z[1].items() if e < f)}' if z else 'no', f'{time.time() - t0:.0f} s', flush=True)
    if z:
        W2, M2 = z; ROW = {i: ''.join(map(str, r)) for r, i in und.RNO.items()}; name = lambda e: f'{ROW[(e if e < 10080 else und.FI[at(0, e - 10080)]) // 2]}{"tT"[e % 2] if e >= 10080 else "sq"[e % 2]}'
        E = [(und.FI[w], und.LA[w]) for x, w in W2.items() if x != HOMESIX] + [NH]; g = f'{out}/{m}.{seed}.{c}'; open(g + '.new', 'w').write(f'{m} ' + ' '.join('-'.join(name(e) for e in p) for p in E) + '\n'); os.rename(g + '.new', g + '.ends')
