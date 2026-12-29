"""arrange.py : what the courses of the nine-bell arrangement ring on seven bells, with the quiet stretches at the right and at the left end. Imported by nine.py and glue9_in.py.
Kind 0: the extent of ../nine (one block, stretches only at the right end); kind 1, rung by the pair {7,8}: ../nine/six-blocks.txt (six blocks, only right); all other special pairs: three-blocks.txt (three blocks, both ends)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); NINE = next(d for d in (os.path.join(HERE, '..', 'nine'), os.path.join(HERE, '..', '..', 'nine', 'page')) if os.path.exists(os.path.join(d, 'join9.py'))); sys.path.insert(0, NINE)
from glue import extent
from stretch import parse
def step(r, m):
    """a change: bit k-1 of m = swap k"""
    l = list(r)
    for k in range(len(l)-1):
        if m >> k & 1: l[k], l[k+1] = l[k+1], l[k]
    return tuple(l)
def group(gens):
    e = tuple(range(7)); S = {e}; t = [e]
    while t:
        a = t.pop()
        for b in gens:
            c = tuple(b[x] for x in a)
            if c not in S: S.add(c); t.append(c)
    return S
CYCLE = (1, 2, 3, 4, 5, 6, 0); GENS = {42: [CYCLE, tuple(3*x % 7 for x in range(7))], 21: [CYCLE, tuple(2*x % 7 for x in range(7))]}
def blocks(line):
    """all blocks of a line COVER: the first from its changes, the others by renaming the bells. A block is a list of (row, change to the next row)"""
    parts, end, order, w = parse(line); H = group(GENS[parts]); assert len(H) == parts; e = tuple(range(7)); one = []; r = e
    for _ in range(order):
        for m in w: one.append((r, m)); r = step(r, m)
    assert r == e and len({x for x, m in one}) == len(one); out = []; seen = set()
    for h in sorted(H):
        b = [(tuple(h[c] for c in x), m) for x, m in one]
        if b[0][0] in seen: continue
        s = {x for x, m in b}; assert not s & seen; seen |= s; out.append(b)
    assert len(seen) == 5040; return out
turn = lambda b: [(b[-i % len(b)][0], b[(-i-1) % len(b)][1]) for i in range(len(b))]      # the same block walked the other way round
mirror = lambda m: sum(1 << (5-k) for k in range(6) if m >> k & 1)
IN, OUT = [0b100001, 1, 8], [8, 1, 0b100001]                                              # the changes 16 1 4 before a stretch and 4 1 16 after it
def stretches(b, left=False):
    """the places in block b where a quiet stretch begins: 24 rows without swap 4, both pairs in front exchanged at the end, the last three a b c -> a c b. left: the mirror image, without swap 3"""
    n = len(b); c = [mirror(m) if left else m for x, m in b]; out = []
    for i in range(n):
        if all(c[(i-3+k) % n] == IN[k] and c[(i+23+k) % n] == OUT[k] for k in range(3)) and not any(c[(i+k) % n] & 8 for k in range(23)):
            r, z = b[i][0], b[(i+23) % n][0]; r, z = (r[::-1], z[::-1]) if left else (r, z)
            if z == (r[1], r[0], r[3], r[2], r[4], r[6], r[5]): out.append(i)
    return out
pairs = lambda spec: [(7, 8)]+[tuple(map(int, x.split(','))) for x in spec.split()]       # "5,6 3,4" -> the pairs with a special course
def kinds(spec):
    K = [[list(zip(*extent()))], blocks(open(os.path.join(NINE, 'six-blocks.txt')).readline())]+[blocks(open(os.path.join(HERE, 'three-blocks.txt')).readline()) for x in spec.split()]
    return [B if stretches(B[0]) else [turn(b) for b in B] for B in K]
def sites(B, left=False):
    """(row at the entry, block, place) of all quiet stretches of an arrangement"""
    return [(b[i][0], k, i) for k, b in enumerate(B) for i in stretches(b, left)]
if __name__ == '__main__':
    for name, B in zip(('extent', 'six blocks', 'three blocks'), kinds('5,6')): print(name+': rows', [len(b) for b in B], 'stretches at the right end', [len(stretches(b)) for b in B], 'at the left end', [len(stretches(b, True)) for b in B])
