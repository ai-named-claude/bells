#!/usr/bin/env python3
"""weaveset.py SYSTEM WEAVE SETS OUTDIR SECONDS PER WORKERS : WEAVE is weave.cpp, compiled; each set (line "n 0 ways"; sixes left out stay) is woven into one touch; PER sets for each length; two settings"""
import sys, os, random, subprocess, concurrent.futures as F
sysf, weave = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); f = open(sysf); nq, nf, ne, ng = map(int, f.readline().split()); W = [tuple(map(int, f.readline().split())) for _ in range(nf)]; first = {}
for i, w in enumerate(W): first.setdefault(w[0], i)
sets, out, sec, per, workers = sys.argv[3], sys.argv[4], sys.argv[5], int(sys.argv[6]), int(sys.argv[7]); os.makedirs(out, exist_ok=True); by = {}; rnd = random.Random(1)
for l in open(sets):
    s = l.split(' :')[0].split(); n = int(s[0]); st = list(map(int, s[2:]))
    if len(st) == nq: by.setdefault(n, {}).setdefault(tuple(q for q in range(1, nq) if W[first[q] + st[q]][1] < 0), []).append(st)
jobs = []
for n, d in sorted(by.items()):
    K = sorted(d); rnd.shuffle(K)
    for i, k in enumerate(K[:per]): jobs += [(n, i, k, rnd.choice(d[k]), j) for j in range(2)]
def go(job):
    n, i, k, st, j = job; b = f'{out}/{n}.{i}.{j}'; open(b + '.start', 'w').write(f'{n} 0 ' + ' '.join(map(str, st)) + '\n'); p, T = (('14 3 .2 10', '0.6 0.8 1.0 1.2 1.4 1.6 1.8 2.0 2.2'), ('14 1.5 .1 8', '0.5 0.7 0.9 1.1 1.3 1.5 1.7 1.9 2.1'))[j]
    env = {'PATH': os.environ['PATH'], 'HOME6': str(st[0]), 'STAY': ','.join(map(str, k)) or '0'}
    r = subprocess.run([weave, sysf, b + '.t', str(rnd.randrange(10**6)), sec, '400', *p.split(), str(n), str(n), b + '.start', *T.split()], env=env, capture_output=True, text=True); L = [x for x in r.stderr.split('\n') if 'changes' in x]; t = [x for x in r.stderr.split('\n') if x.startswith('  T')]
    return n, i, j, L[-1] if L else '-', ' '.join(f'{x.split()[1]}:{x.split()[3]}/{x.split()[7]}' for x in t[::3])
with F.ThreadPoolExecutor(workers) as ex:
    for r in ex.map(go, jobs): print(*r, flush=True)
