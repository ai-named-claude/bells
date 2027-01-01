"""Written by the second reader, another instance of Claude. python3 open.py SIDES FROM TO
The same search WITHOUT assuming that the 18 outermost crossings are 18 different ones: start from the bare border of an n-gon, 2n loose ends
(corner k, middle k), half faces corner k..middle k with exactly 1 whole edge, middle k..corner k+1 with exactly 2. N crossings in all. Faces 3 or 6.
State: cyclic list of (gap, stub is a border end). Gaps of the border faces start at 3 and 2 and must close at 6; two border ends are never joined directly."""
import sys, time
from functools import lru_cache
from collections import Counter
sys.setrecursionlimit(10000)
n, N0, N1 = map(int, sys.argv[1:4])
ok = lambda s: s in (3, 6)
def low(g):
    S, L = len(g), sum(x for x, _ in g)
    if S % 2 or any(x > 5 for x, _ in g): return None
    return 3 * (sum(x >= 3 for x, _ in g) + 1) - L + S // 2
def split(g):
    m = len(g)
    for j in range(1, m):
        if g[0][1] and g[j][1]: continue
        if j == 1: A, fa = None, g[0][0] + 1
        else: A, fa = g[1:j-1] + ((g[j-1][0] + 1 + g[0][0], g[j-1][1]),), None
        if j == m-1: B, fb = None, g[m-1][0] + 1
        else: B, fb = g[j+1:m-1] + ((g[m-1][0] + 1 + g[j][0], g[m-1][1]),), None
        if A is None and not ok(fa) or B is None and not ok(fb): continue
        yield j, A, B
vert = lambda g: ((0, 0), (0, 0), (g[0][0] + 1, 0)) + g[1:-1] + ((g[-1][0] + 1, g[-1][1]),)
def ways(A, B, V):
    if A is None and B is None: return [(0, 0)] if V == 0 else []
    if A is None: return [(0, V)]
    if B is None: return [(V, 0)]
    a, b = low(A), low(B)
    if a is None or b is None: return []
    return [(v, V - v) for v in range(max(a, a % 3), V - max(b, 0) + 1, 3)]
def count(g, V):
    l = low(g)
    if l is None or V < l or (V - l) % 3: return 0
    return cnt(min(g[i:] + g[:i] for i in range(len(g))), V)
@lru_cache(None)
def cnt(g, V):
    t = 0
    for j, A, B in split(g):
        for a, b in ways(A, B, V):
            x = 1 if A is None else count(A, a)
            if x: t += x * (1 if B is None else count(B, b))
    if V: t += count(vert(g), V - 1)
    return t
def fills(st, g, V, z):
    if not count(g, V): return
    for j, A, B in split(g):
        for a, b in ways(A, B, V):
            if A is not None and not count(A, a) or B is not None and not count(B, b): continue
            LA = [[]] if A is None else list(fills(st[1:j], A, a, z))
            for y in ([[]] if B is None else fills(st[j+1:], B, b, z + a)):
                for x in LA: yield [(st[0], st[j])] + x + y
    if V:
        for r in fills([(z, 3), (z, 2), (z, 1)] + st[1:], vert(g), V - 1, z + 1): yield [(st[0], (z, 0))] + r
st = [s for k in range(n) for s in (('C', k), ('M', k))]; g = ((3, 1), (2, 1)) * n; t0 = time.time()
for N in range(N0, N1 + 1):
    c = count(g, N); print(f'{n}-gon, {N} crossings in all: {c} fillings', f'{time.time()-t0:.1f}s', flush=True)
    if not c: continue
    res = Counter(); ex = []
    for J in fills(st, g, N, 0):
        m = {}
        for a, b in J: m[a] = b; m[b] = a
        used = 0; end = []
        for k in range(n):
            h = m['C', k]
            while isinstance(h[0], int): used += 1; h = m[h[0], h[1] ^ 2]
            end.append(h)
        good = all(end[k] == ('M', (k-1) % n) for k in range(n)); loop = used != 2 * N
        # the ring: walk along the half faces
        ringset = []
        for k in range(n):
            x = m['C', k][0]; u = m['M', k][0]; ringset += [x, u]
            # middle vertex y: from u walk to corner k+1 along the half face
            for s in (1, -1):
                h = m['M', k]; p = [h[0]]; h = m[h[0], (h[1] + s) % 4]
                while isinstance(h[0], int): p.append(h[0]); h = m[h[0], (h[1] + s) % 4]
                if h == ('C', (k+1) % n): assert len(p) == 3, p; y = p[1]
                else: assert h == ('C', k) and len(p) == 2
            ringset.append(y)
        d = len(set(ringset)); res[f'ring of {d}', 'good' if good and not loop else 'loop' if good else 'wrong ends'] += 1
        if good and not loop and d < 3*n: ex.append((d, J))
    for k, v in sorted(res.items()): print('    ', *k, v)
    for d, J in ex[:2]: print('      pinched:', d, J)
    print(f'     {time.time()-t0:.1f}s')
