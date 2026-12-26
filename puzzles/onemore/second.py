"""second.py K N CELLFILE : a second program for "K*N+1 coins do not fit into a frame N by K", written apart from squeeze.cpp (needs numpy).  It takes the borders of the height cells from a file and trusts nothing else:
they must run from 0 to K-1; any choice of cells gives true lower bounds, a bad choice only fails to prove anything.
Points sorted by x; heights in cells; a pair pushes by sqrt(1-d^2), d the greatest possible difference of heights, rounded down to 1/10^6.   State: for each cell the least x that a later point there can have.
reach[k]: least x of the k-th point in any arrangement that fits.  Seen from the other end such an arrangement is one too, so the k-th point stands at most at N-1 - reach[P-k+1]."""
import sys
from math import isqrt
import numpy as np
K, N = int(sys.argv[1]), int(sys.argv[2]); D = 1 << 22; U = 10**6; b = [int(x) for x in open(sys.argv[3]).read().split()]; T = (K-1)*D; W = (N-1)*U; P = K*N+1
assert b[0] == 0 and b[-1] == T and all(x < y for x, y in zip(b, b[1:])); H = len(b)-1
def push(d): return -1 if d >= D else isqrt(U*U*(D*D-d*d)//(D*D))
S = np.array([[push(max(b[c+1]-b[a], b[a+1]-b[c])) for c in range(H)] for a in range(H)], dtype=np.int64)
level = np.zeros((1, H), dtype=np.int64); reach = [0]*(P+2); most = 0
for k in range(1, P+1):
    limit = W-(reach[P-k+1] if P-k+1 < k else 0); new = []
    for c in range(H):
        x = level[:, c]; ok = x <= limit
        if ok.any(): x = x[ok][:, None]; t = np.maximum(level[ok], x); new.append(np.where(S[c] >= 0, np.maximum(t, x+S[c]), t)); reach[k] = min(reach[k] or 1 << 60, int(x.min()))
    if not new: print(f'{K} by {N}: {P} coins are impossible; no place for point {k}; {H} cells, at most {most} states'); break
    a = np.unique(np.concatenate(new), axis=0); a = a[np.argsort(a.sum(axis=1), kind='stable')]; keep = np.empty((0, H), dtype=np.int64); parts = []
    while len(a):                                             # the first one left is not beaten by any other: keep it, drop what it beats
        block, a = a[:64], a[64:]; good = []
        for r in block:
            if not good or not (np.array(good) <= r).all(axis=1).any(): good.append(r)
        g = np.array(good); parts.append(g)
        for r in g: a = a[~(r <= a).all(axis=1)]
    level = np.concatenate(parts); most = max(most, len(level))
else: print(f'{K} by {N}: no proof with these cells')
