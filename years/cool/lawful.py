#!/usr/bin/env python3
"""lawful.py SYSTEM EACH SECONDS SEED NUMBER... : selections of sixes that may stay out under the two laws (../lawsat.py), EACH different ones for every way of the six of rounds, in the numbering of flat.py: "changes way left_out a,b,c" """
import sys, os, random, subprocess, concurrent.futures as F; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from lawsat import *
import flat
def main():
    sysf, each, sec, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); f = open(sysf); nq, nf, ne, ng = map(int, f.readline().split()); W = [tuple(map(int, f.readline().split())) for _ in range(nf)]; rest = f.read().split('\n')[ne:]
    NO = {}; mine = {}; way = {frozenset(w[1:3]): i for i, w in enumerate(W) if w[0] == 0}
    for i in range(10080): r, k = rest[i].split(); NO[tuple(map(int, r)), int(k)] = i
    for w in W:
        if w[1] >= 0 and w[0]: r, k = rest[w[1]].split(); mine[SIX[frozenset(six(tuple(map(int, r)), QUICK if k == '1' else SLOW))]] = w[0]
    assert len(mine) == 839 and FIRST not in mine; jobs = []
    for n in map(int, sys.argv[5:]):
        for (lost, h, w), names in sorted(ends(n).items()):
            found = set()
            for (k, i, k2, j) in names:
                a = next(s for s in STATE if (s[1] is QUICK) == (k == 'quick') and N[s] == FIRST and STATE[s][i] == HOME); b = next(s for s in STATE if (s[1] is QUICK) == (k2 == 'quick') and N[s] == FIRST and STATE[s][j] == HOME)
                e = {NO[STATE[a][5], int(k == 'quick')], NO[b[0], int(k2 == 'quick')]}
                if len(e) == 1: e.add(10080 if rest[10080].split()[1] == str(int(k == 'quick')) else 10081)
                found.add(way[frozenset(e)])
            jobs += [(n, lost, h, w, sorted(found), sec, seed * 1000 + t) for t in range(each)]
    with F.ProcessPoolExecutor(int(os.environ.get('WORKERS', '26'))) as ex:
        for f in F.as_completed([ex.submit(draw, j) for j in jobs]):
            n, lost, ws, L = f.result()
            if L: print(n, ws[hash((n, L[0], L[1])) % len(ws)], lost, ','.join(str(mine[x]) for x in L), flush=True)
def draw(job):
    n, lost, h, w, ws, sec, seed = job; rnd = random.Random(seed); nv, cl = formula(lost, h, w); p = list(range(1, nv + 1)); rnd.shuffle(p); cl = [[(p[abs(x) - 1] if x > 0 else -p[abs(x) - 1]) for x in c] for c in cl]; rnd.shuffle(cl)
    r = subprocess.run(['kissat', '-q', f'--time={sec}', f'--seed={seed}', '--sat'], input=f'p cnf {nv} {len(cl)}\n' + '\n'.join(' '.join(map(str, c)) + ' 0' for c in cl) + '\n', capture_output=True, text=True)
    if r.returncode != 10: return n, lost, ws, None
    on = {int(x) for l in r.stdout.splitlines() if l[0] == 'v' for x in l.split()[1:]}; L = [x for x in range(840) if p[x] in on]; s = (0, 0)
    for x in L: s = plus(s, KEY[x])
    assert len(L) == lost and s == (h, w); return n, lost, ws, L
if __name__ == '__main__': main()
