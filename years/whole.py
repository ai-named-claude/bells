"""whole.py P K : all 840 sixes at once, flows modulo P^K. For each beginning and end of a touch near 5040, and for sixes that stay out: can the numbers work out? (numpy)"""
import sys, random, time
import numpy as np
from stedman import *
from halls_twins import TWIN, HALLS
p, k = int(sys.argv[1]), int(sys.argv[2]); q = p ** k; t0 = time.time()
# laws with values modulo q: a(w) = a(v) + b(six of w). Potentials along a tree, then every other call gives one equation for the b's
comp = {0}; ps = np.zeros((10080, 840), dtype=np.int64); todo = [0]; eq = []
for v in todo:
    for w in nx[v]:
        if w not in comp: comp.add(w); ps[w] = ps[v]; ps[w][six[w]] += 1; todo.append(w)
eq = []; seen = set()
for v in range(10080):
    for w in nx[v]:
        d = (ps[v] - ps[w]) % q; d[six[w]] = (d[six[w]] + 1) % q
        if d.any():
            key = d.tobytes()
            if key not in seen: seen.add(key); eq.append(d)
print('equations', len(eq), f'{time.time() - t0:.0f} s', flush=True)
M = np.array(eq, dtype=np.int64); full = M
R_ = np.random.default_rng(1).integers(0, q, (900, len(eq))).astype(np.float64); M = np.rint(R_ @ M.astype(np.float64)).astype(np.int64) % q      # 900 random sums of the equations say the same (checked below)
# Smith-like elimination on the whole matrix: always a pivot of the lowest valuation
def vals(A):
    r = np.full(A.shape, k); 
    for e in range(k - 1, -1, -1): r[A % p ** (e + 1) != 0] = e
    return r
piv = []; rows_ = M; cols = np.arange(840); used = np.zeros(840, bool); order = []
e = 0
while rows_.shape[0] and e < k:
    hit = np.argwhere((rows_ % p ** (e + 1) != 0) & ~used[None, :]) if False else None
    A = rows_ % p ** (e + 1); A[:, used] = 0; nz = A.any(axis=1)
    if not nz.any(): e += 1; continue
    r = int(np.argmax(nz)); c = int(np.argmax(A[r] != 0)); x = rows_[r].copy(); x = x * pow(int(x[c]) // p ** e, -1, q) % q       # x[c] = p^e, all other entries in unused columns are multiples of p^e
    f = (rows_[:, c] // p ** e) % q; idx = np.flatnonzero(f); rows_[idx] = (rows_[idx] - np.outer(f[idx], x)) % q; used[c] = True; piv.append((c, e, x)); rows_ = rows_[rows_.any(axis=1)]
from collections import Counter
print('modulo', q, 'pivots by power', dict(Counter(e for c, e, x in piv)), 'free', 840 - len(piv), f'{time.time() - t0:.0f} s', flush=True)
def can(want):
    x = want % q
    for c, e, y in piv:
        if x[c] % p ** e: return False
        f = x[c] // p ** e
        if f: x = (x - f * y) % q
    return not x.any()
bad = sum(not can(full[z]) for z in range(0, len(full), 7)); print('equations that the sums do not cover:', bad, f'{time.time() - t0:.0f} s', flush=True)
home = six[at(3, 1)]; rnd = random.Random(1)
def test(way, gone): 
    kk, i, k2, j, m = way; want = np.ones(840, dtype=np.int64); want[list(gone)] = 0; return can(want - (ps[at(j, k2)] - ps[at(i, kk)]))
import glob, os
# do the two laws (halls.py, bells.py) say all? Every length from 5040 down to 4993 with all its beginnings: sets that the two laws allow (near.cpp) must be allowed here, and others chosen by chance must agree
from collections import Counter
from bells import W, A as AB
from halls_twins import hall
def two_laws(way, gone):
    kk, i, k2, j, m = way; s, t = at(i, kk), at(j, k2); h = Counter(g for x in gone for g in HALLS[x])
    if hall(ROWS[s][5]) == hall(S[t][0]):
        for g in HALLS[home]: h[g] += 1
    return not any(n % 2 for n in h.values()) and (len(gone) - (840 - m)) % 2 == 0 and all((sum(W[x][z] for x in range(840) if x not in gone) - AB[t][z] + AB[s][z]) % 8 == 0 for z in range(7))
yes = no = 0; bad = []
for f in sorted(glob.glob(os.environ['SETS'] + '/*')):
    name, l = os.path.basename(f).rsplit('.', 1); top, w4 = name.split(':'); way = next(w for w in ways(int(top)) if ''.join(map(str, w[:4])) == w4); L = [list(map(int, x.split())) for x in open(f)]; r = []
    for g in rnd.sample(L, min(12, len(L))):
        a = test(way, g); r.append(a); yes += a
        x = g[:-1] + [rnd.randrange(1, 840)]; b = test(way, x); c = two_laws(way, x)
        if b != c: bad.append((name, x))
        no += not b
    print(name, l, 'sixes out: allowed here too', sum(r), 'of', len(r), flush=True)
print('modulo', q, 'yes', yes, 'no', no, 'differences', len(bad), f'{time.time() - t0:.0f} s')
