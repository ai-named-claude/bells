"""words.py : the two moves of a five-bell relative of Erin in Hamilton's terms. State = town on the dodecahedron and the road by which I came. H: walk back over that road (I then 'came' by it). T: turn one road further to the left.
L = T H (leave by the next road on the left), R = T T H, U = H (back). Every move of the 60 is written as a shortest word of L, R, U. Also counts closed tours for any pair of moves, over all 60 x 60 / symmetry."""
import collections, itertools, sys
from faces import *
I = tuple(range(5)); T2 = mul(T, T)
def words(H):
    M = {'L': mul(T, H), 'R': mul(T2, H), 'U': H}; W = {I: ''}; todo = [I]
    for x in todo:
        for k, m in M.items():
            y = mul(x, m)
            if y not in W: W[y] = W[x] + k; todo.append(y)
    return W
def tours(P, B, limit=10**7):
    """all closed walks r -> rP or rB that meet each of the 20 faces once, as call words from the start I"""
    num = {f: i for i, f in enumerate(FACES)}; fc = {r: num[face(r)] for r in EV}; nx = {r: (mul(r, P), mul(r, B)) for r in EV}; out = []; path = []
    def go(r, seen):
        if len(path) == 20:
            if r == I: out.append(''.join(path))
            return
        if seen >> fc[r] & 1: return
        for c, y in zip('pb', nx[r]): path.append(c); go(y, seen | 1 << fc[r]); path.pop()
    go(I, 0); return out
if __name__ == '__main__':
    print('Hamilton: L, R', len(tours(mul(T, GOOD[0]), mul(T2, GOOD[0]))), 'tours from one start')
    for name, dd, PP in (('jump', '24315', '31452'), ('other', '24315', '15243')):
        d, P = [tuple(int(c) - 1 for c in w) for w in (dd, PP)]; B = mul(inv(d), P); print(name, 'tours from the start', len(tours(P, B)), collections.Counter(tours(P, B)).most_common(3))
        for H in GOOD:
            W = words(H)
            for k in range(3):                                                        # which corner of the six is called the first
                t = (I, T, T2)[k]; c = lambda p: mul(mul(inv(t), p), t); print('  way', [i for i, v in enumerate(GR.values()) if H in v][0], 'turn', k, 'plain', W[c(P)], 'bob', W[c(B)], ' backwards', W[c(inv(P))], W[c(inv(B))])
