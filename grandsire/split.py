"""split.py K DIR : the general case with K Q-sets, split. Let K1 + K2 = K Q-sets lie in course and out of course, n1 + n2 = 120 the blocks on both sides. If each side is one round block, n_i = 4 K_i + 1 - 2 g_i with g_i = 0, 1, 2... (every Q-set
joins at most 5 blocks, and the number of round blocks changes by an even number each time). For K = 30: g1 + g2 = 1; for K = 31: 3. Sides can be exchanged (relabel two bells), so K2 <= K1; and Q-set 0, in course, may be taken as plained.
Case K2 = 0 (S B B S) is ivin_sat's. One CNF for each (K2, g2): exact numbers of Q-sets and blocks on the side out of course."""
import sys
from cover2 import atmost, structure
K, D = int(sys.argv[1]), sys.argv[2]; rows, P, B, q, Q, b, even = structure(); side = lambda k: 145 + k; touch = {k: [] for k in range(120)}; base = []
for x in range(720): touch[b[x]].append(q[x] + 1); base.append([-q[x] - 1, side(b[x]) * (-1 if even[x] else 1)])
base += list(touch.values()); odd = [i + 1 for i, o in enumerate(Q) if not even[o[0]]]; ev = [i + 1 for i, o in enumerate(Q) if even[o[0]]]; assert 1 in ev and len(ev) == 72
# a tree has no rings: on a side with g = 0 no two plained Q-sets share two blocks, no three or four go round in a ring of different blocks
blocks = [frozenset(b[x] for x in o) for o in Q]; share = {(i, j): blocks[i] & blocks[j] for i in range(144) for j in range(144) if i != j and even[Q[i][0]] == even[Q[j][0]]}; near = {i: [j for j in range(144) if share.get((i, j))] for i in range(144)}; tree = {0: set(), 1: set()}
for i in range(144):
    e = int(even[Q[i][0]])
    for j in near[i]:
        if j > i and len(share[i, j]) > 1: tree[e].add((i, j))
        for k in near[j]:
            if k <= i: continue
            if j < k and j > i and share[i, k] and len(share[i, j] | share[j, k] | share[i, k]) > 2 and len(share[i, j] & share[j, k] & share[i, k]) == 0: tree[e].add((i, j, k))
            for l in near[k]:
                if l > j > i and k > i and len({i, j, k, l}) == 4 and share.get((l, i)):
                    z = [share[i, j], share[j, k], share[k, l], share[l, i]]
                    if all(len(s) == 1 for s in z) and len(frozenset().union(*z)) == 4: tree[e].add(tuple(sorted((i, j, k, l))))
if __name__ == '__main__': print('sharing two blocks, rings of three, rings of four (out of course):', [sum(len(x) == n for x in tree[0]) for n in (2, 3, 4)])
st = open(sys.argv[3] + '.st').read(); sy = open(sys.argv[3] + '.sy').read(); G = 2 * K - 59                                                       # 4K + 2 - 2(g1+g2) = 120
for K2 in range(1, K // 2 + 1):
    for g2 in range(0, G + 1):
        n2 = 4 * K2 + 1 - 2 * g2; n1 = 4 * (K - K2) + 1 - 2 * (G - g2)
        if n2 < 5: continue
        assert n1 + n2 == 120; cl = [list(c) for c in base] + [[1]]; nv = 264
        cl += [[-x - 1 for x in r] for e, g in ((0, g2), (1, G - g2)) if g == 0 for r in tree[e]]
        nv = atmost(odd, K2, nv, cl); nv = atmost([-x for x in odd], 72 - K2, nv, cl); nv = atmost(ev, K - K2, nv, cl); nv = atmost([-x for x in ev], 72 - K + K2, nv, cl)
        nv = atmost([side(k) for k in range(120)], n2, nv, cl); nv = atmost([-side(k) for k in range(120)], 120 - n2, nv, cl); f = f'{D}/c{K}.{K2:02}.{g2}.cnf'
        with open(f, 'w') as o: print('p cnf', nv, len(cl), file=o); [print(*x, 0, file=o) for x in cl]
        open(f + '.st', 'w').write(st); open(f + '.sy', 'w').write(sy)
