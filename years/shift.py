"""shift.py COVERS FOLDER SECONDS SEED LIMIT SMALL NUMBER,NUMBER... : from a set of rounds for one length to a length near it. COVERS/N.cover or N.SEED.cover have 834 or 836 sixes and the ends for N. The allowed sets for the new length often share
most of their sixes with the set that is out now, so only the ends of the six of rounds and a few sixes have to change. First some areas elsewhere are rung again (so that every attempt begins differently), then as in fixed3.py."""
import sys, os, random, time, glob
from bend import *
from chain import load
from ends import NB
from und import FI, LA, ends_of, directed, undirected, ring_und, compact
from palin import SE
from fixed2 import allowed
from climb5 import save
if __name__ == '__main__':
    F, out, sec, seed, lim, small = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]); A = allowed(SE); N = [int(x) if '@' not in x else x for x in sys.argv[7].split(',')]
    for x in N:                                                                            # '5007@5009': sets of rounds for 5007 on the way to 5009, only with the allowed sets that are nearest to one for 5009
        if isinstance(x, str): a, b = map(int, x.split('@')); G = [set(s) for w, l, q in A[b] for s in q]; v = [(w, l, [(min(len(s ^ t) for t in G), s) for s in q]) for w, l, q in A[a]]; m = min(d for w, l, q in v for d, s in q); A[x] = [(w, l, [s for d, s in q if d == m]) for w, l, q in v if any(d == m for d, s in q)]; print(x, 'differ in', m, 'sets', sum(len(q) for w, l, q in A[x]), flush=True) if int(sys.argv[4]) % 100 == 1 else 0
    N0 = N[:]; rnd = random.Random(seed); t0 = time.time(); log = {}; T = {}; best = {}; state = {}
    if 5016 in N:                                                                          # begins and ends at the same row of the same kind of six: the six of rounds becomes one like all others
        from palin import on_ends; from und import SIXOF, WAYS
        q = {frozenset(map(int, x.split())) for x in open(f'{SE}/5040:1313.4')}; todo = list(q); G = []
        for g in ((2, 1, 3, 4, 5, 6, 7), (2, 3, 4, 5, 6, 7, 1)): e = on_ends(g); G.append([SIXOF[e[FI[WAYS[x][0]]]] for x in range(840)])
        while todo:
            s = todo.pop()
            for m in G:
                y = frozenset(m[x] for x in s)
                if y not in q: q.add(y); todo.append(y)
        assert len(q) == 10080; A[5016] = [(None, 4, [set(s) for s in q])]
    while time.time() - t0 < sec and N:
        N = [n for n in N if not os.path.exists(f'{out}/{n}.cover')]
        if not N: break
        for f in sorted(glob.glob(F + '/*.cover')):
            if f in state: continue
            W, M, H = undirected(load(f)); S0 = frozenset(x for x in range(840) if x not in W and x != HOMESIX); state[f] = W, M, H, S0
            for n in N0:
                for ch, (w, l, q) in enumerate(A[n]):
                    v = sorted(((len(set(s) ^ S0), sorted(s)) for s in q))
                    if v[0][0]: best[f, n, ch] = v[0][0], [s for a, s in v if a <= v[0][0] + 1]                   # 0: it is there already
        K = sorted((k for k in best if k[1] in N), key=str); f, n, ch = rnd.choices(K, [1.7 ** -best[k][0] for k in K])[0]; m = os.path.basename(f).split('.')[0]; W, M, H0, S0 = state[f]
        for _ in range(3):                                                              # another way through some area without unused sixes
            R = compact(M, [rnd.choice([x for x in W if x != HOMESIX])], rnd.choice((60, 100, 140)), rnd.choice((1, 4, 8)), 4, rnd) - S0 - {HOMESIX}; z = ring_und(W, M, H0, R, 0, rnd, f'r{seed}', 4, drop=set())
            if z: W, M = z
        state[f] = W, M, H0, S0; wy, l, q = A[n][ch]
        drop = set(rnd.choice(best[f, n, ch][1])); H = ends_of(wy) if wy else None; lam = rnd.choice((1, 4, 8, 30)); R = {HOMESIX} | drop | S0; size = 45; z = None
        while size <= small:
            R = compact(M, R, size, lam, 2, rnd); z = ring_und(W, M, H and H0, R, 0, rnd, f'r{seed}', 2, drop=drop, newhome=H)
            if z is not None: break
            size += 15
        T.setdefault((m, str(n)), []).append(size)
        if size > small: continue
        while not z and size <= small + 60:
            t = time.time(); z = ring_und(W, M, H and H0, R, 0, rnd, f'r{seed}', lim, drop=drop, newhome=H); g = log.setdefault((l, size, 'yes' if z else 'no' if z is None else 'late'), [0, 0.]); g[0] += 1; g[1] += time.time() - t
            if not z: size += 25; R = compact(M, R, size, lam, 2, rnd)
        if z: st = directed(*z, H); assert len(st) == 840 - l and not drop & set(st); print(seed, n, 'FOUND from', os.path.basename(f), f'{time.time() - t0:.0f} s, area {len(R)}', flush=True); via = isinstance(n, str); n0 = int(str(n)[:4]); 0 if via else save(out, n0, st, seed); open(f'{F}/{n0}.{seed}{int(time.time() - t0) if via else 0}.cover', 'w').write(' '.join(f'{a}:{v}:{c}' for x, (a, v, c) in sorted(st.items()))); N = [x for x in N if x != n or via]
    print(seed, 'smallest areas', {f'{a}->{b}': sorted(v)[:6] for (a, b), v in sorted(T.items())}, {f'{a} {s} {b}': (x, round(y)) for (a, s, b), (x, y) in sorted(log.items())}, flush=True)
