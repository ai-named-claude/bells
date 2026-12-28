"""less.py FOLDERS OUT SECONDS SEED NUMBERS : from high sets of rounds to lower ones with the same beginning and end. Four or six sixes that add up to nothing under both laws (near.cpp) and lie near each other are taken out together, and a small
area round them is rung again (und.py). Each try takes seconds. So a set for n gives sets for n - 24, n - 36, n - 48 ... Writes every set that a number of the file NUMBERS needs."""
import sys, os, random, time, glob
from bend import *
from chain import load
from ends import NB
from und import FI, WAYS, SIXOF, directed, undirected, ring_und, compact
from palin import SE, on_ends
from climb5 import save
if __name__ == '__main__':
    F, out, sec, seed, NEED = sys.argv[1].split(','), sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), [int(x) for x in open(sys.argv[5]).read().split()]; rnd = random.Random(seed); t0 = time.time(); log = {}; found = []; ZERO = {}
    for l in (4, 6): ZERO[l] = [tuple(map(int, x.split())) for x in open(f'{SE}/5040:1313.{l}')]
    def zero(l, S0):
        """a set of l sixes that adds up to nothing, renamed at random, near itself or near the sixes that are out"""
        best = None
        for _ in range(3):
            g = list(HOME); rnd.shuffle(g); e = on_ends(g); m = lambda x: SIXOF[e[FI[WAYS[x][0]]]]
            for s in rnd.sample(ZERO[l], 60):
                s = {m(x) for x in s}
                if s & S0 or HOMESIX in s: continue
                c = sum(NB[x].get(y, 0) for x in s for y in s | S0) + 2 * rnd.random()
                if not best or c > best[0]: best = c, s
        return best and best[1]
    while time.time() - t0 < sec:
        C = {}
        for f in F + [out]:
            for x in glob.glob(f + '/*.cover'): C.setdefault(int(os.path.basename(x).split('.')[0]), []).append(x)
        N = [n for n in NEED if not any(n + 60 * d in C for d in range(14))]; K = [(n, d) for n in N for d in range(2, 9) if n + 12 * d in C]
        if not K: break
        n, d = rnd.choices(K, [2. ** -d for _, d in K])[0]; f = rnd.choice(C[n + 12 * d]); st = load(f); W, M, H = undirected(st); S0 = {x for x in range(840) if x not in st}; t1 = time.time(); m = n + 12 * d; tries = 0
        while m > n and time.time() - t1 < 150:
            left = (m - n) // 12; l = 4 if left == 2 or left == 4 else 6 if left == 3 else rnd.choice((4, 6)); s = zero(l, S0); tries += 1
            if not s: continue
            R = set(s); size = rnd.choice((60, 80)); z = None; lam = rnd.choice((1, 4, 8, 30))
            while z is None and size <= 200: R = compact(M, R, size, lam, 2, rnd) - (S0 - s) ; z = ring_und(W, M, H, R, 0, rnd, f'l{seed}', 3, drop=s); size += 20
            g = log.setdefault((l, size - 20, 'yes' if z else 'no' if z is None else 'late'), [0]); g[0] += 1
            if not z: continue
            W, M = z; S0 |= s; m -= 6 * l; new = directed(W, M, H); assert len(new) == 840 - len(S0); save(out, m, new, seed)
            if m == n: found.append(n)
    print(seed, 'found', found, {' '.join(map(str, k)): v[0] for k, v in sorted(log.items())}, flush=True)
