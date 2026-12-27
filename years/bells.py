"""bells.py : the second law. For one bell, count the sixes in which it is among the first three (F) and those in which it is in places 4 and 5 (M). It comes to the front from 4-5 and goes back to 4-5, and it stays in front for one six
or for five; so 2F - M grows by 0 or by 8 for each visit. Checked here for all states and calls: there is a number a(z, state) modulo 8 such that a(z, next state) = a(z, state) + weight(z, next six), weight 2 in front, -1 in 4-5, 0 in 6-7."""
from stedman import *
def weight(z, r): p = r.index(z); return 2 if p < 3 else -1 if p < 5 else 0
W = {}
for v, q in enumerate(ROWS):
    w = tuple(weight(z, q[0]) for z in HOME); assert all(tuple(weight(z, r) for z in HOME) == w for r in q) and W.setdefault(six[v], w) == w       # the same all through the six
A = {0: (0,) * 7}; todo = [0]
for v in todo:
    for w in nx[v]:
        a = tuple((x + y) % 8 for x, y in zip(A[v], W[six[w]]))
        if w not in A: A[w] = a; todo.append(w)
        else: assert A[w] == a
assert len(A) == 10080
if __name__ == '__main__':
    # the visits themselves: from the six in which a bell comes to the front, how long does it stay, whatever is called?
    stay = set()
    for v in range(10080):
        for z in HOME:
            if S[v][0].index(z) in (3, 4):
                for w in nx[v]:
                    if S[w][0].index(z) < 3:
                        front = {w}; n = 0
                        while front: n += 1; front = {u for x in front for u in nx[x] if S[u][0].index(z) < 3}; assert n < 9
                        stay.add(n)
    print('modulo 8 the law holds for all 10080 states and all calls; a bell stays in front for', sorted(stay), 'sixes')
    print('all sixes together', {sum(w[z] for w in W.values()) for z in range(7)}, '= 8 x', sum(w[0] for w in W.values()) // 8)
