"""bridges.py : MUG Minor with calls at the division ends only. The facts about divisions, islands and bridges that README.md uses, checked for all 720 rows. No library needed.

A division of MUG Minor is 34.12.34.-.34.12.34 and then the division end 16. Call the bells at its first row a b c d e f.
1. The eight rows of the division are the eight ways to swap within the pairs ab, cd, ef: a division is known by its three pairs in order. 720/8 = 90 divisions.
2. The first three bells are {a,b,c}; whatever is called at the end (16, 14, 1456, 36, 1236), the first three of the next division are {a,b,d}.
3. So a division is a bridge between the islands {a,b,c} and {a,b,d}, two triples with two bells in common. There are 20 islands and 90 such bridges, each is exactly one division, and nine meet at every island.
4. With 16, 14, 1456 a bell goes from 4th to 2nd, 1st, 3rd, and then to 4th or 5th; from 5th and 6th it can only come back to 4th. So in a round block it is as often in the first pair as in the second.
5. A bridge has two ends at the islands with a given bell if the bell is in the first pair, one if it is in the second, none if in the third.
6. Every row read backwards: the same divisions, and 14 changes places with 36, 1456 with 1236.
7. Of all ways to choose ten bridges with one end at every island, none has every bell as often in the first pair as in the second (nor in the third as in the second)."""
import itertools
def change(r, places):
    r = list(r); free = [i for i in range(6) if str(i+1) not in places]
    for i, j in zip(free[::2], free[1::2]): assert j == i+1; r[i], r[j] = r[j], r[i]
    return tuple(r)
DIVISION = ['34', '12', '34', '', '34', '12', '34']; ENDS = {'.': '16', 'B': '14', 'S': '1456', 'F': '36', 'T': '1236'}
def rows(r):
    out = [tuple(r)]
    for p in DIVISION: out.append(change(out[-1], p))
    return out
def pairs(r): return frozenset(r[:2]), frozenset(r[2:4]), frozenset(r[4:])
def island(r): return frozenset(r[:3])
ALL = list(itertools.permutations('123456')); ISLANDS = [frozenset(t) for t in itertools.combinations('123456', 3)]
def way(calls):
    """where the bell goes that is now 1st, 2nd, ... 6th"""
    out = {i: set() for i in range(1, 7)}
    for c in calls:
        x = change(rows('123456')[-1], ENDS[c])
        for i in out: out[i].add(x.index(str(i))+1)
    return out
if __name__ == '__main__':
    bridge = {}
    for r in ALL:
        a, b, c, d, e, f = r; block = rows(r); assert set(block) == {x for x in ALL if pairs(x) == pairs(r)} and len(set(block)) == 8 and block[-1] == (b, a, d, c, f, e)          # 1
        for p in ENDS.values(): assert island(change(block[-1], p)) == {a, b, d}                                                                                             # 2
        ends = frozenset([frozenset([a, b, c]), frozenset([a, b, d])]); assert bridge.setdefault(pairs(r), ends) == ends                                                     # 3
        for p, q in (('16', '16'), ('14', '36'), ('1456', '1236')): assert change(block[-1], p)[::-1] == change(rows(r[::-1])[-1], q)                                         # 6
    assert len(bridge) == 90 and set(bridge.values()) == {frozenset([s, t]) for s in ISLANDS for t in ISLANDS if len(s & t) == 2} and len(set(bridge.values())) == 90
    degree = {sum(t in b for b in bridge.values()) for t in ISLANDS}; print('divisions', len(bridge), '| islands', len(ISLANDS), '| bridges at each island', degree); assert degree == {9}
    w = way('.BS'); print('with 16, 14, 1456, from place to places:', w); assert w == {4: {2}, 2: {1}, 1: {3}, 3: {4, 5}, 5: {5, 6}, 6: {4, 5, 6}}                                   # 4
    assert all(sum(x in t for t in e) == 2*(x in p[0])+(x in p[1]) for p, e in bridge.items() for x in '123456')                                                                    # 5
    ID = {t: i for i, t in enumerate(ISLANDS)}; at = [[(p, sum(1 << ID[t] for t in e)) for p, e in bridge.items() if s in e] for s in ISLANDS]; count = [0, 0, 0]                   # 7
    def pair(used, chosen):
        if used == (1 << 20)-1:
            n = [[sum(x in p[k] for p in chosen) for x in '123456'] for k in range(3)]; count[0] += 1; count[1] += n[0] == n[1]; count[2] += n[2] == n[1]; return
        for p, m in at[next(i for i in range(20) if not used >> i & 1)]:
            if not used & m: pair(used | m, chosen+[p])
    pair(0, []); print('ways to choose ten bridges with one end at every island:', count[0], '| with every bell as often in the first pair as in the second:', count[1], '| in the third as in the second:', count[2]); assert count[1:] == [0, 0]
