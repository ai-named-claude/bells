#!/usr/bin/env python3
"""lawsat.py SECONDS NUMBER... : do the two laws (exclude.py) leave any set of sixes that may stay out in a touch of NUMBER changes? For numbers so far below 5040 that exclude.py can't try all sets; asks kissat.
For each beginning and end: 'none' (impossible, proved by the solver), a set of sixes, or '?' (no answer in time). Every set is added up again before it is printed."""
import sys, subprocess, itertools, concurrent.futures as F
from exclude import *
def formula(lost, h, w):
    nv = 840; cl = [[-(FIRST + 1)]]
    def new():
        nonlocal nv; nv += 1; return nv
    def xor(a, b):
        z = new(); cl.extend([[-a, -b, -z], [a, b, -z], [a, -b, z], [-a, b, z]]); return z
    for i in range(70):                                                             # halls: even or odd
        L = [x + 1 for x in range(840) if KEY[x][0] >> i & 1 and x != FIRST]; a = L[0]
        for b in L[1:]: a = xor(a, b)
        cl.append([a if h >> i & 1 else -a])
    prev = [None] * (lost + 2); prev[0] = True                                      # exactly 'lost'
    for x in OTHERS:
        cur = prev[:]
        for k in range(lost + 1, 0, -1):
            p, q = prev[k], prev[k - 1]
            if q is None: continue
            z = new(); cur[k] = z; v = x + 1
            if q is True: cl.append([-v, z])
            else: cl.append([-v, -q, z]); cl.append([-z, q] + ([p] if p else []))
            if p: cl.append([-p, z])
            cl.append([-z, v] + ([p] if p else []))
        prev = cur
    cl.append([prev[lost]]); cl.append([-prev[lost + 1]])
    for z in range(7):                                                              # bells: a walk through eight states
        need = (w >> (4 * z)) & 7; st = [new() for _ in range(8)]; cl.append([st[0]]); cl.extend([-s] for s in st[1:])
        for x in OTHERS:
            d = WEIGHT[x][z] % 8
            if not d: continue
            t = [new() for _ in range(8)]
            for s in range(8): cl.append([-st[s], x + 1, t[s]]); cl.append([-st[s], -(x + 1), t[(s + d) % 8]])
            for s in range(8):
                for r in range(s): cl.append([-t[s], -t[r]])
            st = t
        cl.append([st[need]])
    return nv, cl
def ask(job):
    n, lost, h, w, names, sec = job; nv, cl = formula(lost, h, w); r = subprocess.run(['kissat', '-q', f'--time={sec}'], input=f'p cnf {nv} {len(cl)}\n' + '\n'.join(' '.join(map(str, c)) + ' 0' for c in cl) + '\n', capture_output=True, text=True)
    if r.returncode == 20: return n, lost, names, 'none'
    if r.returncode != 10: return n, lost, names, '?'
    on = {int(x) for l in r.stdout.splitlines() if l[0] == 'v' for x in l.split()[1:]}; L = [x for x in range(840) if x + 1 in on]; s = (0, 0)
    for x in L: s = plus(s, KEY[x])
    assert len(L) == lost and s == (h, w); return n, lost, names, L
if __name__ == '__main__':
    sec = int(sys.argv[1]); jobs = [(n, lost, h, w, names, sec) for n in map(int, sys.argv[2:]) for (lost, h, w), names in sorted(ends(n).items())]; print(len(jobs), 'questions', flush=True)
    with F.ProcessPoolExecutor(26) as ex:
        for f in F.as_completed([ex.submit(ask, j) for j in jobs]): n, lost, names, a = f.result(); print(n, 'sixes out', lost, 'ends', names[0], 'and', len(names) - 1, 'more:', a, flush=True)
