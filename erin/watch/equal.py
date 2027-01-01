"""1. In every complete set (bobs only) each bell notices as many bobs from place 4 as from 6 and from 7. 2. It can't be bobbed every time: a puzzle on five bells. 3. If it is never bobbed: what the sixes with the bell in place 4 must be like.
python3 equal.py ../kinds60.txt"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import one as O, both as B
from itertools import combinations, permutations, product
# where a bell goes from each place of the head
go = {s + 1: (B.PLAIN.index(s) + 1, B.BOB.index(s) + 1) for s in range(7)}; print("place at the head -> after plain, after bob:", go)
for r in B.ROWS: assert {x[3:] for x in B.sixrows(r) if B.par(x) == 0} == {r[3:]}                                  # the three heads of a six have the same bells in 4, 5, 6, 7
# 1. every calling of every known set: p(4) + b(4) = 120 and so on, whatever the Q-sets do
sets = [[tuple(int(c) - 1 for c in w[:7]) for w in l.split()] for l in open(sys.argv[1]) if len(l.split()) == 840]; assert len(sets) == 60; import random; R = random.Random(3); seen = set()
for S in sets:
    s = set(S)
    for _ in range(3):
        call = {}
        for so, ta in O.JT:
            h = [x in s for x in so]; ways = []
            for c in product((0, 1), repeat=3):
                if all(c[i] == 0 for i in range(3) if not h[i]):
                    t = [(i + c[i]) % 3 for i in range(3) if h[i]]
                    if len(set(t)) == len(t) and all(ta[i] in s for i in t): ways.append(c)
            c = R.choice(ways)
            for i in range(3):
                if h[i]: call[so[i]] = c[i]
        for bell in range(7):
            n = {p: sum(r.index(bell) == p for r in S) for p in range(7)}; b = {p: sum(call[r] for r in S if r.index(bell) == p) for p in (3, 5, 6)}
            assert all(n[p] == 120 for p in (3, 4, 5, 6)) and b[3] == b[5] == b[6]; seen.add(b[3])
        assert sum(call.values()) * 3 == 3 * sum(sum(call[r] for r in S if r.index(x) == 3) for x in range(7))      # all bobs = the sum over the bells of this number
print("1. 60 sets, 3 callings each, 7 bells: always as many bobs from 4 as from 6 and from 7. The numbers that occur:", sorted(seen))
# 2. always bobbed: the bell then stays in place 6 (or 7) for ever, in blocks of five bobs. With the other bell of 6, 7 fixed too: 20 sixes on five bells in 4 such blocks
def order(f, r):
    x = f(r); n = 1
    while x != r: x = f(x); n += 1
    return n
bob = lambda r: B.mul(r, B.BOB); assert {order(bob, r) for r in B.ROWS} == {5} and all(bob(r)[5:] == r[5:] for r in B.ROWS)
for tail in ((5, 6), (6, 5)):
    rows = [r for r in B.ROWS if r[5:] == tail]; six = lambda r: frozenset(B.sixrows(r)); bl = {frozenset((r, bob(r), bob(bob(r)), bob(bob(bob(r))), bob(bob(bob(bob(r)))))) for r in rows}; bl = [[six(r) for r in b] for b in bl]
    true = [b for b in bl if len(set(b)) == 5]; most = 0
    for k in (4, 3, 2, 1):
        c = sum(len(set().union(*map(set, q))) == 5 * k for q in combinations(true, k))
        print("2. bells in 6, 7:", tail, "| blocks of five bobs:", len(bl), "true:", len(true), "| sixes:", len({six(r) for r in rows}), "|", k, "blocks without a common six:", c, "ways")
