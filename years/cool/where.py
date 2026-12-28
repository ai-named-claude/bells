#!/usr/bin/env python3
"""where.py SYSTEM TOUCHES OUT WAY SEED SECONDS SELECTION... : where must a finished touch change, if the six of rounds is to have WAY and just the sixes of SELECTION (a,b,c) stay out? (numbers of flat.py; needs scipy)
A linear program with all sixes free: ways and calls may be fractions, and as few sixes as possible (with small random weights) get another way. That is a lower bound for the change, and its sixes are the area to begin with: areas chosen by nearness alone
fail at once, even with 500 of the 840 sixes. Writes lines to OUT (TOUCHES may also be finished sets, weave.cpp with PAIRS=1): "bound | selection | touch | six:how much ..." """
import sys, os, random, time; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '..')]
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix
from toset_fun import Sets
def system(sysf):
    f = open(sysf); nq, nf, ne, ng = map(int, f.readline().split()); W = [tuple(map(int, f.readline().split())) for _ in range(nf)]; J = [tuple(map(int, f.readline().split())) for _ in range(ne)]; first = {}
    for i, w in enumerate(W): first.setdefault(w[0], i)
    links = sorted({(min(e, x), max(e, x)) for e in range(ne) for x in J[e][2:] if x >= 0}); return nq, W, ne, first, links
if __name__ == '__main__':
    sysf, touches, out, wy, seed, sec = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), float(sys.argv[6]); rnd = random.Random(seed); t0 = time.time(); T = Sets(sysf); nq, W, ne, first, links = system(sysf)
    L = sorted({l.strip() for l in open(touches) if len(l.split()) == 4 or ' :' in l}); jobs = [(l, s) for l in L for s in sys.argv[7:]]; rnd.shuffle(jobs); V = [i for i, w in enumerate(W) if w[1] >= 0 and w[0]]; col = {i: k for k, i in enumerate(V)}; m = len(V)
    for l, sel in jobs:
        if time.time() - t0 > sec: break
        gone = {int(x) for x in sel.split(',')}; st = T.cut(l) if ' :' not in l else [int(x) for x in l.split(' :')[0].split()[2:]]; old = {first[q] + st[q] for q in range(1, nq)}; use = {}; r, c, v, b = [], [], [], []
        for i in V:
            for e in W[i][1:3]: use[e] = i
        for k, (a, z) in enumerate(links): r += [a, z]; c += [m + k, m + k]; v += [1, 1]; 
        b = [0.] * ne
        for e, i in use.items(): r.append(e); c.append(col[i]); v.append(-1)
        for e in W[wy][1:3]: b[e] = 1.
        for i in V: r.append(ne + W[i][0] - 1); c.append(col[i]); v.append(1)
        b += [0. if q in gone else 1. for q in range(1, nq)]; cost = np.zeros(m + len(links))
        for i in V: cost[col[i]] = 0 if i in old else 1 + .02 * rnd.random()
        t = time.time(); z = linprog(cost, A_eq=csr_matrix((v, (r, c)), shape=(ne + nq - 1, m + len(links))), b_eq=b, bounds=(0, 1), method='highs')
        if z.status != 0: print(seed, 'status', z.status, z.message[:80], flush=True); continue
        move = {}
        for i in V:
            if i not in old and z.x[col[i]] > 1e-6: move[W[i][0]] = move.get(W[i][0], 0) + z.x[col[i]]
        whole = sum(abs(x - round(x)) < 1e-6 for x in z.x); open(out, 'a').write(f'{sum(move.values()):.2f} | {sel} | {l} | ' + ' '.join(f'{q}:{x:.3f}' for q, x in sorted(move.items())) + '\n')
        print(seed, f'{time.time() - t:.1f} s: change {sum(move.values()):.2f} in {len(move)} sixes; whole numbers {whole} of {len(z.x)}', l[:8], sel, flush=True)
