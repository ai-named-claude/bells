"""Squares of order 5 whose odd numbers stand on the seed, found on their own way (not by all5.cpp): odds first, then evens.  python3 seed5.py [OUT]
Odd cells: the middle row and column (9) and the corners (4). Up to turning and mirroring."""
import sys
from itertools import permutations, combinations
from multiprocessing import Pool
from rule import magic, odd, seed
S = 65; O = list(range(1, 26, 2)); E = list(range(2, 26, 2))
def run(c):
    out = []; rest = [v for v in O if v != c]
    # middle row l2 l1 c r1 r2 and middle column t2 t1 c b1 b2, both sum to 65
    fours = [f for f in combinations(rest, 4) if sum(f) == S-c]
    for F in fours:
        for G in fours:
            if set(F) & set(G) or F > G: continue                         # F the row: turning swaps row and column
            K = [v for v in rest if v not in F and v not in G]
            for l2, l1, r1, r2 in permutations(F):
                if l2 > r2: continue                                      # mirror left-right
                for t2, t1, b1, b2 in permutations(G):
                    if t2 > b2: continue                                  # mirror top-bottom
                    for tl, tr, bl, br in permutations(K):
                        out += evens(c, l2, l1, r1, r2, t2, t1, b1, b2, tl, tr, bl, br)
    return out
P = {}
for a in E:
    for b in E:
        if a != b: P.setdefault(a+b, []).append((a, b))
def evens(c, l2, l1, r1, r2, t2, t1, b1, b2, tl, tr, bl, br):
    # inner four p q / s t on the diagonals: p+t, q+s known; outer pairs: top, bottom, left, right known
    pt, qs = S-c-tl-br, S-c-tr-bl; top, bot, lef, rig = S-tl-tr-t2, S-bl-br-b2, S-tl-bl-l2, S-tr-br-r2
    if not all(x in P for x in (pt, qs, top, bot, lef, rig)): return []
    res = []
    for p, t in P[pt]:
        for q, s in P[qs]:
            if len({p, t, q, s}) < 4: continue
            # row -1: left_a + p + t1 + q + right_a = S ; col -1: top_a + p + l1 + s + bottom_a = S
            u1 = {p, t, q, s}
            for ta, tb in P[top]:
                if ta in u1 or tb in u1: continue
                ba = S-ta-p-l1-s; bb = bot-ba; u2 = u1 | {ta, tb}
                if ba == bb or ba in u2 or bb in u2 or not (0 < ba < 25 and 0 < bb < 25) or tb+q+r1+t+bb != S: continue
                u3 = u2 | {ba, bb}
                for la, lb in P[lef]:
                    if la in u3 or lb in u3: continue
                    ra = S-la-p-t1-q; rb = rig-ra; u4 = u3 | {la, lb}
                    if ra == rb or ra in u4 or rb in u4 or not (0 < ra < 25 and 0 < rb < 25) or lb+s+b1+t+rb != S: continue
                    res.append([[tl, ta, t2, tb, tr], [la, p, t1, q, ra], [l2, l1, c, r1, r2], [lb, s, b1, t, rb], [bl, ba, b2, bb, br]])
    return res
if __name__ == '__main__':
    with Pool(8) as pool: R = [x for y in pool.imap(run, O) for x in y]
    print('squares with the seed, up to turning and mirroring:', len(R), '| all magic, all with the seed:', all(magic(a) and odd(a) == seed(5) for a in R), '| all different:', len({str(a) for a in R}) == len(R))
    print('by the middle number:', {c: sum(a[2][2] == c for a in R) for c in O})
    if len(sys.argv) > 1: open(sys.argv[1], 'w').write('\n'.join(' '.join(str(v) for r in a for v in r) for a in R)+'\n')
