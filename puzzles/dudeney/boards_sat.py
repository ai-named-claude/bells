"""Writes CNF files for Dudeney's crowded boards.  python3 boards_sat.py crowded TOTAL KNIGHTS | letters TOTAL | trees ROWS  > file.cnf"""
import sys, itertools
cl = []; nv = 0
def var():
    global nv; nv += 1; return nv
def atmost1(xs):
    for a, b in itertools.combinations(xs, 2): cl.append([-a, -b])
def counter(xs, k):
    """sorted counts: returns c[1..k+1], c[j] true if at least j of xs are true (both directions, totalizer)"""
    if len(xs) == 1: return [xs[0]]
    m = len(xs)//2; a, b = counter(xs[:m], k), counter(xs[m:], k); n = min(len(a)+len(b), k+1); r = [var() for _ in range(n)]
    for i in range(len(a)+1):
        for j in range(len(b)+1):
            if i+j >= 1: cl.append(([-a[i-1]] if i else []) + ([-b[j-1]] if j else []) + [r[min(i+j, n)-1]])
            if i+j < n: cl.append(([a[i]] if i < len(a) else []) + ([b[j]] if j < len(b) else []) + [-r[i+j]])
    return r
def least(xs, k): cl.append([counter(xs, k)[k-1]])
def lines(n):
    L = [[(y, x) for x in range(n)] for y in range(n)] + [[(y, x) for y in range(n)] for x in range(n)]
    D = [[(y, x) for y in range(n) for x in range(n) if x-y == d] for d in range(1-n, n)] + [[(y, x) for y in range(n) for x in range(n) if x+y == d] for d in range(2*n-1)]
    return L, D
what = sys.argv[1]
if what == 'crowded':
    total, kn = int(sys.argv[2]), int(sys.argv[3]); L, D = lines(8); C = list(itertools.product(range(8), repeat=2))
    Q, R, B, N = ({c: var() for c in C} for _ in range(4))
    for c in C: atmost1([Q[c], R[c], B[c], N[c]])
    for l in L: atmost1([Q[c] for c in l]); atmost1([R[c] for c in l])
    for l in D: atmost1([Q[c] for c in l]); atmost1([B[c] for c in l])
    for (y, x) in C:
        for dy, dx in ((1, 2), (2, 1), (1, -2), (2, -1)):
            if (y+dy, x+dx) in N: cl.append([-N[y, x], -N[y+dy, x+dx]])
    opt = dict(a.split('=') for a in sys.argv[4:])          # Q=8 R=8 B=14: at least so many;  N=24: at most so many knights;  turn=1: the same after a half turn
    for nm, v in (('Q', Q), ('R', R), ('B', B)):
        if nm in opt: least([v[c] for c in C], int(opt[nm]))
    if 'N' in opt: cl.append([-counter([N[c] for c in C], int(opt['N']))[int(opt['N'])]])
    if 'turn' in opt:
        for v in (Q, R, B, N):
            for (y, x) in C: cl.append([-v[y, x], v[7-y, 7-x]])
    least([v[c] for v in (Q, R, B, N) for c in C], total); least([N[c] for c in C], kn)
elif what == 'letters':
    total = int(sys.argv[2]); L, D = lines(6); C = list(itertools.product(range(6), repeat=2))
    P = [{c: var() for c in C} for _ in range(6)]
    for c in C: atmost1([p[c] for p in P])
    for p in P:
        for l in L + D: atmost1([p[c] for c in l])
    least([p[c] for p in P for c in C], total)
elif what == 'trees':
    want = int(sys.argv[2]); T = {c: var() for c in itertools.product(range(7), repeat=2)}; seen = {}
    from math import gcd
    for (y, x) in T:
        for dy in range(0, 4):
            for dx in range(-3, 4):
                if gcd(dy, abs(dx)) != 1 or (dy == 0 and dx != 1): continue
                if (y-dy, x-dx) in T: continue
                l = []; a, b = y, x
                while (a, b) in T: l.append((a, b)); a += dy; b += dx
                if len(l) >= 4: seen[tuple(l)] = 1
    rows = []
    for l in sorted(seen):
        r = counter([T[c] for c in l], 5)
        if len(r) > 4: cl.append([-r[4]])
        rows.append(r[3])
    print('lines', len(rows), file=sys.stderr)
    c = counter([T[k] for k in sorted(T)], 22); cl.append([c[21]]); cl.append([-c[22]]); least(rows, want)
print('p cnf', nv, len(cl))
for c in cl: print(*c, 0)
