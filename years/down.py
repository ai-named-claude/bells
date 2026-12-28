"""down.py COVERS FOLDER SECONDS SEED LIMIT NUMBERS : from high sets of rounds to lower numbers for which there is no set yet (one line of numbers in the file NUMBERS). As shift.py; a number below 5000 leaves out more sixes, so an allowed set
is joined with sets that add up to nothing, or the solver chooses the sixes itself (and has to, for the remainders 1 and 4 modulo 12, for which there is no allowed set of up to six)."""
import sys, os, random, time, glob
from bend import *
from chain import load
from ends import NB
from und import FI, LA, ends_of, directed, undirected, ring_und, compact
from palin import SE
from climb5 import save
if __name__ == '__main__':
    F, out, sec, seed, lim = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]); NEED = [int(x) for x in open(sys.argv[6]).read().split()]; rnd = random.Random(seed); t0 = time.time(); log = {}; state = {}; wayof = {}; A = {}
    for f in os.listdir(SE): name, l = f.rsplit('.', 1); top, w = name.split(':'); A.setdefault((int(top) % 12, w), []).append((int(l), [frozenset(map(int, x.split())) for x in open(f'{SE}/{f}')]))
    ZERO = {l: q for l, q in A[0, '1313']}
    while time.time() - t0 < sec:
        N = [n for n in NEED if not os.path.exists(f'{out}/{n}.cover')]
        if not N: break
        for f in sorted(glob.glob(F + '/*.cover')):
            if f not in state:
                st = load(f); a, v, c = st.get(HOMESIX, (0, 0, 0))
                W, M, H0 = undirected(st); a, v, c = st.get(HOMESIX, (0, 0, 0)); state[f] = W, M, H0, frozenset(x for x in range(840) if x not in st); wayof[f] = None if a == v else (S[v][1], ROWS[v].index(HOME), S[a][1], ROWS[a].index(HOME))
        n = rnd.choice(N); w = rnd.choice([w for w in ways(n) if w[4] < 840]); k, i, k2, j, m = w; L = 840 - m; closed = (k, i) == (k2, j); H = None if closed else ends_of(w); same = [f for f in sorted(state) if any(x[4] < 840 and ((x[0], x[1]) == (x[2], x[3]) if wayof[f] is None else x[:4] == wayof[f]) for x in ways(n))]
        if same and rnd.random() < .85: f = rnd.choice(same); w = next(x for x in ways(n) if x[4] < 840 and ((x[0], x[1]) == (x[2], x[3]) if wayof[f] is None else x[:4] == wayof[f])); k, i, k2, j, m = w; L = 840 - m; closed = wayof[f] is None; H = None if closed else ends_of(w); keep = True
        else: f = rnd.choice(sorted(state)); keep = False
        W, M, H0, S0 = state[f]
        for _ in range(2):
            R = compact(M, [rnd.choice([x for x in W if x != HOMESIX])], rnd.choice((60, 100, 140)), rnd.choice((1, 4, 8)), 4, rnd) - S0 - {HOMESIX}; z = ring_und(W, M, H0, R, 0, rnd, f'o{seed}', 4, drop=set())
            if z: W, M = z
        state[f] = W, M, H0, S0; B = [(l, q) for l, q in A.get((n % 12, f'{k}{i}{k2}{j}'), []) if L == l or L - l >= 4 and (L - l) % 2 == 0]; drop = None; how = 'keep' if keep else 'free'
        if B and not keep and rnd.random() < .15:
            for _ in range(200):
                l, q = rnd.choice(B); s = max(rnd.sample(q, min(len(q), 300)), key=lambda s: len(s & S0) + rnd.random()); r = L - l; core = s | S0 | {HOMESIX}
                while r:
                    z = rnd.choice([z for z in (4, 6) if z <= r and r - z != 2]); t = max(rnd.sample(ZERO[z], 40), key=lambda t: (not t & s, sum(NB[x].get(y, 0) for x in t for y in core))); s = s | t; r -= z
                if len(s) == L and (closed or HOMESIX not in s): drop = set(s); how = 'fixed'; break
        lam = rnd.choice((1, 4, 8, 30)); R = (set() if keep else {HOMESIX}) | S0 | (drop or set()); more = L - len(S0)
        if keep and more >= 4 and rnd.random() < .7: R = {rnd.randrange(840)} | set(rnd.sample(sorted(S0), rnd.randint(0, len(S0) // 2)))          # sets that add up to nothing can stay out anywhere
        size = rnd.choice((120, 140, 160, 180, 200)); z = None; b = os.path.basename(f).split('.')[0]
        while not z and size <= 250:
            R = compact(M, R, size, lam, 2, rnd); t = time.time(); z = ring_und(W, M, H and H0, R, len(R & S0) + more if drop is None else 0, rnd, f'o{seed}', lim, drop=drop, newhome=H, exact=True); g = log.setdefault((how, size // 50 * 50, 'yes' if z else 'no' if z is None else 'late'), [0, 0.]); g[0] += 1; g[1] += time.time() - t; size += 20 if z is None else 35
        if not z: continue
        st = directed(*z, H); assert len(st) == m; print(seed, n, 'found from', b, how, f'{time.time() - t0:.0f} s, area {len(R)}', flush=True); save(out, n, st, seed)
    print(seed, {f'{a} {s} {b}': (x, round(y)) for (a, s, b), (x, y) in sorted(log.items())}, flush=True)
