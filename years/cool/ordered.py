#!/usr/bin/env python3
"""ordered.py SYSTEM INV.npz TOUCHES SELECTIONS OUT : what the laws of an ordered touch (order.py) say. First the control: every finished touch, with its singles, must obey them. Then for every selection (changes way k a,b,c): the least number of singles with which they can be obeyed (0 to 4).
OUT: "least changes way a,b,c" """
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '..')]
import numpy as np
from collections import Counter
from order import load
class Laws:
    def __init__(me, sysf, inv):
        me.nq, me.W, me.J, me.P, me.N, me.comp, me.k = load(sysf); z = np.load(inv); me.v = z['v2']; me.Y = z['y2'].astype(np.int64); me.mod = 2 ** me.v; ne = len(me.J); s = 1 - 2 * np.array(me.P); me.E = (me.Y[:, me.comp] * s) % me.mod[:, None]
        me.six = me.Y[:, me.k:] % me.mod[:, None]; me.all = me.six.sum(axis=1); me.first = {}
        for i, w in enumerate(me.W): me.first.setdefault(w[0], i)
        me.singles = sorted({(min(e, f), max(e, f)) for e in range(ne) for f in me.N[e] if me.P[e] == me.P[f]}); S = np.array(me.singles); me.S = (me.E[:, S[:, 0]] + me.E[:, S[:, 1]]) % me.mod[:, None]
    def need(me, way, gone):
        """what the singles must add up to"""
        e, f = me.W[way][1:3]; return (me.E[:, e] + me.E[:, f] - me.all + me.six[:, [q - 1 for q in gone]].sum(axis=1)) % me.mod if 0 else (-(me.all - me.six[:, [q - 1 for q in gone]].sum(axis=1)) + me.E[:, e] + me.E[:, f]) % me.mod
if __name__ == '__main__':
    from toset_fun import Sets
    import ring
    L = Laws(sys.argv[1], sys.argv[2]); T = Sets(sys.argv[1]); print(len(L.singles), 'singles,', len({tuple(x) for x in L.S.T}), 'effects'); eff = Counter(tuple(x) for x in L.S.T)
    import und; from grow import read
    NO = {}; f = T.f
    for i in range(10080): NO[und.end(tuple(map(int, f[i].split()[0])), int(f[i].split()[1]))] = i
    for i in (10080, 10081): NO[und.TWIN[und.end(tuple(map(int, f[i].split()[0])), int(f[i].split()[1]))]] = i
    good = bad = 0
    for l in open(sys.argv[3]):
        l = l.strip(); s, w0, n0 = read(l); way, M, H0 = und.undirected(s); gone = [int(x) for x in T.stay(l).split(',')]; sg = [(NO[e], NO[g]) for e, g in M.items() if e < g and und.single(e, g)]; assert len(sg) == l.split()[3].count('s')
        tot = sum((L.E[:, a] + L.E[:, b] for a, b in sg), np.zeros(len(L.v), np.int64)) % L.mod; ok = (tot == L.need(T.way(l), gone)).all(); good += ok; bad += not ok
    print('finished touches that obey:', good, 'that do not:', bad, flush=True); assert not bad
    U = [np.array(x) for x in eff]; one = set(eff); two = set()
    M_ = L.mod
    A = np.array(list(eff)); 
    for a in A: two.update(map(tuple, (A + a) % M_))
    print('sums of two singles', len(two), flush=True); out = open(sys.argv[5], 'w'); C = Counter()
    for l in open(sys.argv[4]):
        n, w, k, a = l.split(); g = [int(x) for x in a.split(',')]; t = tuple(L.need(int(w), g)); least = 9
        if not any(t): least = 0
        elif t in one: least = 1
        elif t in two: least = 2
        elif int(n) < 5023 and any(tuple((np.array(t) - x) % M_) in two for x in A): least = 3
        C[int(n), int(w), least] += 1; out.write(f'{least} {n} {w} {a}\n')
    for x in sorted(C): print(*x, C[x])
