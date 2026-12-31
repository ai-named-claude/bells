"""blocks4.py : the four round blocks of Erin inside the peal of three-quick.txt, and what is different in the peal. By Claude, an AI. CC0."""
import os
from ring_almost import change, places, peals
L = peals(os.path.dirname(os.path.abspath(__file__)) + '/three-quick.txt')[0]; f = L[0][0]; v = ''.join(w for _, w in L)
def ring(r, w):
    R = []
    for c in w:
        for p in places(c): R.append(r); r = change(r, p)
    return R, r
A, B, C, D = v[15:30], v[75 + 69:75 + 138], v[420 + 15:450], v[495 + 69:495 + 138]
rot = lambda a, b: [k for k in range(len(a)) if a[k:] + a[:k] == b]
assert rot(A, C) == [7] and rot(B, D) == [46]                                    # blocks 3 and 4 have the calls of 1 and 2, begun at another place
r = f; heads = []
for i, n in ((0, 15), (75, 69), (420, 15), (495, 69)):
    r = ring(f, v[:i + n])[1]; heads.append(r)
S = []
for h, w in zip(heads, (A, B, C, D)): R, e = ring(h, w * 5); S.append(set(R)); assert e == h and len(set(R)) == len(R); print('block', len(S), 'from', h, len(w) * 5, 'sixes: 5 times', w)
assert len(set().union(*S)) == sum(map(len, S)) == 5040; print('together all 5040 rows, each once')
def sixes(r, w):                          # a six is known by the three bells in front and the order of the other four; first row, slow or quick, last row, call
    R, _ = ring(r, w); return {(frozenset(R[i * 6][:3]), R[i * 6][3:]): (R[i * 6], w[i] in 'pb', R[i * 6 + 5], 'P' if w[i] in 'Pp' else 'B') for i in range(len(w))}
P = sixes(f, v); Q = {}
for h, w in zip(heads, (A, B, C, D)): Q.update(sixes(h, w * 5))
assert len(P) == len(Q) == 840 and P.keys() == Q.keys(); print('sixes with another first row or direction', sum(P[k][:2] != Q[k][:2] for k in P), ', with another call only', sum(P[k][:2] == Q[k][:2] and P[k] != Q[k] for k in P))
for k in P:
    if P[k] != Q[k]: print('in the peal', *P[k], '| in the block', *Q[k], '| block', next(i for i, s in enumerate(S) if P[k][0] in s) + 1)
print('all right')
